const form = document.querySelector("#reportForm");
const cameraStage = document.querySelector(".camera-stage");
const photoInput = document.querySelector("#photo");
const photoPreview = document.querySelector("#photoPreview");
const photoEmpty = document.querySelector("#photoEmpty");
const photoButtonText = document.querySelector("#photoButtonText");
const retakeButton = document.querySelector("#retakeButton");
const locationButton = document.querySelector("#locationButton");
const locationText = document.querySelector("#locationText");
const latitudeInput = document.querySelector("#latitude");
const longitudeInput = document.querySelector("#longitude");
const latitudeManual = document.querySelector("#latitudeManual");
const longitudeManual = document.querySelector("#longitudeManual");
const submitButton = document.querySelector("#submitButton");
const message = document.querySelector("#message");
const pnmCenter = [8.995, -79.545];
let map;
let locationMarker;
let mapResizeObserver;

if ("scrollRestoration" in window.history) {
  window.history.scrollRestoration = "manual";
}

window.addEventListener("load", () => {
  window.scrollTo(0, 0);
});

function refreshMapSize() {
  if (!map) {
    return;
  }

  requestAnimationFrame(() => {
    map.invalidateSize({ pan: false });
  });
}

function refreshMapSizeRepeatedly() {
  refreshMapSize();
  [120, 350, 800, 1400].forEach((delay) => {
    window.setTimeout(refreshMapSize, delay);
  });
}

function initLocationMap() {
  const mapElement = document.querySelector("#locationMap");
  if (!window.L || !mapElement) {
    return;
  }

  map = L.map("locationMap", {
    attributionControl: true,
    zoomControl: false,
  }).setView(pnmCenter, 14);

  L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
    maxZoom: 19,
    attribution: "&copy; OpenStreetMap",
  }).addTo(map);

  map.whenReady(refreshMapSizeRepeatedly);

  if ("ResizeObserver" in window) {
    mapResizeObserver = new ResizeObserver(refreshMapSizeRepeatedly);
    mapResizeObserver.observe(mapElement);
  }

  window.addEventListener("resize", refreshMapSizeRepeatedly);
  refreshMapSizeRepeatedly();
}

function setMessage(text, type = "") {
  message.textContent = text;
  message.className = `message ${type}`.trim();
}

function updateCoordinates(latitude, longitude) {
  const lat = Number(latitude);
  const lng = Number(longitude);

  if (!Number.isFinite(lat) || !Number.isFinite(lng)) {
    return;
  }

  const formattedLat = lat.toFixed(6);
  const formattedLng = lng.toFixed(6);

  latitudeInput.value = formattedLat;
  longitudeInput.value = formattedLng;
  latitudeManual.value = formattedLat;
  longitudeManual.value = formattedLng;
  locationText.textContent = `${formattedLat}, ${formattedLng}`;
  updateMapLocation(lat, lng);
}

function updateMapLocation(latitude, longitude) {
  if (!map || !Number.isFinite(latitude) || !Number.isFinite(longitude)) {
    return;
  }

  const nextPosition = [latitude, longitude];
  refreshMapSizeRepeatedly();

  if (!locationMarker) {
    locationMarker = L.circleMarker(nextPosition, {
      radius: 8,
      color: "#ffffff",
      weight: 3,
      fillColor: "#0f6f5f",
      fillOpacity: 1,
    }).addTo(map);
  }

  locationMarker.setLatLng(nextPosition);
  map.setView(nextPosition, 16, { animate: true });
}

function resetMapLocation() {
  if (!map) {
    return;
  }

  if (locationMarker) {
    locationMarker.remove();
    locationMarker = null;
  }
  refreshMapSizeRepeatedly();
  map.setView(pnmCenter, 14);
}

function requestLocation(silent = false) {
  if (!navigator.geolocation) {
    setMessage("El navegador no tiene GPS disponible.", "error");
    locationText.textContent = "GPS no disponible";
    return;
  }

  locationButton.disabled = true;
  if (!silent) {
    setMessage("Obteniendo ubicación...");
  }
  locationText.textContent = "Buscando señal...";

  navigator.geolocation.getCurrentPosition(
    (position) => {
      updateCoordinates(position.coords.latitude, position.coords.longitude);
      locationButton.disabled = false;
      setMessage("Ubicación capturada.", "success");
    },
    () => {
      locationButton.disabled = false;
      locationText.textContent = "Toca Localizar para intentar de nuevo";
      if (!silent) {
        setMessage("No se pudo obtener la ubicación.", "error");
      }
    },
    { enableHighAccuracy: true, timeout: 12000, maximumAge: 0 },
  );
}

photoInput.addEventListener("change", () => {
  const file = photoInput.files[0];
  if (!file) {
    cameraStage.classList.remove("has-photo");
    photoPreview.hidden = true;
    photoPreview.removeAttribute("src");
    photoEmpty.hidden = false;
    photoButtonText.textContent = "Abrir cámara";
    retakeButton.hidden = true;
    return;
  }

  photoPreview.src = URL.createObjectURL(file);
  photoPreview.hidden = false;
  cameraStage.classList.add("has-photo");
  photoEmpty.hidden = true;
  photoButtonText.textContent = "Cambiar foto";
  retakeButton.hidden = false;
  setMessage("Foto lista. Completa el tipo y la cantidad.", "success");

  if (!latitudeInput.value || !longitudeInput.value) {
    requestLocation(true);
  }
});

retakeButton.addEventListener("click", () => {
  photoInput.click();
});

locationButton.addEventListener("click", () => {
  requestLocation();
});

latitudeManual.addEventListener("input", () => {
  latitudeInput.value = latitudeManual.value;
  if (latitudeManual.value && longitudeManual.value) {
    locationText.textContent = `${latitudeManual.value}, ${longitudeManual.value}`;
    updateMapLocation(Number(latitudeManual.value), Number(longitudeManual.value));
  }
});

longitudeManual.addEventListener("input", () => {
  longitudeInput.value = longitudeManual.value;
  if (latitudeManual.value && longitudeManual.value) {
    locationText.textContent = `${latitudeManual.value}, ${longitudeManual.value}`;
    updateMapLocation(Number(latitudeManual.value), Number(longitudeManual.value));
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  if (!latitudeInput.value || !longitudeInput.value) {
    setMessage("Falta la ubicación GPS del reporte.", "error");
    return;
  }

  const formData = new FormData(form);
  submitButton.disabled = true;
  setMessage("Guardando reporte...");

  try {
    const response = await fetch("/api/reports", {
      method: "POST",
      body: formData,
    });
    const payload = await response.json();

    if (!response.ok) {
      throw new Error(payload.detail || "No se pudo guardar el reporte.");
    }

    form.reset();
    cameraStage.classList.remove("has-photo");
    photoPreview.hidden = true;
    photoPreview.removeAttribute("src");
    photoEmpty.hidden = false;
    photoButtonText.textContent = "Abrir cámara";
    retakeButton.hidden = true;
    latitudeInput.value = "";
    longitudeInput.value = "";
    latitudeManual.value = "";
    longitudeManual.value = "";
    locationText.textContent = "Pendiente";
    resetMapLocation();
    setMessage(`Reporte #${payload.id} guardado correctamente.`, "success");
  } catch (error) {
    setMessage(error.message, "error");
  } finally {
    submitButton.disabled = false;
  }
});

initLocationMap();
