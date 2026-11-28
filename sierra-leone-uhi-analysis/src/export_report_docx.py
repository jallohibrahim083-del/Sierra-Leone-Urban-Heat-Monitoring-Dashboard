"""Convert REPORT.md into a styled Microsoft Word (.docx) document with tables and figures."""

from __future__ import annotations

from pathlib import Path
import re
import sys
from typing import List

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

from src.config import OUTPUT_FIGURES_DIR

SECTION_FIGURES = {
    "## 6. Exploratory Data Analysis (EDA)": [
        ("eda_histograms.png", "Figure 1. Exploratory Distributions of LST, NDVI, and Log Population Density."),
        ("eda_boxplots_district_season.png", "Figure 2. District-Level Land Surface Temperature by Season."),
        ("eda_scatterplots.png", "Figure 3. Bivariate Drivers of Urban Heat Islands in Sierra Leone."),
        ("eda_correlation_heatmap.png", "Figure 4. Pearson Correlation Matrix of Thermal and Urban Indicators."),
        ("eda_zone_year_heatmap.png", "Figure 5. Dry-Season Mean LST Across Study Zones (2020–2025)."),
        ("eda_urban_expansion_trends.png", "Figure 6. Long-Term Urban Expansion and Warming Trends (2015–2025)."),
    ],
    "## 8. Data Visualization": [
        ("viz_lst_and_uhi_maps.png", "Figure 7. Spatial Thermal Profiling: National LST and Freetown Peninsula UHI Intensity."),
        ("viz_district_choropleth.png", "Figure 8. District-Level Dry-Season Land Surface Temperature Choropleth."),
        ("viz_population_and_vegetation_maps.png", "Figure 9. Population Density and Vegetation Cover (NDVI) Spatial Maps."),
        ("viz_urban_hotspot_map.png", "Figure 10. Urban Heat Hotspot Triage Map Scaled by Population."),
    ],
    "## 9. Machine Learning Analysis": [
        ("ml_model_comparison.png", "Figure 11. Model Performance Comparison: XGBoost, Random Forest, and Linear Regression."),
    ],
    "## 10. Model Evaluation": [
        ("ml_residual_analysis.png", "Figure 12. Residual Diagnostics for Best-Performing Model (XGBoost)."),
        ("ml_feature_importance.png", "Figure 13. Feature Importance Ranking (XGBoost)."),
        ("ml_confusion_matrix.png", "Figure 14. Confusion Matrices for Urban Heat Hotspot Classification."),
    ],
}

INLINE_TOKEN_RE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`|\$[^$]+\$)")


def _clean_math_text(expr: str) -> str:
    """Convert inline LaTeX math snippets into clean readable Unicode text for Word."""
    replacements = {
        r"\text{LST}_{\text{obs}}": "LST_obs",
        r"\overline{\text{LST}}_{\text{rural}(y, s)}": "Mean_LST_rural(y,s)",
        r"\text{Heat-Risk Score}": "Heat-Risk Score",
        r"\text{LST}_{\text{norm}}": "LST_norm",
        r"\text{Pop}_{\text{norm}}": "Pop_norm",
        r"\text{VegDeficit}_{\text{norm}}": "VegDeficit_norm",
        r"\bar{T}_s": "Mean(T_s)",
        r"\Delta T": "ΔT",
        r"\ge": "≥",
        r"\le": "≤",
        r"\times": "×",
        r"\cdot": "·",
        r"\rho": "ρ",
        r"\ln": "ln",
        r"\max": "max",
        r"\left(": "(",
        r"\right)": ")",
        "$$": "",
        "$": "",
    }
    out = expr
    for k, v in replacements.items():
        out = out.replace(k, v)
    return out.strip()


def _add_formatted_runs(paragraph, text: str) -> None:
    """Parse **bold**, *italic*, `code`, and $math$ tokens into Word runs."""
    pos = 0
    for m in INLINE_TOKEN_RE.finditer(text):
        if m.start() > pos:
            paragraph.add_run(text[pos:m.start()])
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**"):
            run = paragraph.add_run(tok[2:-2])
            run.bold = True
        elif tok.startswith("*") and tok.endswith("*"):
            run = paragraph.add_run(tok[1:-1])
            run.italic = True
        elif tok.startswith("`") and tok.endswith("`"):
            run = paragraph.add_run(tok[1:-1])
            run.font.name = "Consolas"
            run.font.size = Pt(9.5)
            run.font.color.rgb = RGBColor(0x1F, 0x3A, 0x60)
        elif tok.startswith("$") and tok.endswith("$"):
            run = paragraph.add_run(_clean_math_text(tok[1:-1]))
            run.italic = True
        pos = m.end()
    if pos < len(text):
        paragraph.add_run(text[pos:])


def _set_cell_shading(cell, hex_color: str) -> None:
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def _set_table_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
        '<w:bottom w:val="single" w:sz="8" w:space="0" w:color="1B365D"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        '<w:left w:val="none"/><w:right w:val="none"/><w:insideV w:val="none"/>'
        "</w:tblBorders>"
    )
    tbl_pr.append(borders)


def _add_markdown_table(doc: Document, table_lines: List[str]) -> None:
    rows = []
    for idx, line in enumerate(table_lines):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if idx == 1 and all(set(c) <= set("-: ") for c in cells):
            continue
        rows.append(cells)

    if not rows:
        return

    n_cols = max(len(r) for r in rows)
    table = doc.add_table(rows=len(rows), cols=n_cols)
    table.autofit = True
    _set_table_borders(table)

    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx]
        for c_idx in range(n_cols):
            cell = row.cells[c_idx]
            val = row_data[c_idx] if c_idx < len(row_data) else ""
            val = val.replace("<br>", "\n")
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            if r_idx == 0:
                _set_cell_shading(cell, "1B365D")
                run = p.add_run(re.sub(r"\*\*|\*|`|(\$)", "", val))
                run.bold = True
                run.font.size = Pt(9.5)
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            else:
                if r_idx % 2 == 0:
                    _set_cell_shading(cell, "F7FAFC")
                _add_formatted_runs(p, val)
                for r in p.runs:
                    if not r.font.size:
                        r.font.size = Pt(9.5)

    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_after = Pt(4)


