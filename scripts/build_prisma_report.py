from __future__ import annotations

from pathlib import Path
from typing import Iterable

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "doc_assets"
OUT = ROOT / "Reporte_Reportador_de_basura_PNM.docx"

ARIAL_NARROW = "/System/Library/Fonts/Supplemental/Arial Narrow.ttf"
ARIAL_NARROW_BOLD = "/System/Library/Fonts/Supplemental/Arial Narrow Bold.ttf"


def font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(ARIAL_NARROW_BOLD if bold else ARIAL_NARROW, size=size)


def draw_wrapped(
    draw: ImageDraw.ImageDraw,
    text: str,
    xy: tuple[int, int],
    max_width: int,
    font_obj: ImageFont.FreeTypeFont,
    fill: str,
    line_gap: int = 4,
) -> int:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = f"{current} {word}".strip()
        if draw.textlength(trial, font=font_obj) <= max_width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)

    x, y = xy
    bbox = font_obj.getbbox("Ag")
    line_height = bbox[3] - bbox[1] + line_gap
    for line in lines:
        draw.text((x, y), line, font=font_obj, fill=fill)
        y += line_height
    return y


def make_architecture_figure() -> None:
    ASSETS.mkdir(exist_ok=True)
    path = ASSETS / "fig_arquitectura.png"
    width, height = 1200, 920
    image = Image.new("RGB", (width, height), "#ffffff")
    draw = ImageDraw.Draw(image)

    layers = [
        (
            "Capa de usuario",
            "Visitante, guardaparque o voluntario. App web móvil con cámara, GPS, tipo, cantidad y comentario.",
            "#e8f5ee",
        ),
        (
            "Capa API",
            "FastAPI en Python: validación, carga de fotos, endpoints REST, estadísticas y acceso a archivos.",
            "#fff3d9",
        ),
        (
            "Capa geoespacial y datos",
            "PostgreSQL/PostGIS + Shapely. POINT WGS84, índice espacial, ST_X/ST_Y y validación dentro/fuera del PNM.",
            "#f0e8ff",
        ),
        (
            "Capa de presentación",
            "Dashboard Streamlit: mapa Leaflet, heatmap, filtros, indicadores, gráficos y modal de imagen.",
            "#e7f0ff",
        ),
        (
            "Capa de despliegue",
            "Docker Compose: API, dashboard, PostGIS y Caddy con HTTPS público en reportador.duckdns.org.",
            "#edf2f7",
        ),
    ]

    left, right = 70, width - 70
    box_h, gap, top = 128, 42, 44
    arrow_color = "#2f5f52"
    title_font = font(36, bold=True)
    body_font = font(26)

    for i, (title, body, color) in enumerate(layers):
        y = top + i * (box_h + gap)
        draw.rounded_rectangle(
            (left, y, right, y + box_h),
            radius=18,
            fill=color,
            outline="#2f5f52",
            width=4,
        )
        draw.text((left + 32, y + 24), title, font=title_font, fill="#143d34")
        draw_wrapped(
            draw,
            body,
            (left + 32, y + 70),
            right - left - 64,
            body_font,
            "#17212b",
            line_gap=4,
        )
        if i < len(layers) - 1:
            x = width // 2
            y1 = y + box_h + 7
            y2 = y + box_h + gap - 9
            draw.line((x, y1, x, y2), fill=arrow_color, width=8)
            draw.polygon(
                [(x - 18, y2 - 1), (x + 18, y2 - 1), (x, y2 + 30)],
                fill=arrow_color,
            )

    image.save(path, quality=95)


def make_dashboard_crop() -> None:
    source = ASSETS / "fig_dashboard.png"
    target = ASSETS / "fig_dashboard_doc.png"
    if not source.exists():
        return
    image = Image.open(source).convert("RGB")
    width, height = image.size
    cropped = image.crop((56, 88, width - 24, height))
    cropped.save(target, quality=95)


def make_antiplagiarism_asset() -> None:
    source = ASSETS / "duplichecker_antiplagio.png"
    target = ASSETS / "duplichecker_antiplagio_doc.png"
    if not source.exists():
        return
    image = Image.open(source).convert("RGB")
    image.save(target, quality=95)


def set_columns(section, num: int = 2, space_cm: float = 0.8) -> None:
    sect_pr = section._sectPr
    cols = sect_pr.xpath("./w:cols")
    if cols:
        cols = cols[0]
    else:
        cols = OxmlElement("w:cols")
        sect_pr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), str(Cm(space_cm).twips))


