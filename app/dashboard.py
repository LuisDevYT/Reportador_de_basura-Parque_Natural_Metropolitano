import datetime as dt
import json
import os
from pathlib import Path
from typing import Any

import pandas as pd
import plotly.express as px
import requests
import streamlit as st
import streamlit.components.v1 as components

API_URL = os.getenv("API_URL", "http://localhost:8000").rstrip("/")
PROJECT_ROOT = Path(__file__).resolve().parent.parent
PARK_BOUNDARY_PATH = PROJECT_ROOT / "data" / "pnm_limits_stri.geojson"
WASTE_TYPES = ["Plástico", "Vidrio", "Metal", "Papel", "Orgánico", "Otro"]
QUANTITIES = ["Poco", "Medio", "Mucho"]
PNM_CENTER = {"latitude": 8.995, "longitude": -79.545}
COLOR_MAP = {
    "Plástico": "#e11d48",
    "Vidrio": "#0891b2",
    "Metal": "#64748b",
    "Papel": "#d97706",
    "Orgánico": "#16a34a",
    "Otro": "#7c3aed",
}
QUANTITY_WEIGHT = {"Poco": 1, "Medio": 2, "Mucho": 3}

st.set_page_config(page_title="Dashboard PNM - Residuos", layout="wide")


def fetch_json(path: str, params: list[tuple[str, str]] | None = None) -> dict | list:
    response = requests.get(f"{API_URL}{path}", params=params, timeout=15)
    response.raise_for_status()
    return response.json()


def build_params(
    selected_types: list[str],
    selected_quantities: list[str],
    date_range,
    in_park_filter: str,
) -> list[tuple[str, str]]:
    params: list[tuple[str, str]] = [("limit", "5000")]
    for waste_type in selected_types:
        params.append(("waste_type", waste_type))
    for quantity in selected_quantities:
        params.append(("quantity", quantity))

    if isinstance(date_range, tuple) and len(date_range) == 2:
        start, end = date_range
        params.append(("date_from", start.isoformat()))
        params.append(("date_to", end.isoformat()))

    if in_park_filter == "Dentro del parque":
        params.append(("in_park", "true"))
    elif in_park_filter == "Fuera del parque":
        params.append(("in_park", "false"))
    return params


def reports_to_dataframe(reports: list[dict]) -> pd.DataFrame:
    df = pd.DataFrame(reports)
    if df.empty:
        return df
    df["created_at"] = pd.to_datetime(df["created_at"], errors="coerce")
    df["fecha"] = df["created_at"].dt.date
    df["created_at_display"] = df["created_at"].dt.strftime("%Y-%m-%d %H:%M")
    df["created_at_display"] = df["created_at_display"].fillna("Sin fecha")

    if "comment" not in df:
        df["comment"] = ""
    df["comment"] = df["comment"].apply(lambda value: clean_text(value, "Sin comentario"))

    if "photo_url" not in df:
        df["photo_url"] = ""
    df["photo_url"] = df["photo_url"].apply(lambda value: clean_text(value, ""))
    df["photo_status"] = df["photo_url"].apply(lambda value: "Con foto" if value else "Sin foto")
    df["quantity_weight"] = df["quantity"].map(QUANTITY_WEIGHT).fillna(1)
    df["color"] = df["waste_type"].apply(
        lambda value: hex_to_rgba(COLOR_MAP.get(str(value), "#0f766e"), alpha=205)
    )
    return df


def clean_text(value: Any, fallback: str) -> str:
    if value is None:
        return fallback
    try:
        if pd.isna(value):
            return fallback
    except (TypeError, ValueError):
        pass

    text = str(value).strip()
    if not text or text.lower() == "nan":
        return fallback
    return text


def hex_to_rgba(hex_color: str, alpha: int = 200) -> list[int]:
    clean_color = hex_color.lstrip("#")
    return [
        int(clean_color[0:2], 16),
        int(clean_color[2:4], 16),
        int(clean_color[4:6], 16),
        alpha,
    ]


def format_percent(value: int | float, total: int | float) -> str:
    if not total:
        return "0%"
    return f"{(value / total) * 100:.0f}%"