def _add_code_block(doc: Document, code_lines: List[str]) -> None:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.2)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(6)
    pPr = p._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F1F5F9"/>')
    pPr.append(shd)
    run = p.add_run("\n".join(code_lines))
    run.font.name = "Consolas"
    run.font.size = Pt(8.5)
    run.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)


def _add_page_number_footer(section) -> None:
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p.add_run("Sierra Leone Urban Heat Island Analysis (SDG 11 & SDG 13)   |   Page ")
    r1.font.size = Pt(8.5)
    r1.font.color.rgb = RGBColor(0x64, 0x74, 0x8B)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    p._p.append(fld)


def _embed_section_figures(doc: Document, section_heading: str) -> None:
    figs = SECTION_FIGURES.get(section_heading, [])
    for fname, caption in figs:
        img_path = OUTPUT_FIGURES_DIR / fname
        if not img_path.exists():
            continue
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(6)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.add_run().add_picture(str(img_path), width=Inches(6.2))

        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_after = Pt(8)
        r_cap = p_cap.add_run(caption)
        r_cap.italic = True
        r_cap.font.size = Pt(9)
        r_cap.font.color.rgb = RGBColor(0x47, 0x55, 0x69)


def convert_report_to_docx(
    md_path: Path = PROJECT_ROOT / "REPORT.md",
    docx_path: Path = PROJECT_ROOT / "REPORT.docx",
) -> Path:
    """Convert Markdown research report into a formatted Word (.docx) document."""
    lines = md_path.read_text(encoding="utf-8").splitlines()
    doc = Document()

    for section in doc.sections:
        section.top_margin = Inches(0.85)
        section.bottom_margin = Inches(0.85)
        section.left_margin = Inches(0.9)
        section.right_margin = Inches(0.9)
        _add_page_number_footer(section)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(0x1E, 0x29, 0x3B)

    current_h2 = ""
    i = 0
    while i < len(lines):
        raw_line = lines[i]
        stripped = raw_line.strip()

        # Fenced code block
        if stripped.startswith("```"):
            i += 1
            code_lines = []
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i])
                i += 1
            _add_code_block(doc, code_lines)
            i += 1
            continue

        # Markdown table
        if stripped.startswith("|") and "|" in stripped[1:]:
            tbl_lines = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            _add_markdown_table(doc, tbl_lines)
            continue

        # Display math block $$ ... $$
        if stripped.startswith("$$") and stripped.endswith("$$"):
            p_math = doc.add_paragraph()
            p_math.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p_math.add_run(_clean_math_text(stripped[2:-2]))
            r.italic = True
            r.bold = True
            r.font.size = Pt(10.5)
            i += 1
            continue

        # Horizontal rule -> subtle spacing
        if stripped == "---":
            i += 1
            continue

        # Empty line
        if not stripped:
            i += 1
            continue

        # Headings
        if stripped.startswith("# "):
            p = doc.add_heading(level=0)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(stripped[2:].strip())
            r.bold = True
            r.font.size = Pt(20)
            r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
            i += 1
            continue

        if stripped.startswith("## "):
            if current_h2:
                _embed_section_figures(doc, current_h2)
            current_h2 = stripped
            p = doc.add_heading(level=1)
            r = p.add_run(stripped[3:].strip())
            r.bold = True
            r.font.size = Pt(14)
            r.font.color.rgb = RGBColor(0x1B, 0x36, 0x5D)
            i += 1
            continue

        if stripped.startswith("### "):
            p = doc.add_heading(level=2)
            r = p.add_run(stripped[4:].strip())
            r.bold = True
            r.font.size = Pt(12)
            r.font.color.rgb = RGBColor(0x2C, 0x52, 0x82)
            i += 1
            continue

        # Bullet list
        if stripped.startswith("- ") or stripped.startswith("* "):
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.space_after = Pt(3)
            _add_formatted_runs(p, stripped[2:].strip())
            i += 1
            continue

        # Numbered list
        num_match = re.match(r"^\d+\.\s+(.*)$", stripped)
        if num_match:
            p = doc.add_paragraph(style="List Number")
            p.paragraph_format.space_after = Pt(3)
            _add_formatted_runs(p, num_match.group(1).strip())
            i += 1
            continue

        # Regular paragraph
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(5)
        p.paragraph_format.line_spacing = 1.15
        _add_formatted_runs(p, stripped)
        i += 1

    if current_h2:
        _embed_section_figures(doc, current_h2)

    doc.save(str(docx_path))
    return docx_path


if __name__ == "__main__":
    out_path = convert_report_to_docx()
    print(f"Exported Word document: {out_path}")