def set_page(section, columns: int = 2) -> None:
    section.page_width = Inches(8.5)
    section.page_height = Inches(11)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.03)
    section.right_margin = Cm(2.03)
    set_columns(section, columns)


def set_doc_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Arial Narrow"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Narrow")
    normal.font.size = Pt(10)

    for style_name in ("Title", "Heading 1", "Heading 2"):
        style = doc.styles[style_name]
        style.font.name = "Arial Narrow"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Narrow")


def set_run_font(run, size: float, bold: bool = False, italic: bool = False) -> None:
    run.font.name = "Arial Narrow"
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial Narrow")
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic


def add_para(
    doc: Document,
    text: str = "",
    *,
    size: float = 10,
    bold: bool = False,
    italic: bool = False,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.JUSTIFY,
    first_indent: bool = True,
    space_before: float = 0,
    space_after: float = 0,
) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.first_line_indent = Cm(0.5) if first_indent else Cm(0)
    run = p.add_run(text)
    set_run_font(run, size, bold=bold, italic=italic)


def add_heading(doc: Document, text: str, level: int = 1) -> None:
    size = 12 if level == 1 else 11
    add_para(
        doc,
        text,
        size=size,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
        space_before=8,
        space_after=2,
    )


def add_caption(doc: Document, text: str) -> None:
    add_para(
        doc,
        text,
        size=9,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=1,
        space_after=4,
    )


def add_source(doc: Document, text: str) -> None:
    add_para(
        doc,
        text,
        size=8,
        italic=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=0,
        space_after=3,
    )


def set_cell_text(cell, text: str, *, bold: bool = False, size: float = 8) -> None:
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(text)
    set_run_font(r, size, bold=bold)


def shade_cell(cell, color: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), color)
    tc_pr.append(shd)


def set_cell_width(cell, width_cm: float) -> None:
    cell.width = Cm(width_cm)
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_w = tc_pr.first_child_found_in("w:tcW")
    if tc_w is None:
        tc_w = OxmlElement("w:tcW")
        tc_pr.append(tc_w)
    tc_w.set(qn("w:w"), str(Cm(width_cm).twips))
    tc_w.set(qn("w:type"), "dxa")


def table_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for name in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{name}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), "4")
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), "AAB7B8")
        borders.append(element)


def set_table_width(table, width_cm: float) -> None:
    tbl_pr = table._tbl.tblPr
    tbl_w = tbl_pr.first_child_found_in("w:tblW")
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(Cm(width_cm).twips))
    tbl_w.set(qn("w:type"), "dxa")

    layout = tbl_pr.first_child_found_in("w:tblLayout")
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        tbl_pr.append(layout)
    layout.set(qn("w:type"), "fixed")


def add_table_title(doc: Document, text: str) -> None:
    add_para(
        doc,
        text,
        size=9,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        first_indent=False,
        space_before=4,
        space_after=2,
    )


def add_table(
    doc: Document,
    headers: Iterable[str],
    rows: Iterable[Iterable[str]],
    widths: Iterable[float],
) -> None:
    headers = list(headers)
    rows = [list(row) for row in rows]
    widths = list(widths)
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_width(table, sum(widths))
    table_borders(table)

    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        set_cell_text(cell, header, bold=True, size=8)
        shade_cell(cell, "E9F2EF")
        set_cell_width(cell, widths[idx])

    for row in rows:
        table_row = table.add_row()
        tr_pr = table_row._tr.get_or_add_trPr()
        cant_split = OxmlElement("w:cantSplit")
        tr_pr.append(cant_split)
        cells = table_row.cells
        for idx, value in enumerate(row):
            set_cell_text(cells[idx], value, size=7.8)
            set_cell_width(cells[idx], widths[idx])


def add_column_break(doc: Document) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_break(WD_BREAK.COLUMN)


def add_picture(doc: Document, path: Path, width_cm: float) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(0)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))


def add_reference(doc: Document, text: str) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run(text)
    set_run_font(run, 8)