def top_value(series: pd.Series) -> tuple[str, int]:
    if series.empty:
        return "Sin datos", 0
    counts = series.value_counts()
    return str(counts.index[0]), int(counts.iloc[0])


def map_analysis(df: pd.DataFrame) -> str:
    if df.empty:
        return "No hay reportes con los filtros seleccionados."
    total = len(df)
    inside = int(df["in_park"].sum())
    outside = total - inside
    message = f"{inside} de {total} reportes ({format_percent(inside, total)}) están dentro del parque."
    if outside:
        message += f" Hay {outside} reporte{'s' if outside != 1 else ''} fuera del límite; conviene revisar bordes, accesos o precisión GPS."
    else:
        message += " La concentración filtrada se mantiene dentro del área del PNM."
    return message + " El heatmap pondera los reportes 'Mucho' con mayor intensidad."


def type_analysis(df: pd.DataFrame) -> str:
    if df.empty:
        return "No hay datos suficientes para comparar tipos de residuos."
    total = len(df)
    main_type, count = top_value(df["waste_type"])
    message = f"{main_type} es el residuo más frecuente con {count} reporte{'s' if count != 1 else ''} ({format_percent(count, total)})."
    if main_type == "Plástico":
        message += " Esto apunta a reforzar acciones sobre botellas, envoltorios y empaques de un solo uso."
    elif main_type == "Orgánico":
        message += " Conviene separar restos naturales de residuos de comida dejados por visitantes."
    else:
        message += " La intervención puede enfocarse en recipientes, señalización o jornadas para este material."
    return message


def quantity_analysis(df: pd.DataFrame) -> str:
    if df.empty:
        return "No hay datos suficientes para estimar acumulación."
    total = len(df)
    main_quantity, count = top_value(df["quantity"])
    many = int((df["quantity"] == "Mucho").sum())
    medium = int((df["quantity"] == "Medio").sum())
    weighted_load = int(df["quantity_weight"].sum())
    average_load = float(df["quantity_weight"].mean())
    message = f"La categoría dominante es {main_quantity}, con {count} reporte{'s' if count != 1 else ''} ({format_percent(count, total)})."
    if many:
        message += f" Hay {many} punto{'s' if many != 1 else ''} marcado{'s' if many != 1 else ''} como 'Mucho', prioridad para limpieza."
    elif medium:
        message += " Predominan acumulaciones moderadas; es buen momento para intervenir antes de que aumenten."
    else:
        message += " La mayoría son acumulaciones pequeñas, útiles para mantenimiento preventivo."
    return f"{message} Carga ponderada: {weighted_load}; promedio: {average_load:.1f} de 3."


def daily_analysis(df: pd.DataFrame) -> str:
    if df.empty:
        return "No hay reportes en el periodo seleccionado."
    by_day = df.groupby("fecha").size()
    peak_date = by_day.idxmax()
    peak_count = int(by_day.max())
    first = int(by_day.iloc[0])
    last = int(by_day.iloc[-1])
    message = f"El día con más actividad fue {peak_date}, con {peak_count} reporte{'s' if peak_count != 1 else ''}."
    if len(by_day) > 1:
        if last > first:
            message += " La tendencia reciente sube frente al inicio del periodo."
        elif last < first:
            message += " La tendencia reciente baja frente al inicio del periodo."
        else:
            message += " La tendencia se mantiene estable entre el inicio y el cierre del periodo."
    return message


def load_park_boundary_geojson() -> dict[str, Any] | None:
    if not PARK_BOUNDARY_PATH.exists():
        return None
    return json.loads(PARK_BOUNDARY_PATH.read_text())


def selected_table_report(
    table_state: Any,
    source_df: pd.DataFrame,
) -> tuple[dict[str, Any] | None, str | None]:
    selection = getattr(table_state, "selection", None)
    if not selection:
        return None, None

    rows = getattr(selection, "rows", []) or []
    if not rows:
        return None, None

    row_index = rows[0]
    if row_index >= len(source_df):
        return None, None

    report = source_df.iloc[row_index].to_dict()
    return report, f"table:{report.get('id')}"


