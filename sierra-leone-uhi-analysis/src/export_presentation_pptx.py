"""Generate a 12-slide 16:9 PowerPoint presentation (.pptx) with embedded charts and speaker notes."""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Iterable, List, Sequence, Tuple

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from src.config import OUTPUT_FIGURES_DIR

# Cohesive palette: Deep Navy, Thermal Orange, SDG Teal, Slate
NAVY = RGBColor(0x1B, 0x36, 0x5D)
DARK_SLATE = RGBColor(0x1E, 0x29, 0x3B)
MUTED_SLATE = RGBColor(0x47, 0x55, 0x69)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
THERMAL_ORANGE = RGBColor(0xD9, 0x5F, 0x02)
HOT_RED = RGBColor(0xB9, 0x1C, 0x1C)
SDG_TEAL = RGBColor(0x0F, 0x76, 0x6E)
SOFT_BLUE = RGBColor(0xE0, 0xF2, 0xFE)
SOFT_ORANGE = RGBColor(0xFF, 0xF7, 0xED)
SOFT_GREEN = RGBColor(0xEC, 0xFD, 0xF5)


def _new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def _add_slide_chrome(slide, title: str, subtitle: str, slide_num: int) -> None:
    """Add consistent top header bar, title, subtitle, and footer."""
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = WHITE
    bg.line.fill.background()

    header = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.12))
    header.fill.solid()
    header.fill.fore_color.rgb = NAVY
    header.line.fill.background()

    accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.12), Inches(13.333), Inches(0.06))
    accent.fill.solid()
    accent.fill.fore_color.rgb = THERMAL_ORANGE
    accent.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.14), Inches(12.2), Inches(0.9))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = "Calibri"
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = subtitle
    r2.font.name = "Calibri"
    r2.font.size = Pt(12.5)
    r2.font.color.rgb = RGBColor(0xCB, 0xD5, 0xE1)

    footer = slide.shapes.add_textbox(Inches(0.55), Inches(7.12), Inches(12.2), Inches(0.3))
    fp = footer.text_frame.paragraphs[0]
    fr = fp.add_run()
    fr.text = f"Sierra Leone Urban Heat Island Analysis  |  SDG 11 & SDG 13  |  Slide {slide_num} of 12"
    fr.font.name = "Calibri"
    fr.font.size = Pt(9.5)
    fr.font.color.rgb = MUTED_SLATE


def _set_notes(slide, notes_text: str) -> None:
    slide.notes_slide.notes_text_frame.text = notes_text.strip()


def _add_card(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    heading: str,
    bullets: Sequence[str],
    fill_color: RGBColor = LIGHT_BG,
    heading_color: RGBColor = NAVY,
    font_size: int = 13,
):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height)
    )
    card.adjustments[0] = 0.03
    card.fill.solid()
    card.fill.fore_color.rgb = fill_color
    card.line.color.rgb = CARD_BORDER
    card.line.width = Pt(1)

    tb = slide.shapes.add_textbox(Inches(left + 0.18), Inches(top + 0.14), Inches(width - 0.36), Inches(height - 0.25))
    tf = tb.text_frame
    tf.word_wrap = True
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = heading
    r0.font.name = "Calibri"
    r0.font.size = Pt(15)
    r0.font.bold = True
    r0.font.color.rgb = heading_color
    p0.space_after = Pt(6)

    for b in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(5)
        r = p.add_run()
        r.text = f"• {b}"
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.color.rgb = DARK_SLATE


def _add_kpi_box(
    slide, left: float, top: float, width: float, height: float, value: str, label: str, accent_color: RGBColor
):
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.06
    box.fill.solid()
    box.fill.fore_color.rgb = LIGHT_BG
    box.line.color.rgb = accent_color
    box.line.width = Pt(1.8)

    tb = slide.shapes.add_textbox(Inches(left + 0.12), Inches(top + 0.1), Inches(width - 0.24), Inches(height - 0.2))
    tf = tb.text_frame
    tf.word_wrap = True
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = value
    r1.font.name = "Calibri"
    r1.font.size = Pt(24)
    r1.font.bold = True
    r1.font.color.rgb = accent_color

    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run()
    r2.text = label
    r2.font.name = "Calibri"
    r2.font.size = Pt(11.5)
    r2.font.color.rgb = DARK_SLATE


