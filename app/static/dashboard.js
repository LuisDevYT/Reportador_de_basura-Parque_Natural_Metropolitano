const colors = { "Plástico": "#2563eb", Vidrio: "#0891b2", Metal: "#64748b", Papel: "#d97706", "Orgánico": "#16a34a" };
const weights = { Poco: 1, Medio: 2, Mucho: 3 };
let reports = [];
let markers = [];
let heatLayer = null;
let typeChart = null;
let quantityChart = null;

const map = L.map("map", { zoomControl: true }).setView([8.995, -79.545], 14);
L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { maxZoom: 19, attribution: "&copy; OpenStreetMap" }).addTo(map);

function escapeHtml(value) {
  return String(value ?? "").replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;").replaceAll("'", "&#039;");
}

function filteredReports() {
  const type = document.querySelector("#typeFilter").value;
  const quantity = document.querySelector("#quantityFilter").value;
  const inPark = document.querySelector("#parkFilter").value;
  return reports.filter((report) => {
    if (type && report.waste_type !== type) return false;
    if (quantity && report.quantity !== quantity) return false;
    if (inPark && String(report.in_park) !== inPark) return false;
    return true;
  });
}

function countBy(items, key) {
  return items.reduce((acc, item) => {
    const value = item[key] || "Sin dato";
    acc[value] = (acc[value] || 0) + 1;
    return acc;
  }, {});
}

function renderMetrics(items) {
  const today = new Date().toISOString().slice(0, 10);
  const byType = countBy(items, "waste_type");
  const top = Object.entries(byType).sort((a, b) => b[1] - a[1])[0]?.[0] || "Sin datos";
  document.querySelector("#totalMetric").textContent = items.length;
  document.querySelector("#todayMetric").textContent = items.filter((r) => String(r.created_at || "").slice(0, 10) === today).length;
  document.querySelector("#parkMetric").textContent = items.filter((r) => r.in_park).length;
  document.querySelector("#topMetric").textContent = top;
}

function renderChart(canvasId, chart, data, palette) {
  if (chart) chart.destroy();
  return new Chart(document.querySelector(canvasId), {
    type: "bar",
    data: { labels: Object.keys(data), datasets: [{ data: Object.values(data), backgroundColor: palette }] },
    options: { responsive: true, plugins: { legend: { display: false } }, scales: { y: { beginAtZero: true, ticks: { precision: 0 } } } },
  });
}

function openModal(report) {
  const modal = document.querySelector("#reportModal");
  document.querySelector("#modalTitle").textContent = `Reporte #${report.id}`;
  const photo = report.photo_url
    ? `<img class="report-photo" src="${escapeHtml(report.photo_url)}" alt="Foto del reporte #${escapeHtml(report.id)}"><a class="image-link" href="${escapeHtml(report.photo_url)}" target="_blank" rel="noreferrer">Abrir imagen</a>`
    : `<p class="detail">Este reporte no tiene foto asociada.</p>`;
  document.querySelector("#modalBody").innerHTML = `
    ${photo}
    <p class="detail"><strong>Tipo:</strong> ${escapeHtml(report.waste_type)}</p>
    <p class="detail"><strong>Cantidad:</strong> ${escapeHtml(report.quantity)}</p>
    <p class="detail"><strong>Fecha:</strong> ${escapeHtml(new Date(report.created_at).toLocaleString("es-PA"))}</p>
    <p class="detail"><strong>Ubicación:</strong> ${Number(report.latitude).toFixed(6)}, ${Number(report.longitude).toFixed(6)}</p>
    <p class="detail"><strong>Dentro del parque:</strong> ${report.in_park ? "Sí" : "No"}</p>
    <p class="detail"><strong>Comentario:</strong> ${escapeHtml(report.comment || "Sin comentario")}</p>
  `;
  modal.classList.add("is-open");
}

function renderMap(items) {
  markers.forEach((marker) => marker.remove());
  markers = [];
  if (heatLayer) heatLayer.remove();
  const heatPoints = [];
  const bounds = [];
  items.forEach((report) => {
    const lat = Number(report.latitude);
    const lng = Number(report.longitude);
    if (!Number.isFinite(lat) || !Number.isFinite(lng)) return;
    heatPoints.push([lat, lng, weights[report.quantity] || 1]);
    bounds.push([lat, lng]);
    const marker = L.circleMarker([lat, lng], { radius: 8, color: "#fff", weight: 2, fillColor: colors[report.waste_type] || "#0f766e", fillOpacity: 0.95 }).addTo(map);
    marker.bindTooltip(`Reporte #${escapeHtml(report.id)}<br>${escapeHtml(report.waste_type)}<br>Click para ver detalle`);
    marker.on("click", () => openModal(report));
    markers.push(marker);
  });
  if (heatPoints.length) heatLayer = L.heatLayer(heatPoints, { radius: 34, blur: 28, minOpacity: 0.28 }).addTo(map);
  if (bounds.length > 1) map.fitBounds(bounds, { padding: [36, 36], maxZoom: 16 });
  if (bounds.length === 1) map.setView(bounds[0], 16);
  setTimeout(() => map.invalidateSize(), 80);
}

function renderTable(items) {
  document.querySelector("#reportsTable").innerHTML = items.slice(0, 80).map((report) => `
    <tr>
      <td>${escapeHtml(report.id)}</td>
      <td>${escapeHtml(new Date(report.created_at).toLocaleString("es-PA"))}</td>
      <td>${escapeHtml(report.waste_type)}</td>
      <td>${escapeHtml(report.quantity)}</td>
      <td>${escapeHtml(report.comment || "Sin comentario")}</td>
    </tr>
  `).join("");
}

function render() {
  const items = filteredReports();
  renderMetrics(items);
  renderMap(items);
  renderTable(items);
  const byType = countBy(items, "waste_type");
  const byQuantity = countBy(items, "quantity");
  typeChart = renderChart("#typeChart", typeChart, byType, Object.keys(byType).map((key) => colors[key] || "#0f766e"));
  quantityChart = renderChart("#quantityChart", quantityChart, byQuantity, ["#6ee7b7", "#38bdf8", "#f97316"]);
}

async function init() {
  reports = await fetch("/api/reports?limit=5000").then((response) => response.json());
  try {
    const boundary = await fetch("/api/park-boundary").then((response) => response.json());
    L.geoJSON(boundary, { interactive: false, style: { color: "#047857", weight: 3, fillColor: "#10b981", fillOpacity: 0.12 } }).addTo(map);
  } catch {}
  render();
}

["#typeFilter", "#quantityFilter", "#parkFilter"].forEach((selector) => document.querySelector(selector).addEventListener("change", render));
document.querySelector("#modalClose").addEventListener("click", () => document.querySelector("#reportModal").classList.remove("is-open"));
document.querySelector("#reportModal").addEventListener("click", (event) => {
  if (event.target.id === "reportModal") event.currentTarget.classList.remove("is-open");
});
init();