def build_leaflet_map_html(source_df: pd.DataFrame) -> str:
    map_columns = [
        "id",
        "latitude",
        "longitude",
        "waste_type",
        "quantity",
        "comment",
        "photo_url",
        "created_at_display",
        "in_park",
        "quantity_weight",
    ]
    records = source_df[map_columns].copy()
    records["latitude"] = records["latitude"].astype(float)
    records["longitude"] = records["longitude"].astype(float)
    records["in_park"] = records["in_park"].astype(bool)
    data_json = json.dumps(records.to_dict(orient="records"), ensure_ascii=False)
    color_json = json.dumps(COLOR_MAP, ensure_ascii=False)
    park_geojson = json.dumps(load_park_boundary_geojson(), ensure_ascii=False)
    center_lat = float(source_df["latitude"].mean()) if not source_df.empty else PNM_CENTER["latitude"]
    center_lng = (
        float(source_df["longitude"].mean()) if not source_df.empty else PNM_CENTER["longitude"]
    )

    return f"""
<!doctype html>
<html lang="es">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <link
      rel="stylesheet"
      href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css"
    />
    <style>
      html,
      body,
      #map {{
        width: 100%;
        height: 100%;
        min-height: 560px;
        margin: 0;
        font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      }}

      body {{
        background: #eef5f1;
      }}

      #map {{
        border-radius: 10px;
        overflow: hidden;
      }}

      .report-tooltip {{
        font-size: 12px;
        line-height: 1.35;
      }}

      .map-modal-backdrop {{
        position: absolute;
        z-index: 10000;
        inset: 0;
        display: none;
        align-items: center;
        justify-content: center;
        padding: 18px;
        background: rgba(15, 23, 42, 0.48);
      }}

      .map-modal-backdrop.is-open {{
        display: flex;
      }}

      .map-modal {{
        width: min(460px, 100%);
        max-height: calc(100% - 24px);
        overflow: auto;
        border-radius: 16px;
        background: white;
        box-shadow: 0 24px 70px rgba(15, 23, 42, 0.35);
        color: #1f2937;
      }}

      .map-modal-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        padding: 16px 18px 10px;
      }}

      .map-modal-title {{
        margin: 0;
        font-size: 1.25rem;
        font-weight: 800;
      }}

      .map-modal-close {{
        width: 34px;
        height: 34px;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        background: #ffffff;
        color: #334155;
        font-size: 24px;
        line-height: 1;
        cursor: pointer;
      }}

      .map-modal-body {{
        padding: 8px 18px 18px;
      }}

      .map-photo {{
        display: block;
        width: 100%;
        max-height: 280px;
        object-fit: cover;
        border-radius: 12px;
        background: #e2e8f0;
      }}

      .map-image-link {{
        display: block;
        margin: 12px 0 16px;
        padding: 10px 12px;
        border: 1px solid #dbe4ea;
        border-radius: 8px;
        color: #0f4f45;
        text-align: center;
        text-decoration: none;
        font-weight: 700;
      }}

      .map-no-photo {{
        margin-bottom: 14px;
        padding: 14px;
        border-radius: 10px;
        background: #eaf2ff;
        color: #164e63;
      }}

      .map-detail {{
        margin: 10px 0;
        font-size: 0.96rem;
        line-height: 1.45;
      }}

      .map-legend {{
        padding: 8px 10px;
        border-radius: 8px;
        background: rgba(255, 255, 255, 0.92);
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.16);
        color: #1f2937;
        font-size: 12px;
        font-weight: 700;
      }}

      .legend-swatch {{
        display: inline-block;
        width: 12px;
        height: 12px;
        margin-right: 6px;
        border: 2px solid #047857;
        border-radius: 3px;
        background: rgba(16, 185, 129, 0.22);
        vertical-align: -2px;
      }}

    </style>
  </head>
  <body>
    <div id="map"></div>
    <div id="reportModal" class="map-modal-backdrop" role="dialog" aria-modal="true">
      <article class="map-modal">
        <header class="map-modal-header">
          <h2 id="modalTitle" class="map-modal-title">Detalle del reporte</h2>
          <button id="modalClose" class="map-modal-close" type="button" aria-label="Cerrar">×</button>
        </header>
        <div id="modalBody" class="map-modal-body"></div>
      </article>
    </div>

    <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
    <script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
    <script>
      const reports = {data_json};
      const wasteColors = {color_json};
      const parkBoundary = {park_geojson};
      const center = [{center_lat:.6f}, {center_lng:.6f}];
      const map = L.map("map", {{ zoomControl: true }}).setView(center, 14);
      const modal = document.querySelector("#reportModal");
      const modalBody = document.querySelector("#modalBody");
      const modalTitle = document.querySelector("#modalTitle");
      const modalClose = document.querySelector("#modalClose");

      L.tileLayer("https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png", {{
        maxZoom: 19,
        attribution: "&copy; OpenStreetMap",
      }}).addTo(map);

      if (parkBoundary) {{
        const parkLayer = L.geoJSON(parkBoundary, {{
          interactive: false,
          style: {{
            color: "#047857",
            weight: 3,
            opacity: 0.95,
            fillColor: "#10b981",
            fillOpacity: 0.14,
          }},
        }}).addTo(map);

        const legend = L.control({{ position: "bottomleft" }});
        legend.onAdd = () => {{
          const div = L.DomUtil.create("div", "map-legend");
          div.innerHTML = '<span class="legend-swatch"></span>Límite PNM (STRI)';
          return div;
        }};
        legend.addTo(map);
      }}

      function escapeHtml(value) {{
        return String(value ?? "")
          .replaceAll("&", "&amp;")
          .replaceAll("<", "&lt;")
          .replaceAll(">", "&gt;")
          .replaceAll('"', "&quot;")
          .replaceAll("'", "&#039;");
      }}

      function detail(label, value) {{
        return `<p class="map-detail"><strong>${{escapeHtml(label)}}:</strong> ${{escapeHtml(value)}}</p>`;
      }}

      function openReportModal(report) {{
        const photoUrl = String(report.photo_url || "");
        const photoHtml = photoUrl
          ? `<img class="map-photo" src="${{escapeHtml(photoUrl)}}" alt="Foto del reporte #${{escapeHtml(report.id)}}" />
             <a class="map-image-link" href="${{escapeHtml(photoUrl)}}" target="_blank" rel="noreferrer">Abrir imagen</a>`
          : `<div class="map-no-photo">Este reporte no tiene foto asociada.</div>`;

        modalTitle.textContent = `Detalle del reporte #${{report.id ?? ""}}`;
        modalBody.innerHTML = `
          ${{photoHtml}}
          ${{detail("Tipo", report.waste_type || "Sin dato")}}
          ${{detail("Cantidad", report.quantity || "Sin dato")}}
          ${{detail("Fecha", report.created_at_display || "Sin fecha")}}
          ${{detail("Dentro del parque", report.in_park ? "Sí" : "No")}}
          ${{detail("Ubicación", `${{Number(report.latitude).toFixed(6)}}, ${{Number(report.longitude).toFixed(6)}}`)}}
          ${{detail("Comentario", report.comment || "Sin comentario")}}
        `;
        modal.classList.add("is-open");
      }}

      function closeModal() {{
        modal.classList.remove("is-open");
      }}

      modalClose.addEventListener("click", closeModal);
      modal.addEventListener("click", (event) => {{
        if (event.target === modal) {{
          closeModal();
        }}
      }});
      document.addEventListener("keydown", (event) => {{
        if (event.key === "Escape") {{
          closeModal();
        }}
      }});

      if (reports.length > 0) {{
        const heatPoints = reports.map((report) => [
          Number(report.latitude),
          Number(report.longitude),
          Number(report.quantity_weight || 1),
        ]);
        L.heatLayer(heatPoints, {{
          radius: 34,
          blur: 28,
          maxZoom: 18,
          minOpacity: 0.28,
          gradient: {{
            0.20: "#38bdf8",
            0.45: "#a3e635",
            0.70: "#facc15",
            1.00: "#ef4444",
          }},
        }}).addTo(map);

        const bounds = [];
        reports.forEach((report) => {{
          const lat = Number(report.latitude);
          const lng = Number(report.longitude);
          if (!Number.isFinite(lat) || !Number.isFinite(lng)) {{
            return;
          }}

          const color = wasteColors[report.waste_type] || "#0f766e";
          const marker = L.circleMarker([lat, lng], {{
            radius: 8,
            color: "#ffffff",
            weight: 2,
            fillColor: color,
            fillOpacity: 0.95,
          }});
          marker.bindTooltip(
            `<div class="report-tooltip"><strong>Reporte #${{escapeHtml(report.id)}}</strong><br>` +
              `${{escapeHtml(report.waste_type)}}<br>Cantidad: ${{escapeHtml(report.quantity)}}<br>` +
              `<small>Click para ver detalle</small></div>`
          );
          marker.on("click", () => openReportModal(report));
          marker.addTo(map);
          bounds.push([lat, lng]);
        }});

        if (bounds.length > 1) {{
          map.fitBounds(bounds, {{ padding: [36, 36], maxZoom: 16 }});
        }} else if (bounds.length === 1) {{
          map.setView(bounds[0], 16);
        }}
      }}

      setTimeout(() => map.invalidateSize(), 120);
      window.addEventListener("resize", () => map.invalidateSize());
    </script>
  </body>
</html>
"""