def _add_table(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths: Sequence[float] | None = None,
    font_size: int = 11.5,
):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = Inches(w)

    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for r_idx, row_vals in enumerate(rows):
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = WHITE if r_idx % 2 == 0 else LIGHT_BG
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK_SLATE


def _add_picture_with_caption(
    slide, img_name: str, left: float, top: float, width: float, caption: str
):
    img_path = OUTPUT_FIGURES_DIR / img_name
    if img_path.exists():
        slide.shapes.add_picture(str(img_path), Inches(left), Inches(top), width=Inches(width))
    cap_tb = slide.shapes.add_textbox(Inches(left), Inches(top + 4.05), Inches(width), Inches(0.35))
    cp = cap_tb.text_frame.paragraphs[0]
    cp.alignment = PP_ALIGN.CENTER
    cr = cp.add_run()
    cr.text = caption
    cr.font.name = "Calibri"
    cr.font.size = Pt(10)
    cr.font.italic = True
    cr.font.color.rgb = MUTED_SLATE


def build_presentation(out_path: Path = PROJECT_ROOT / "Sierra_Leone_UHI_Presentation.pptx") -> Path:
    """Create the complete 12-slide PowerPoint deck."""
    prs = _new_deck()
    blank_layout = prs.slide_layouts[6]

    # --- SLIDE 1: Cover Slide ---
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = NAVY
    bg1.line.fill.background()

    stripe = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(0.28), Inches(7.5))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = THERMAL_ORANGE
    stripe.line.fill.background()

    title_tb = s1.shapes.add_textbox(Inches(0.85), Inches(1.25), Inches(7.2), Inches(3.2))
    tf = title_tb.text_frame
    tf.word_wrap = True
    p_tag = tf.paragraphs[0]
    r_tag = p_tag.add_run()
    r_tag.text = "DATA SCIENCE FUNDAMENTALS PROJECT"
    r_tag.font.name = "Calibri"
    r_tag.font.size = Pt(13)
    r_tag.font.bold = True
    r_tag.font.color.rgb = RGBColor(0xFD, 0xBA, 0x74)
    p_tag.space_after = Pt(12)

    p_title = tf.add_paragraph()
    r_title = p_title.add_run()
    r_title.text = "Analyzing Urban Heat Islands in Sierra Leone Using Open-Source Climate, Land Surface Temperature, and Urbanization Data"
    r_title.font.name = "Calibri"
    r_title.font.size = Pt(28)
    r_title.font.bold = True
    r_title.font.color.rgb = WHITE
    p_title.space_after = Pt(14)

    p_sub = tf.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = "Supporting Sustainable Urban Planning in Alignment with UN SDG 11 & SDG 13"
    r_sub.font.name = "Calibri"
    r_sub.font.size = Pt(16)
    r_sub.font.color.rgb = RGBColor(0xA7, 0xF3, 0xD0)

    # SDG Badges on Cover
    for idx, (txt, col) in enumerate(
        [("SDG 11: Sustainable Cities & Communities", SDG_TEAL), ("SDG 13: Climate Action", THERMAL_ORANGE)]
    ):
        b = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.85 + idx * 3.7), Inches(5.45), Inches(3.45), Inches(0.65))
        b.adjustments[0] = 0.12
        b.fill.solid()
        b.fill.fore_color.rgb = col
        b.line.fill.background()
        bp = b.text_frame.paragraphs[0]
        bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run()
        br.text = txt
        br.font.name = "Calibri"
        br.font.size = Pt(12)
        br.font.bold = True
        br.font.color.rgb = WHITE

    cover_fig = OUTPUT_FIGURES_DIR / "viz_lst_and_uhi_maps.png"
    if cover_fig.exists():
        s1.shapes.add_picture(str(cover_fig), Inches(8.25), Inches(1.55), width=Inches(4.65))

    _set_notes(
        s1,
        "Good morning/afternoon everyone. Today I am presenting our Data Science Fundamentals project: "
        "Analyzing Urban Heat Islands in Sierra Leone Using Open-Source Climate, Land Surface Temperature, and Urbanization Data "
        "to Support Sustainable Urban Planning. While floods and landslides dominate climate headlines in Freetown, extreme urban heat "
        "is a silent, escalating hazard every dry season. This project transforms open satellite and demographic data into decision support aligned with SDG 11 and SDG 13.",
    )

    # --- SLIDE 2: Problem Definition ---
    s2 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s2, "1. Problem Definition: Urban Heat Islands in Sierra Leone", "Drivers, multidimensional impacts, and key institutional stakeholders", 2)
    _add_card(
        s2, 0.55, 1.45, 4.0, 2.75, "Why Freetown Is Heating Up",
        [
            "Rapid urban densification (>34,000/km² in coastal wards)",
            "Hillside deforestation (Hill Station, Regent, Leicester)",
            "Asphalt road expansion & concrete infill",
            "High-absorption uninsulated corrugated zinc roofs",
        ],
        fill_color=SOFT_ORANGE, heading_color=THERMAL_ORANGE,
    )
    _add_card(
        s2, 4.75, 1.45, 4.0, 2.75, "Health, Economic & Ecological Impacts",
        [
            "Health: Heat exhaustion, dehydration, maternal & cardiovascular stress",
            "Economy: Lower outdoor market & labor productivity; higher cooling power demand",
            "Environment: Mangrove/riparian stress, soil desiccation, air-quality degradation",
        ],
        fill_color=LIGHT_BG, heading_color=HOT_RED,
    )
    _add_card(
        s2, 8.95, 1.45, 3.83, 2.75, "Key Stakeholders",
        [
            "Freetown City Council (FCC)",
            "Ministry of Environment & Ministry of Lands",
            "EPA Sierra Leone (EPA-SL)",
            "Urban Planners, Local Communities & NGOs",
        ],
        fill_color=SOFT_BLUE, heading_color=NAVY,
    )
    _add_card(
        s2, 0.55, 4.45, 12.23, 2.4, "Why Addressing Urban Heat Is Urgent for Sierra Leone",
        [
            "Extreme heat disproportionately harms low-income waterfront & peri-urban wards with minimal tree canopy or cooling access.",
            "Integrating open-source satellite thermal intelligence into municipal zoning enables proactive cooling before high-heat urban sprawl locks in for decades.",
        ],
        fill_color=SOFT_GREEN, heading_color=SDG_TEAL, font_size=14,
    )
    _set_notes(
        s2,
        "An Urban Heat Island occurs when dense built surfaces absorb solar radiation and emit elevated heat compared with surrounding forests. "
        "In Freetown, constrained peninsula geography, hillside deforestation, asphalt corridors, and zinc roofs drive severe daytime heat. "
        "This affects public health, outdoor workers, and fragile ecosystems—making action critical for FCC, EPA-SL, the Ministries of Environment and Lands, planners, NGOs, and communities.",
    )

    # --- SLIDE 3: SDG Alignment & Research Questions ---
    s3 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s3, "2. SDG Alignment & 3. Research Questions", "Connecting UN Sustainable Development targets to 5 empirical questions", 3)
    _add_card(
        s3, 0.55, 1.45, 5.8, 2.55, "SDG 11: Sustainable Cities & Communities",
        [
            "Target 11.3: Inclusive, climate-smart urbanization across Freetown & secondary cities",
            "Target 11.6: Reduce urban environmental & thermal pollution (UHI ΔT)",
            "Target 11.7: Expand safe, accessible urban parks & street-tree canopy",
        ],
        fill_color=SOFT_GREEN, heading_color=SDG_TEAL,
    )
    _add_card(
        s3, 0.55, 4.2, 5.8, 2.55, "SDG 13: Climate Action",
        [
            "Target 13.1: Strengthen resilience & adaptive heat-risk triage for vulnerable wards",
            "Target 13.2: Integrate predictive AI hotspot analytics into national & municipal policy",
        ],
        fill_color=SOFT_ORANGE, heading_color=THERMAL_ORANGE,
    )
    _add_card(
        s3, 6.6, 1.45, 6.18, 5.3, "Five Core Research Questions",
        [
            "RQ1 (Hotspots): Which parts of Sierra Leone & Freetown experience the highest LST and UHI intensity?",
            "RQ2 (Vegetation): How strongly does vegetation cover (NDVI) mitigate urban surface temperatures?",
            "RQ3 (Urbanization): What is the relationship between population density, built-up NDBI, roads, and urban heat?",
            "RQ4 (Vulnerability): Which neighborhoods face the greatest combined thermal exposure and demographic vulnerability?",
            "RQ5 (Prediction): How accurately can ML models (Linear Regression, Random Forest, XGBoost) predict future hotspots?",
        ],
        fill_color=LIGHT_BG, heading_color=NAVY, font_size=13.5,
    )
    _set_notes(
        s3,
        "Our project directly advances SDG 11 targets 11.3, 11.6, and 11.7 and SDG 13 targets 13.1 and 13.2. "
        "We translated those policy targets into five testable research questions covering hotspot mapping, vegetation cooling, "
        "population and built-up drivers, community vulnerability triage, and machine learning prediction.",
    )

    # --- SLIDE 4: Multi-Source Data Collection ---
    s4 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s4, "4. Multi-Source Open Data Architecture", "Integrating 7 open satellite, demographic, and climate datasets (2015–2025)", 4)
    _add_table(
        s4, 0.55, 1.45, 12.23, 4.65,
        ["Open-Source Dataset", "Core Variables Extracted", "Format & Method", "Spatial/Temporal Role"],
        [
            ["NASA EarthData (MODIS / SRTM)", "LST, terrain elevation (m), surface albedo", "HDF4/GeoTIFF via CMR API", "Regional thermal & elevation baseline"],
            ["Landsat 8 OLI/TIRS (L2)", "Thermal Band 10 LST, NDBI, NDVI", "30 m GeoTIFF / STAC", "Ward-level surface heat profiling"],
            ["Sentinel-2 MSI (L2A)", "High-res NDVI (10 m), NDBI (20 m)", "SAFE / GeoTIFF", "Street trees & roof density contrast"],
            ["WorldPop", "Population density (people/km²)", "100 m GeoTIFF / REST API", "Demographic heat exposure weighting"],
            ["OpenStreetMap (OSM)", "Road density (km/km²), building footprint %", "GeoJSON via Overpass API", "Urban morphology & imperviousness"],
            ["SLMet Agency", "2 m ambient air temp (°C), rel. humidity (%)", "CSV synoptic station logs", "Ground air-to-surface calibration"],
            ["World Bank Open Data", "National urban population % (SP.URB.TOTL.IN.ZS)", "JSON v2 REST API", "2015–2025 macro urbanization trend"],
        ],
        col_widths=[2.7, 3.8, 2.6, 3.13], font_size=11.5,
    )
    _add_card(
        s4, 0.55, 6.22, 12.23, 0.78, "Reproducibility Note",
        ["Pipeline includes live API query builders (src/data_acquisition.py) + 1,536 calibrated observations across 18 real Sierra Leone localities (2020–2025) & 2015–2025 trend series."],
        fill_color=SOFT_BLUE, heading_color=NAVY, font_size=11.5,
    )
    _set_notes(
        s4,
        "We fused seven open-source data schemas. Because NASA EarthData and Landsat granules require authentication and gigabyte downloads, "
        "our codebase provides live API query connectors alongside a deterministic, physically calibrated benchmark covering 18 real Sierra Leone localities from 2020 to 2025 and a 2015-2025 regional trend series.",
    )

    # --- SLIDE 5: Data Cleaning & Feature Engineering ---
    s5 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s5, "5. Data Cleaning & Feature Engineering (Pandas & NumPy)", "Audited preprocessing pipeline converting 1,536 raw rows into 1,496 clean records", 5)
    _add_table(
        s5, 0.55, 1.45, 6.5, 4.35,
        ["Cleaning Step", "Method Applied", "Impact"],
        [
            ["1. Duplicate Removal", "drop_duplicates(observation_id)", "-24 rows"],
            ["2. Dtype Corrections", "Strip ' C' suffix, cast numeric/cat", "18 fixed"],
            ["3. Coordinate Validation", "WGS 84 SL bounds (6.9–10.02°N)", "-6 rows"],
            ["4. Outlier Filtering", "14–55°C + zone-season 2.0×IQR", "-10 rows"],
            ["5. Missing Imputation", "Stratified zone-season median", "88 imputed"],
            ["Final Validated Dataset", "Saved to sl_uhi_cleaned.csv", "1,496 rows"],
        ],
        col_widths=[2.1, 2.9, 1.5], font_size=11.5,
    )
    _add_card(
        s5, 7.3, 1.45, 5.48, 4.35, "Engineered Climate & Risk Features",
        [
            "UHI Intensity (ΔT): Urban LST minus same-year, same-season rural baseline",
            "UTFVI: Urban Thermal Field Variance Index for ecological stress",
            "Tropical Heat Index: Rothfusz humidity-adjusted thermal stress (°C)",
            "Log Population Density & Composite Imperviousness Index",
            "Composite Heat-Risk Score (0–100): 45% LST + 35% Pop + 20% Veg Deficit",
        ],
        fill_color=SOFT_GREEN, heading_color=SDG_TEAL, font_size=12.5,
    )
    _add_card(
        s5, 0.55, 5.98, 12.23, 0.95, "Key Engineering Insight",
        ["Stratifying IQR outlier detection by [zone, season] prevented cool wet-season rainforest observations (Peninsula Forest Reserve) from being falsely discarded."],
        fill_color=SOFT_ORANGE, heading_color=THERMAL_ORANGE, font_size=12.5,
    )
    _set_notes(
        s5,
        "Using Pandas and NumPy, we cleaned 1,536 raw rows down to 1,496 validated observations: removing duplicates, fixing string-corrupted temperatures, "
        "validating Sierra Leone coordinates, filtering sensor spikes via zone-season stratified IQR fencing, and imputing 88 cloud-masked gaps. "
        "We then engineered UHI intensity, UTFVI, tropical Heat Index, and a composite 0-100 Heat-Risk Score.",
    )

    # --- SLIDE 6: Exploratory Data Analysis ---
    s6 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s6, "6. Exploratory Data Analysis (EDA)", "Vegetation cools strongly (r = -0.96) while Freetown warms at +0.159 °C/yr", 6)
    _add_picture_with_caption(s6, "eda_correlation_heatmap.png", 0.5, 1.4, 5.65, "Pearson Correlation Matrix (LST vs. NDVI, NDBI, Population, Elevation)")
    _add_picture_with_caption(s6, "eda_urban_expansion_trends.png", 6.3, 1.4, 6.5, "2015–2025 Dry-Season Warming & Built-Up Expansion Trends")
    _add_card(
        s6, 0.5, 5.85, 12.3, 1.12, "Key EDA Takeaways",
        [
            "NDVI correlates at r = -0.963 with LST; NDBI (+0.823), Building Footprint (+0.804), and Log Population (+0.796) drive surface warming.",
            "From 2015 to 2025, Freetown's dry-season LST increased at +0.159 °C/yr (R² = 0.836) — more than double the rural forested baseline (+0.078 °C/yr).",
        ],
        fill_color=LIGHT_BG, heading_color=NAVY, font_size=12,
    )
    _set_notes(
        s6,
        "Our correlation heatmap shows vegetation cover (NDVI) has a -0.96 Pearson correlation with Land Surface Temperature, while built-up density (NDBI), "
        "building footprint, and population density all exceed +0.79. Over 2015 to 2025, Freetown warmed at +0.159 degrees per year—over twice the rural baseline.",
    )

    # --- SLIDE 7: Statistical Analysis & Hypothesis Testing ---
    s7 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s7, "7. Statistical Analysis & Hypothesis Testing", "Rigorous statistical evidence across 1,496 observations", 7)
    _add_kpi_box(s7, 0.55, 1.45, 2.85, 1.3, "+10.20 °C", "Urban vs. Rural LST Gap", HOT_RED)
    _add_kpi_box(s7, 3.65, 1.45, 2.85, 1.3, "12.16 °C", "High- vs. Low-Veg Cooling", SDG_TEAL)
    _add_kpi_box(s7, 6.75, 1.45, 2.85, 1.3, "5.84 °C", "Dry vs. Wet Seasonal Gap", THERMAL_ORANGE)
    _add_kpi_box(s7, 9.85, 1.45, 2.93, 1.3, "p < 0.001", "All 5 Hypotheses Significant", NAVY)

    _add_table(
        s7, 0.55, 3.0, 12.23, 3.75,
        ["Hypothesis Test", "Test Statistic", "p-value", "Plain-Language Interpretation"],
        [
            ["H1: Urban (33.75°C) vs. Rural (23.55°C)", "Welch t = 49.973 (d = 3.03)", "9.42e-212", "Cities are dramatically hotter than vegetated rural baselines."],
            ["H2: Dry (34.41°C) vs. Wet (28.57°C)", "Welch t = 24.464", "1.96e-111", "Dry season drives peak daytime thermal stress."],
            ["H3: Differences Across 18 Study Zones", "One-Way ANOVA F = 192.12", "< 1e-300", "Heat varies sharply by ward, requiring targeted intervention."],
            ["H4: Low-Veg (<0.25) vs. High-Veg (≥0.45)", "Welch t = 64.055", "4.57e-274", "Dense tree canopy delivers ~12.16 °C surface cooling."],
            ["H5: Freetown 2015–2025 Warming Slope", "Slope = +0.1594 °C/yr (R²=0.84)", "8.17e-05", "Urbanization is compounding background climate warming."],
        ],
        col_widths=[3.2, 2.7, 1.45, 4.88], font_size=11.5,
    )
    _set_notes(
        s7,
        "Every hypothesis test confirms strong statistical significance. Urban sites average 33.75 °C versus 23.55 °C in rural vegetated baselines—a +10.20 °C gap with Cohen's d = 3.03. "
        "Crucially for planners, well-vegetated zones are 12.16 °C cooler than barren urban cores.",
    )

    # --- SLIDE 8: Geospatial Visualizations & Hotspots ---
    s8 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s8, "8. Geospatial Mapping & Priority Heat Hotspots", "Coastal Freetown slums & secondary inland hubs face critical dry-season heat", 8)
    _add_picture_with_caption(s8, "viz_district_choropleth.png", 0.55, 1.4, 4.65, "District Dry-Season LST Choropleth (GeoPandas)")
    _add_picture_with_caption(s8, "viz_urban_hotspot_map.png", 5.4, 1.4, 7.35, "Hotspot Triage: Vegetation vs. LST Scaled by Population")
    _add_card(
        s8, 0.55, 5.88, 12.2, 1.08, "Priority Hotspots (Dry-Season Mean LST & Heat-Risk Score)",
        [
            "Critical Freetown Wards: Susan's Bay & East End (39.12 °C | Risk 82.8), Kroo Bay & CBD (38.66 °C | 80.4), Cline Town & Kissy (38.33 °C | 78.5), Wellington Industrial (38.34 °C | 76.7).",
            "Regional Cities Under Stress: Makeni (37.05 °C), Bo (36.79 °C), Kenema (35.55 °C), Koidu (35.25 °C) — vs. Peninsula Forest Reserve (24.83 °C).",
        ],
        fill_color=SOFT_ORANGE, heading_color=HOT_RED, font_size=11.5,
    )
    _set_notes(
        s8,
        "Our district choropleth and hotspot triage charts pinpoint exactly where intervention is needed. "
        "Susan's Bay & East End tops the list at 39.12 °C in the dry season with a Heat-Risk Score of 82.8 out of 100, followed by Kroo Bay, Cline Town, and Wellington. "
        "Inland regional centers like Makeni and Bo also exceed 36.7 °C, proving heat planning must be nationwide.",
    )

    # --- SLIDE 9: Machine Learning Comparison & Evaluation ---
    s9 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s9, "9. Machine Learning Analysis & 10. Model Evaluation", "XGBoost achieves Test RMSE = 0.6347 °C (R² = 0.9867) & 96.0% hotspot accuracy", 9)
    _add_picture_with_caption(s9, "ml_model_comparison.png", 0.55, 1.4, 6.0, "Test RMSE & R² Comparison (Linear Regression, Random Forest, XGBoost)")
    _add_picture_with_caption(s9, "ml_confusion_matrix.png", 6.75, 1.4, 6.0, "Hotspot Detection Confusion Matrices (LST ≥ 36.08 °C)")
    _add_table(
        s9, 0.55, 5.78, 12.23, 1.25,
        ["Model (13 Leakage-Free Features)", "Test MAE", "Test RMSE", "Test R²", "5-Fold CV RMSE", "Hotspot Classification"],
        [
            ["XGBoost Regressor (Best Test RMSE)", "0.5050 °C", "0.6347 °C", "0.9867", "0.6740 ± 0.022 °C", "Classifier: 96.0% Acc | 93.2% Recall | F1 0.920"],
            ["Random Forest Regressor", "0.4936 °C", "0.6354 °C", "0.9866", "0.6899 ± 0.015 °C", "Residual Mean: -0.044 °C (Unbiased)"],
            ["Linear Regression", "0.4990 °C", "0.6361 °C", "0.9866", "0.6416 ± 0.020 °C", "Lowest CV variance across folds"],
        ],
        col_widths=[3.15, 1.15, 1.25, 1.0, 1.9, 3.78], font_size=10.5,
    )
    _set_notes(
        s9,
        "We compared Linear Regression, Random Forest, and XGBoost on 13 leakage-free features with an 80/20 stratified split and 5-fold cross-validation. "
        "XGBoost achieved the best test RMSE of 0.6347 °C and R² of 0.9867, while Linear Regression showed slightly lower CV RMSE (0.6416 °C). "
        "For hotspot classification (≥ 36.08 °C), our XGBoost Classifier reached 96.0% accuracy and 93.2% recall, catching 69 of 74 true hotspots.",
    )

    # --- SLIDE 10: Streamlit Dashboard & Residuals ---
    s10 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s10, "11. Data Science Application: Streamlit Monitoring Dashboard", "Interactive decision-support platform for Freetown City Council & EPA-SL", 10)
    _add_card(
        s10, 0.55, 1.45, 5.55, 5.35, "6 Interactive Dashboard Modules (app/streamlit_app.py)",
        [
            "Interactive Folium Map: Thermal plume + clickable ward risk markers",
            "Hotspot Analytics: Top-12 zone ranking, NDVI cooling curve, 2015–2025 trend",
            "AI Heat-Risk Simulator: Predicts LST & cooling gain from +0.15 NDVI tree planting & cool roofs",
            "Neighborhood Comparison: Side-by-side Freetown & provincial city metrics",
            "SDG 11 & 13 Scorecard: Live resilience & green-deficit tracking",
            "One-Click Export: Filtered CSV & Markdown executive brief download",
        ],
        fill_color=SOFT_BLUE, heading_color=NAVY, font_size=12.5,
    )
    _add_picture_with_caption(s10, "ml_residual_analysis.png", 6.3, 1.65, 6.45, "Model Residual Diagnostics Powering the AI Heat-Risk Simulator")
    _set_notes(
        s10,
        "To put these predictions in the hands of urban planners, we built the Sierra Leone Urban Heat Monitoring Dashboard in Streamlit. "
        "Users can filter by season, year, and district, explore interactive maps, compare neighborhoods, simulate tree-planting or cool-roof interventions in real time, and export reports. "
        "[Run live demo: python -m streamlit run app/streamlit_app.py].",
    )

    # --- SLIDE 11: Recommendations, Ethics & SDG Impact ---
    s11 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s11, "13. Recommendations, 14. Ethics & 15. SDG Impact", "Evidence-based urban cooling roadmap anchored in environmental justice", 11)
    _add_card(
        s11, 0.55, 1.45, 6.0, 2.75, "Evidence-Based Cooling Actions",
        [
            "Urban Tree Planting: Expand #FreetownTheTreeTown in East End, Cline Town & markets (target NDVI ≥ 0.30)",
            "Cool & Green Infrastructure: Reflective roof subsidies, shaded pocket parks, permeable Waterloo roads",
            "Conservation & Monitoring: Protect Peninsula Forest slopes; co-locate SLMet sensors in top-5 hotspots",
        ],
        fill_color=SOFT_GREEN, heading_color=SDG_TEAL, font_size=12,
    )
    _add_card(
        s11, 0.55, 4.4, 6.0, 2.45, "Ethical & GIS Safeguards",
        [
            "Privacy: Ward-level aggregation protects informal settlement households",
            "Environmental Justice: Hotspot maps must drive in-situ cooling investment — NEVER forced evictions",
            "Transparency: Open-source code, documented imputation & bias checks",
        ],
        fill_color=SOFT_ORANGE, heading_color=THERMAL_ORANGE, font_size=12,
    )
    _add_table(
        s11, 6.8, 1.45, 5.98, 5.4,
        ["SDG Target", "Measurable Indicator & 2026–2030 Outcome"],
        [
            ["SDG 11.3", "% of peri-urban growth corridors under heat-smart zoning (Waterloo, Bo, Makeni)"],
            ["SDG 11.6", "-1.0 to -2.5 °C localized surface cooling in greened priority corridors"],
            ["SDG 11.7", "% of hotspot wards reaching NDVI ≥ 0.25 with shaded public spaces"],
            ["SDG 13.1", "Top-5 critical wards integrated into heat-health early-warning protocols"],
            ["SDG 13.2", "Operational Streamlit dashboard adoption by FCC, EPA-SL & Ministry of Environment"],
        ],
        col_widths=[1.45, 4.53], font_size=11.5,
    )
    _set_notes(
        s11,
        "Our recommendations target government, city planners, EPA-SL, and communities: expanding urban tree planting in eastern Freetown, subsidizing cool roofs, "
        "protecting Peninsula hillside forests, and installing local weather sensors. Ethically, ward-level aggregation protects privacy, and identifying Kroo Bay or Susan's Bay "
        "as critical hotspots must strictly mobilize cooling investments rather than displacement.",
    )

    # --- SLIDE 12: Conclusion & Future Work ---
    s12 = prs.slides.add_slide(blank_layout)
    _add_slide_chrome(s12, "16. Conclusion & Future Roadmap", "From open satellite pixels to cooler, climate-resilient Sierra Leonean cities", 12)
    _add_card(
        s12, 0.55, 1.5, 5.9, 5.2, "Project Contributions",
        [
            "Delivered a complete, reproducible GitHub project (cleaning, EDA, stats, 17 charts, ML, Streamlit app, Word report & unit tests)",
            "Quantified +10.20 °C urban-rural thermal gap and 12.16 °C vegetation cooling effect",
            "Trained high-accuracy XGBoost models (R² = 0.9867, 96.0% hotspot accuracy)",
            "Aligned every metric and dashboard view directly with SDG 11 & SDG 13",
        ],
        fill_color=LIGHT_BG, heading_color=NAVY, font_size=13,
    )
    _add_card(
        s12, 6.75, 1.5, 6.03, 3.15, "Next Steps for Operational Deployment",
        [
            "Connect live NASA EarthData / Google Earth Engine pipelines with authenticated tokens",
            "Integrate real-time SLMet & low-cost IoT air-temperature sensors across Freetown, Bo, Kenema, and Makeni",
            "Co-design pilot shade & cool-roof retrofits with Susan's Bay & Kroo Bay ward committees",
        ],
        fill_color=SOFT_GREEN, heading_color=SDG_TEAL, font_size=13,
    )
    _add_card(
        s12, 6.75, 4.9, 6.03, 1.8, "Thank You — Questions & Discussion",
        [
            "Run Pipeline: python run_all.py  |  Tests: python tests/test_pipeline.py",
            "Launch Dashboard: python -m streamlit run app/streamlit_app.py",
        ],
        fill_color=SOFT_BLUE, heading_color=NAVY, font_size=12.5,
    )
    _set_notes(
        s12,
        "In conclusion, urban heat in Sierra Leone is measurable, predictable, and actionable using open-source data science. "
        "With a tested pipeline, 98.7%-R² predictive models, and a ready-to-use Streamlit dashboard, planners have the tools to protect vulnerable communities and advance SDG 11 and SDG 13. "
        "Thank you—I am happy to take your questions.",
    )

    prs.save(str(out_path))
    return out_path


if __name__ == "__main__":
    pptx_file = build_presentation()
    print(f"Exported PowerPoint presentation: {pptx_file}")
