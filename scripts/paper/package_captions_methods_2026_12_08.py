"""Create an editable Word draft containing current figure captions and Methods.

This is a formatting-only export. It reads the dated Markdown sources, does not
alter them, and refuses to overwrite an existing Word document.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "dissemination/paper_accumulation/draft_2026-11-15"
CAPTIONS = BASE / "figure_captions_draft_2026-12-08.md"
METHODS = BASE / "methods_draft_2026-12-08.md"
OUTPUT = BASE / "figure_captions_and_methods_draft_2026-12-08.docx"


EQUATIONS = {
    r"P(\mathrm{right}\mid c)=l+\frac{1-g-l}{1+\exp[-s(c-m)]},":
        "P(right | c) = l + (1 − g − l) / {1 + exp[−s(c − m)]}",
    r"p(t)=p_0+(p_\infty-p_0)\{1-\exp[-(t-0.3)/\tau]\}":
        "p(t) = p₀ + (p∞ − p₀){1 − exp[−(t − 0.3)/τ]}",
    r"dX_i(t)=\left[g f\{M_i(t)\}+b+s_v Z_i-\lambda\{X_i(t)-za\}\right]dt+dW_i(t),":
        "dXᵢ(t) = [g f{Mᵢ(t)} + b + sᵥZᵢ − λ{Xᵢ(t) − za}]dt + dWᵢ(t)",
    r"\mathrm{NLL}=-\sum_{c,k}n_{kc}\log \widehat P(k\mid c,R)":
        "NLL = −Σc,k nₖc log P̂(k | c, R)",
    r"-\sum_{c,k,b}n_{bkc}\log \widehat P(b\mid k,c,R),":
        "       − Σc,k,b n_bkc log P̂(b | k, c, R)",
    r"\mathrm{bits/trial}=-\frac{\mathrm{NLL}_{test}}{n_{test}\ln 2}.":
        "bits/trial = −NLLtest / (ntest ln 2)",
    r"\mathrm{BIC}=2\,\mathrm{NLL}_{full}+k\ln(n_{full}),":
        "BIC = 2 NLLfull + k ln(nfull)",
    r"y(t)=A\exp(-t/\tau),\qquad A\geq0,":
        "y(t) = A exp(−t/τ),    A ≥ 0",
    r"f(M)=\mathrm{sign}(M)|M|^{\gamma},\qquad 0.3\leq\gamma\leq3,":
        "f(M) = sign(M)|M|ᵞ,    0.3 ≤ γ ≤ 3",
    r"Y(t)=za+[X(t)-za](1+ut),":
        "Y(t) = za + [X(t) − za](1 + ut)",
}


def set_cell_margins(section) -> None:
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.8)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)


def add_page_number(section) -> None:
    paragraph = section.footer.paragraphs[0]
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    paragraph._p.append(field)


def add_inline_runs(paragraph, text: str) -> None:
    """Render the small Markdown subset used by the manuscript sources."""
    pattern = re.compile(r"(\*\*.*?\*\*|`.*?`)")
    for part in pattern.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        elif part.startswith("`") and part.endswith("`"):
            run = paragraph.add_run(part[1:-1])
            run.font.name = "Courier New"
            run._element.rPr.rFonts.set(qn("w:eastAsia"), "Courier New")
            run.font.size = Pt(9.5)
        else:
            paragraph.add_run(part)


def add_equation(document: Document, lines: list[str]) -> None:
    paragraph = document.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(6)
    paragraph.paragraph_format.space_after = Pt(6)
    for index, source in enumerate(lines):
        value = EQUATIONS.get(source, source)
        run = paragraph.add_run(value)
        run.font.name = "Cambria Math"
        run._element.rPr.rFonts.set(qn("w:eastAsia"), "Cambria Math")
        run.font.size = Pt(11)
        if index < len(lines) - 1:
            run.add_break()


def append_markdown(document: Document, markdown: str, *, skip_title: bool = False) -> None:
    equation_lines: list[str] = []
    in_equation = False
    for raw_line in markdown.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line == r"\[":
            in_equation = True
            equation_lines = []
            continue
        if line == r"\]":
            add_equation(document, equation_lines)
            in_equation = False
            equation_lines = []
            continue
        if in_equation:
            equation_lines.append(line)
            continue
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            title = line[level:].strip()
            if skip_title and level == 1:
                continue
            document.add_heading(title, level=min(level, 3))
            continue
        paragraph = document.add_paragraph()
        paragraph.paragraph_format.keep_together = False
        add_inline_runs(paragraph, line)
        if line.startswith("[AUTHOR TO SUPPLY"):
            for run in paragraph.runs:
                run.font.color.rgb = RGBColor(156, 54, 0)
                run.italic = True


def build(output: Path = OUTPUT) -> Path:
    if output.exists():
        raise FileExistsError(f"Refusing to overwrite existing output: {output}")
    for source in (CAPTIONS, METHODS):
        if not source.exists():
            raise FileNotFoundError(source)

    document = Document()
    section = document.sections[0]
    set_cell_margins(section)
    add_page_number(section)

    normal = document.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(11)
    normal.paragraph_format.line_spacing = 1.15
    normal.paragraph_format.space_after = Pt(6)

    for style_name, size in (("Title", 18), ("Heading 1", 15), ("Heading 2", 13), ("Heading 3", 11)):
        style = document.styles[style_name]
        style.font.name = "Arial"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor(0, 0, 0)

    properties = document.core_properties
    properties.title = "Figure captions and Methods draft"
    properties.subject = "Mouse motion-decision manuscript working draft"
    properties.comments = "Generated locally from dated Markdown sources; human author review required."

    document.add_heading("Figure captions and Methods", 0)
    subtitle = document.add_paragraph("Working manuscript draft · 8 December 2026")
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    notice = document.add_paragraph(
        "Generated from the current six-page Figures draft.pdf. Bracketed author fields are intentionally unresolved and must not be completed by inference."
    )
    notice.alignment = WD_ALIGN_PARAGRAPH.CENTER
    notice.runs[0].italic = True

    document.add_page_break()
    append_markdown(document, CAPTIONS.read_text(encoding="utf-8"))
    document.add_page_break()
    append_markdown(document, METHODS.read_text(encoding="utf-8"))

    output.parent.mkdir(parents=True, exist_ok=True)
    document.save(output)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    print(build(args.output))