@st.dialog("Detalle del reporte")
def report_modal(report: dict[str, Any]) -> None:
    report_id = report.get("id", "sin ID")
    photo_url = clean_text(report.get("photo_url"), "")
    comment = clean_text(report.get("comment"), "Sin comentario")
    created_at = clean_text(report.get("created_at_display") or report.get("created_at"), "Sin fecha")
    in_park = "Sí" if bool(report.get("in_park")) else "No"

    if photo_url:
        st.image(photo_url, caption=f"Foto del reporte #{report_id}", use_container_width=True)
        st.link_button("Abrir imagen", photo_url, use_container_width=True)
    else:
        st.info("Este reporte no tiene foto asociada.")

    st.markdown(f"**Tipo:** {clean_text(report.get('waste_type'), 'Sin dato')}")
    st.markdown(f"**Cantidad:** {clean_text(report.get('quantity'), 'Sin dato')}")
    st.markdown(f"**Fecha:** {created_at}")
    st.markdown(f"**Dentro del parque:** {in_park}")
    st.markdown(
        f"**Ubicación:** {float(report.get('latitude', 0)):.6f}, "
        f"{float(report.get('longitude', 0)):.6f}"
    )
    st.markdown(f"**Comentario:** {comment}")


st.title("Monitoreo ciudadano de residuos sólidos")
st.caption("Parque Natural Metropolitano")

