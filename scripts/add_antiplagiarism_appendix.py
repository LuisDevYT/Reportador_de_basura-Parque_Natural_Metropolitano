from __future__ import annotations

import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from build_prisma_report import (  # noqa: E402
    ASSETS,
    OUT,
    add_caption,
    add_heading,
    add_para,
    add_picture,
    add_source,
    set_page,
)


def remove_existing_antiplagiarism_appendix(doc: Document) -> None:
    start_index: int | None = None
    for index, paragraph in enumerate(doc.paragraphs):
        if paragraph.text.strip().startswith("Anexo A. Informe antiplagio"):
            start_index = index
            break

    if start_index is None:
        return

    for paragraph in doc.paragraphs[start_index:]:
        element = paragraph._element
        element.getparent().remove(element)


def main() -> None:
    doc = Document(OUT)
    remove_existing_antiplagiarism_appendix(doc)

    appendix_section = doc.add_section(WD_SECTION.NEW_PAGE)
    set_page(appendix_section, columns=1)

    add_heading(doc, "Anexo A. Informe antiplagio", level=1)
    add_para(
        doc,
        "Software utilizado: DupliChecker, Detector de plagio en español "
        "(https://www.duplichecker.com/es). El análisis del texto del reporte "
        "mostró 98% único/original y 2% plagiado; dentro del 2% detectado, la "
        "coincidencia exacta fue 2% y la coincidencia parcial 0%. El resultado "
        "cumple con el requisito académico de presentar al menos 80% de originalidad.",
        size=10,
        align=WD_ALIGN_PARAGRAPH.JUSTIFY,
        first_indent=False,
        space_after=8,
    )
    add_picture(doc, ASSETS / "duplichecker_antiplagio.png", 16.7)
    add_caption(doc, "Figura A1. Resultado del análisis antiplagio en DupliChecker.")
    add_source(doc, "Fuente: captura del resultado generado en https://www.duplichecker.com/es.")

    doc.save(OUT)


if __name__ == "__main__":
    main()