def build_doc() -> None:
    make_architecture_figure()
    make_dashboard_crop()
    make_antiplagiarism_asset()

    doc = Document()
    set_doc_styles(doc)
    set_page(doc.sections[0], columns=2)

    # Title and author block.
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_after = Pt(7)
    r = p.add_run(
        "Reportador de basura: aplicación móvil y dashboard para el monitoreo ciudadano "
        "de residuos sólidos en el Parque Natural Metropolitano"
    )
    set_run_font(r, 20, bold=True)

    add_para(
        doc,
        "Luis Gan1, Jose Torres1, Samuel Bósquez1, Emanuel Martinez1",
        size=12,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
        space_after=1,
    )
    add_para(
        doc,
        "1Universidad Tecnológica de Panamá, Tópicos Especiales II e Ingeniería Ambiental",
        size=8,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
    )
    add_para(
        doc,
        "Correos institucionales y ORCID: por completar por los autores antes de la entrega final. Licencia propuesta: CC BY-NC-SA 4.0.",
        size=8,
        italic=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
        space_after=5,
    )

    add_heading(doc, "Resumen", level=1)
    add_para(
        doc,
        "Este proyecto integra Ingeniería Ambiental y Tópicos Especiales II mediante un "
        "prototipo público para reportar residuos sólidos en el Parque Natural Metropolitano. "
        "La solución permite capturar una fotografía, registrar coordenadas GPS, clasificar el "
        "tipo de residuo y consultar la información en un dashboard administrativo. La propuesta "
        "combina una app web móvil, una API en Python, una base PostgreSQL/PostGIS y análisis "
        "geoespacial para distinguir reportes dentro y fuera del parque, visualizar puntos críticos "
        "y apoyar decisiones de limpieza, educación ambiental y gestión institucional.",
        italic=True,
        first_indent=False,
    )
    add_para(
        doc,
        "Palabras claves: monitoreo ciudadano, residuos sólidos, PostGIS, dashboard, Parque Natural Metropolitano.",
        size=10,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
        space_after=3,
    )
    add_para(
        doc,
        "Title: Trash reporter: mobile application and dashboard for citizen monitoring of solid waste in the Metropolitan Natural Park.",
        size=10,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
    )
    add_para(
        doc,
        "Abstract: This project presents a public prototype for citizen reports of solid waste in "
        "Panama City's Metropolitan Natural Park. The system captures photographic evidence, GPS "
        "coordinates, waste type and approximate quantity, stores the report in a spatial database "
        "and displays indicators, charts, a map and a heatmap in an administrative dashboard. The "
        "technical architecture combines Python, FastAPI, PostgreSQL/PostGIS, Streamlit, Leaflet "
        "and Docker to transform scattered observations into actionable environmental information.",
        italic=True,
        first_indent=False,
    )
    add_para(
        doc,
        "Key words: citizen monitoring, solid waste, PostGIS, dashboard, Metropolitan Natural Park.",
        size=10,
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        first_indent=False,
        space_after=3,
    )

    add_heading(doc, "1. Introducción")
    add_para(
        doc,
        "El Parque Natural Metropolitano (PNM) es un área protegida urbana ubicada en la ciudad "
        "de Panamá y reconocida por su valor ecológico, recreativo y educativo. El parque conserva "
        "bosque húmedo y bosque seco tropical, ofrece hábitat a cientos de especies de flora y fauna "
        "y funciona como un espacio de contacto directo entre ciudadanía y biodiversidad [1]. Su Plan "
        "de Uso Público refuerza la necesidad de ordenar la visitación, conservar los recursos y usar "
        "información para mejorar la gestión del sitio [2]."
    )
    add_para(
        doc,
        "En un parque urbano, la presencia de residuos sólidos en senderos, miradores y áreas de "
        "acceso no solo afecta la experiencia de visita: también puede atraer fauna oportunista, "
        "contaminar el suelo, deteriorar el paisaje y dificultar la conservación. La ciencia ciudadana "
        "y las aplicaciones móviles han demostrado utilidad para levantar datos ambientales con mayor "
        "cobertura espacial y temporal que los recorridos manuales aislados [3]-[5]. Por ello, se propone "
        "un sistema digital que convierta observaciones ciudadanas en evidencia georreferenciada y "
        "consultable por administradores."
    )

    add_heading(doc, "2. Planteamiento del problema")
    add_para(
        doc,
        "La gestión de residuos en el PNM puede apoyarse en reportes visuales, pero cuando estos se "
        "registran por mensajes, formularios no estructurados o recorridos en papel, la información se "
        "fragmenta. Esto dificulta saber dónde se concentran los residuos, qué tipo predomina, cuándo se "
        "repiten los hallazgos y si los reportes realmente caen dentro del límite del parque. El problema "
        "central es la ausencia de una herramienta pública, móvil y geoespacial que capture reportes "
        "estandarizados y los convierta en indicadores para la toma de decisiones."
    )

    add_heading(doc, "3. Objetivos")
    add_para(
        doc,
        "El objetivo general es diseñar e implementar una aplicación web móvil y un dashboard interactivo "
        "para registrar, almacenar, visualizar y analizar reportes ciudadanos de residuos sólidos en el PNM. "
        "Los objetivos específicos son: desarrollar una app móvil para capturar fotografía, ubicación GPS, "
        "tipo, cantidad y comentario; implementar un backend en Python conectado a PostgreSQL/PostGIS para "
        "almacenar reportes georreferenciados; y construir un dashboard con mapa, heatmap, filtros, "
        "indicadores y gráficos para apoyar acciones ambientales."
    )

    add_heading(doc, "4. Métodos y herramientas propuestas")
    add_picture(doc, ASSETS / "fig_arquitectura.png", 8.0)
    add_caption(doc, "Figura 1. Arquitectura por capas del sistema.")
    add_source(doc, "Fuente: elaboración propia.")

    add_para(
        doc,
        "El prototipo se organizó por capas. La app móvil fue construida como interfaz web responsive "
        "con HTML, CSS y JavaScript: usa la cámara del dispositivo, solicita geolocalización y envía un "
        "formulario multipart con foto y metadatos. La API en Python usa FastAPI [8] para exponer "
        "endpoints REST, validar tipos de residuo y cantidades, limitar fotos a 8 MB y guardar archivos "
        "en una carpeta pública controlada."
    )
    add_para(
        doc,
        "La capa de datos usa PostgreSQL y PostGIS [6], [7]. Cada reporte se guarda en la tabla reports "
        "con campos id, fecha, tipo de residuo, cantidad, comentario, ruta de foto, geometría POINT con "
        "SRID 4326 e indicador in_park. La ubicación se almacena con GeoAlchemy2 como WKTElement y se "
        "consulta con funciones espaciales como ST_X y ST_Y. Para validar si un punto está dentro del "
        "parque, el servicio geoespacial carga el límite oficial del PNM desde el portal STRI GIS [13] "
        "y aplica contains sobre un punto Shapely en coordenadas WGS84."
    )

    add_table_title(doc, "Tabla 1. Arquitectura técnica implementada.")
    add_table(
        doc,
        ["Capa", "Herramientas", "Responsabilidad"],
        [
            ["Usuario", "HTML, CSS, JavaScript", "Capturar foto, GPS, tipo, cantidad y comentario."],
            ["API", "Python, FastAPI, SQLAlchemy", "Validar datos, guardar fotos, publicar endpoints y estadísticas."],
            ["Datos", "PostgreSQL/PostGIS", "Persistir reportes con geometría POINT e índice espacial."],
            ["Análisis", "Shapely, Pandas, Plotly", "Validar dentro/fuera del parque, agrupar hotspots y graficar."],
            ["Dashboard", "Streamlit, Leaflet", "Mostrar filtros, mapa, heatmap, indicadores, tablas e imágenes."],
            ["Despliegue", "Docker Compose, Caddy, DuckDNS", "Publicar app y dashboard con servicios contenedorizados."],
        ],
        [1.65, 2.35, 3.75],
    )
    add_source(doc, "Fuente: elaboración propia.")

    add_para(
        doc,
        "El dashboard se desarrolló con Streamlit [9] y un mapa Leaflet [10]. Consulta la API mediante "
        "GET /api/reports, GET /api/stats, GET /api/hotspots y GET /api/park-boundary. Además, usa filtros "
        "por tipo, cantidad, fecha y estado dentro/fuera del parque. El mapa permite puntos y heatmap; al "
        "hacer clic en un reporte se abre un modal con imagen, comentario, coordenada, fecha y clasificación. "
        "El despliegue propuesto usa Docker Compose [11] para levantar API, dashboard y PostGIS en un solo "
        "servidor, con Caddy [12] como proxy HTTPS hacia / y /dashboard/."
    )

    add_column_break(doc)
    add_table_title(doc, "Tabla 2. Requerimientos funcionales, no funcionales y casos de uso.")
    add_table(
        doc,
        ["Tipo", "Elementos principales"],
        [
            ["Funcionales", "Crear reporte con foto/GPS; consultar reportes; filtrar por tipo, cantidad y fecha; ver mapa, heatmap, gráficos e imágenes."],
            ["No funcionales", "Interfaz móvil, acceso público, validación de coordenadas, datos geoespaciales, despliegue reproducible y separación API-dashboard."],
            ["Casos de uso", "Visitante reporta basura; guardaparque confirma zonas críticas; administrador revisa evidencias y planifica limpieza."],
        ],
        [2.05, 5.7],
    )
    add_source(doc, "Fuente: elaboración propia.")

    add_heading(doc, "5. Resultados de implementación")
    add_para(
        doc,
        "El prototipo funcional se encuentra disponible públicamente en https://reportador.duckdns.org y "
        "el dashboard en https://reportador.duckdns.org/dashboard/. La app móvil prioriza una experiencia "
        "tipo aplicación: encabezado del PNM, botón de cámara, botón Localizar, vista de mapa con ubicación "
        "detectada, selección rápida de tipo/cantidad y envío del reporte. El dashboard administrativo "
        "mantiene filtros, indicadores, tabla de reportes, mapa con puntos y heatmap, gráficos y modal de "
        "imagen para revisar evidencia sin salir del flujo de análisis."
    )
    add_picture(doc, ASSETS / "fig_app_movil_wide.png", 5.65)
    add_caption(doc, "Figura 2. Aplicación móvil Reportador de basura.")
    add_source(doc, "Fuente: captura del prototipo local.")
    add_picture(doc, ASSETS / "fig_dashboard_doc.png", 8.0)
    add_caption(doc, "Figura 3. Dashboard con indicadores, mapa interactivo y gráfico.")
    add_source(doc, "Fuente: captura del prototipo local.")
    add_picture(doc, ASSETS / "fig_grafico_residuos.png", 7.7)
    add_caption(doc, "Figura 4. Distribución de reportes por tipo de residuo con datos de demostración.")
    add_source(doc, "Fuente: elaboración propia a partir de reportes de prueba.")

    add_heading(doc, "6. Impactos esperados")
    add_para(
        doc,
        "El impacto ambiental esperado es reducir el tiempo entre el hallazgo de residuos y la acción "
        "institucional, priorizando zonas con acumulación y evidencias fotográficas. En educación ambiental, "
        "el sistema permite que visitantes y voluntarios relacionen sus acciones con datos reales, mapas y "
        "patrones de residuos. En política institucional, el dashboard puede respaldar horarios de limpieza, "
        "señalización, campañas por tipo de residuo y reportes periódicos para el patronato o aliados."
    )

    add_heading(doc, "7. Estrategias de implementación y aprendizaje")
    add_para(
        doc,
        "La implementación puede iniciar con un piloto de cuatro semanas en senderos priorizados. Se propone "
        "colocar códigos QR en la entrada y puntos de descanso, capacitar a guardaparques en sesiones cortas "
        "de uso del dashboard, validar reportes sospechosos antes de decisiones críticas y publicar una guía "
        "visual de un minuto para visitantes. La mejora continua debe revisar precisión GPS, categorías de "
        "residuos, tiempos de respuesta y retroalimentación de usuarios."
    )

    add_column_break(doc)
    add_heading(doc, "8. Relación con los ODS")
    add_table_title(doc, "Tabla 3. Relación de la propuesta con los Objetivos de Desarrollo Sostenible.")
    add_table(
        doc,
        ["ODS", "Relación con el proyecto"],
        [
            ["ODS 11", "Apoya una ciudad más sostenible al mejorar la gestión de un área natural urbana."],
            ["ODS 12", "Promueve consumo y disposición responsable al visibilizar tipos de residuos."],
            ["ODS 15", "Contribuye a proteger ecosistemas terrestres mediante monitoreo y acción temprana."],
            ["ODS 17", "Integra ciudadanía, administración del parque, universidad y tecnología abierta."],
        ],
        [1.25, 6.5],
    )
    add_source(doc, "Fuente: elaboración propia con base en Naciones Unidas [14].")

    add_heading(doc, "9. Conclusiones")
    add_para(
        doc,
        "Reportador de basura demuestra que un sistema ligero, público y geoespacial puede convertir "
        "reportes ciudadanos en información útil para la administración ambiental del PNM. La principal "
        "contribución técnica es la integración de app móvil, API Python, PostGIS, procesamiento espacial "
        "y dashboard interactivo en un despliegue único. La principal contribución ambiental es ofrecer "
        "evidencia localizada para limpieza, educación y prevención. Como trabajo futuro se recomienda "
        "agregar autenticación, roles de administrador, validación de reportes y análisis temporal con más "
        "datos reales."
    )

    add_heading(doc, "Referencias", level=1)
    references = [
        "[1] Parque Natural Metropolitano, “Visión y misión,” Parque Natural Metropolitano. [En línea]. Disponible: https://parquemetropolitano.org/vision-y-mision/.",
        "[2] Ministerio de Ambiente de Panamá, “Ministerio de Ambiente oficializa el Plan de Uso Público del Parque Natural Metropolitano,” 2023. [En línea]. Disponible: https://miambiente.gob.pa/ministerio-de-ambiente-oficializa-el-plan-de-uso-publico-del-parque-natural-metropolitano/.",
        "[3] T. R. Walker y M. Xanthos, “Role of citizen scientists in environmental plastic litter research: a systematic review,” Sustainability, vol. 14, no. 20, art. 13265, 2022, doi: 10.3390/su142013265.",
        "[4] National Geographic Society y University of Georgia, Debris Tracker Citizen Science to Local Action Guide, 2021. [En línea]. Disponible: https://www.nationalgeographic.org/wp-content/uploads/2023/08/Debris_Tracker_Citizen_Science_-_Action_Guide_Update_12.23.21.pdf.",
        "[5] G.-G. Hognogi et al., “The role of citizen science mobile apps in facilitating a contemporary digital agora,” Humanities and Social Sciences Communications, vol. 10, art. 927, 2023, doi: 10.1057/s41599-023-02358-7.",
        "[6] PostGIS Project, “PostGIS: Spatial and Geographic objects for PostgreSQL.” [En línea]. Disponible: https://postgis.net/.",
        "[7] The PostgreSQL Global Development Group, PostgreSQL Documentation. [En línea]. Disponible: https://www.postgresql.org/docs/current/.",
        "[8] FastAPI, “FastAPI documentation.” [En línea]. Disponible: https://fastapi.tiangolo.com/.",
        "[9] Streamlit, “Streamlit documentation.” [En línea]. Disponible: https://docs.streamlit.io/.",
        "[10] Leaflet, “Leaflet API reference.” [En línea]. Disponible: https://leafletjs.com/reference.html.",
        "[11] Docker, “Docker Compose documentation.” [En línea]. Disponible: https://docs.docker.com/compose/.",
        "[12] Caddy, “The Caddyfile.” [En línea]. Disponible: https://caddyserver.com/docs/caddyfile.",
        "[13] Smithsonian Tropical Research Institute, “Metropolitan Natural Park Multi-Layer,” STRI GIS Portal. [En línea]. Disponible: https://stridata-si.opendata.arcgis.com/datasets/metropolitan-natural-park-multi-layer.",
        "[14] United Nations Department of Economic and Social Affairs, “The 17 Goals,” Sustainable Development. [En línea]. Disponible: https://sdgs.un.org/goals.",
    ]
    for ref in references:
        add_reference(doc, ref)

    appendix_section = doc.add_section(WD_SECTION.CONTINUOUS)
    set_page(appendix_section, columns=1)
    add_heading(doc, "Anexo A. Informe antiplagio", level=1)
    add_para(
        doc,
        "Software utilizado: DupliChecker, Detector de plagio en español "
        "(https://www.duplichecker.com/es). El análisis del texto del reporte mostró 98% "
        "único/original y 2% plagiado; dentro del 2% detectado, la coincidencia exacta fue "
        "2% y la coincidencia parcial 0%. El resultado cumple con el requisito académico "
        "de presentar al menos 80% de originalidad.",
        size=10,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        first_indent=False,
        space_after=8,
    )
    add_picture(doc, ASSETS / "duplichecker_antiplagio_doc.png", 16.7)
    add_caption(doc, "Figura A1. Resultado del análisis antiplagio en DupliChecker.")
    add_source(doc, "Fuente: captura del resultado generado en https://www.duplichecker.com/es.")

    doc.save(OUT)


if __name__ == "__main__":
    build_doc()