today = dt.date.today()
with st.sidebar:
    st.header("Filtros")
    selected_types = st.multiselect("Tipo de residuo", WASTE_TYPES, default=WASTE_TYPES)
    selected_quantities = st.multiselect("Cantidad", QUANTITIES, default=QUANTITIES)
    date_range = st.date_input(
        "Rango de fechas",
        value=(today - dt.timedelta(days=30), today),
    )
    in_park_filter = st.selectbox(
        "Cobertura",
        ["Todos", "Dentro del parque", "Fuera del parque"],
    )
    refresh = st.button("Actualizar", use_container_width=True)

if not selected_types or not selected_quantities:
    reports = []
else:
    try:
        reports = fetch_json(
            "/api/reports",
            build_params(selected_types, selected_quantities, date_range, in_park_filter),
        )
    except requests.RequestException as exc:
        st.error(f"No se pudo conectar con la API: {exc}")
        st.stop()

df = reports_to_dataframe(reports)

metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
total = len(df)
in_park_total = int(df["in_park"].sum()) if not df.empty else 0
top_type = df["waste_type"].mode().iat[0] if not df.empty else "Sin datos"
heavy_reports = int((df["quantity"] == "Mucho").sum()) if not df.empty else 0

metric_col1.metric("Reportes", total)
metric_col2.metric("Dentro del parque", in_park_total)
metric_col3.metric("Residuo principal", top_type)
metric_col4.metric("Cantidad 'Mucho'", heavy_reports)

map_col, chart_col = st.columns([1.3, 1])
selected_report = None
selected_report_key = None

with map_col:
    st.subheader("Mapa interactivo")
    st.caption("Click en un punto para abrir el detalle. El heatmap muestra concentración.")
    if df.empty:
        st.info("No hay reportes con los filtros seleccionados.")
    else:
        components.html(build_leaflet_map_html(df), height=560)
    st.info(map_analysis(df))

with chart_col:
    st.subheader("Reportes por tipo")
    if df.empty:
        st.info("Sin datos para graficar.")
    else:
        by_type = df.groupby("waste_type").size().reset_index(name="reportes")
        fig_type = px.bar(
            by_type,
            x="waste_type",
            y="reportes",
            color="waste_type",
            color_discrete_map=COLOR_MAP,
            labels={"waste_type": "Tipo", "reportes": "Reportes"},
        )
        fig_type.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_type, use_container_width=True)
    st.info(type_analysis(df))

    st.subheader("Cantidad reportada")
    if df.empty:
        st.info("Sin datos para graficar.")
    else:
        by_quantity = (
            df.groupby("quantity")
            .size()
            .reindex(QUANTITIES, fill_value=0)
            .reset_index(name="reportes")
        )
        fig_quantity = px.bar(
            by_quantity,
            x="quantity",
            y="reportes",
            color="quantity",
            color_discrete_map={"Poco": "#6ee7b7", "Medio": "#38bdf8", "Mucho": "#f97316"},
            labels={"quantity": "Cantidad", "reportes": "Reportes"},
        )
        fig_quantity.update_layout(showlegend=False, margin=dict(l=10, r=10, t=10, b=10))
        st.plotly_chart(fig_quantity, use_container_width=True)
    st.info(quantity_analysis(df))

st.subheader("Tendencia diaria")
if df.empty:
    st.info("Sin reportes en el periodo.")
else:
    by_day = df.groupby("fecha").size().reset_index(name="reportes")
    fig_day = px.line(
        by_day,
        x="fecha",
        y="reportes",
        markers=True,
        labels={"fecha": "Fecha", "reportes": "Reportes"},
    )
    fig_day.update_traces(line_color="#0f766e")
    fig_day.update_layout(margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig_day, use_container_width=True)
st.info(daily_analysis(df))

st.subheader("Registros")
if df.empty:
    st.write("No hay registros para mostrar.")
else:
    table_source_df = df.reset_index(drop=True)
    visible_columns = [
        "id",
        "created_at_display",
        "photo_url",
        "waste_type",
        "quantity",
        "latitude",
        "longitude",
        "in_park",
        "comment",
    ]
    table_state = st.dataframe(
        table_source_df[visible_columns],
        use_container_width=True,
        hide_index=True,
        row_height=86,
        on_select="rerun",
        selection_mode="single-row",
        key=f"reports_table_{st.session_state.get('reports_table_nonce', 0)}",
        column_config={
            "id": st.column_config.NumberColumn("ID", width="small"),
            "created_at_display": st.column_config.TextColumn("Fecha"),
            "photo_url": st.column_config.ImageColumn("Foto", width="small"),
            "waste_type": st.column_config.TextColumn("Tipo"),
            "quantity": st.column_config.TextColumn("Cantidad"),
            "latitude": st.column_config.NumberColumn("Latitud", format="%.6f"),
            "longitude": st.column_config.NumberColumn("Longitud", format="%.6f"),
            "in_park": st.column_config.CheckboxColumn("Dentro"),
            "comment": st.column_config.TextColumn("Comentario"),
        },
    )
    table_report, table_report_key = selected_table_report(table_state, table_source_df)
    if table_report_key:
        selected_report = table_report
        selected_report_key = table_report_key

if selected_report and selected_report_key:
    st.session_state["reports_table_nonce"] = st.session_state.get("reports_table_nonce", 0) + 1
    report_modal(selected_report)

if refresh:
    st.rerun()
