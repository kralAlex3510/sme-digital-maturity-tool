"""
PDF report generation using ReportLab.
Produces a multi-page, branded summary of the maturity assessment.
"""

import io
import math
import datetime
from typing import List

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, Image as RLImage, PageBreak,
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

from fuzzy_logic import DomainResult, THRESHOLDS

# ---------------------------------------------------------------------------
# Colour palette (R, G, B) in 0–1 floats for ReportLab
# ---------------------------------------------------------------------------
C_BG        = colors.HexColor("#0F1117")
C_DARK      = colors.HexColor("#1A1D27")
C_ACCENT    = colors.HexColor("#3498DB")
C_TEXT      = colors.HexColor("#ECF0F1")
C_MUTED     = colors.HexColor("#8899AA")
C_RED       = colors.HexColor("#E74C3C")
C_ORANGE    = colors.HexColor("#F39C12")
C_GREEN     = colors.HexColor("#27AE60")

TIER_COLORS = {
    "Digital Beginner":    C_RED,
    "Digital Transformer": C_ORANGE,
    "Digital Leader":      C_GREEN,
}

RECOMMENDATIONS = {
    "Digital Beginner": [
        "Appoint a digital transformation owner or steering committee immediately.",
        "Conduct a full digital audit to identify the biggest process inefficiencies.",
        "Prioritise customer-facing quick wins: a modern website, online ordering, or digital support.",
        "Invest in foundational IT hygiene: cloud backup, endpoint security, and a basic CRM.",
        "Train all staff on core digital tools before attempting advanced automation.",
    ],
    "Digital Transformer": [
        "Formalise your digital roadmap with measurable quarterly milestones.",
        "Eliminate remaining data silos by integrating your ERP, CRM, and collaboration tools.",
        "Pilot AI/ML use cases in at least one high-value process (e.g. demand forecasting).",
        "Expand self-service analytics so every department can access real-time KPIs.",
        "Build a digital talent pipeline through upskilling programmes and targeted hiring.",
    ],
    "Digital Leader": [
        "Leverage your digital maturity to launch new data-driven revenue streams.",
        "Invest in AI ethics and responsible data governance frameworks.",
        "Mentor peers in your ecosystem; consider platform or marketplace strategies.",
        "Continuously benchmark against industry leaders and global best practices.",
        "Embed continuous improvement rituals (OKRs, hackathons) to sustain leadership.",
    ],
}


# ---------------------------------------------------------------------------
# Matplotlib figure → ReportLab Image
# ---------------------------------------------------------------------------

def _fig_to_rl_image(fig: plt.Figure, width_cm: float, height_cm: float) -> RLImage:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight",
                facecolor=fig.get_facecolor())
    buf.seek(0)
    plt.close(fig)
    return RLImage(buf, width=width_cm * cm, height=height_cm * cm)


# ---------------------------------------------------------------------------
# Main export function
# ---------------------------------------------------------------------------

def generate_pdf(
    company_name: str,
    sector: str,
    employee_band: str,
    overall_score: float,
    classification: str,
    domain_results: List[DomainResult],
    tc: dict,
    radar_fig: plt.Figure,
    bar_fig: plt.Figure,
) -> bytes:
    """
    Build and return the PDF report as raw bytes.
    """
    buf = io.BytesIO()

    doc = SimpleDocTemplate(
        buf,
        pagesize=A4,
        rightMargin=1.8 * cm,
        leftMargin=1.8 * cm,
        topMargin=1.8 * cm,
        bottomMargin=1.8 * cm,
        title=f"Digital Maturity Report – {company_name}",
    )

    styles = getSampleStyleSheet()
    story  = []

    # ---- Helper styles ----
    def _style(name, **kwargs):
        base = styles["Normal"]
        return ParagraphStyle(name, parent=base, **kwargs)

    S_TITLE     = _style("title",    fontSize=24, textColor=C_ACCENT,   spaceAfter=4,  fontName="Helvetica-Bold", alignment=TA_LEFT)
    S_SUBTITLE  = _style("subtitle", fontSize=11, textColor=C_MUTED,    spaceAfter=2,  fontName="Helvetica")
    S_H2        = _style("h2",       fontSize=13, textColor=C_TEXT,     spaceBefore=10, spaceAfter=4, fontName="Helvetica-Bold")
    S_H3        = _style("h3",       fontSize=10, textColor=C_ACCENT,   spaceBefore=6,  spaceAfter=2, fontName="Helvetica-Bold")
    S_BODY      = _style("body",     fontSize=9,  textColor=C_TEXT,     spaceAfter=3,  fontName="Helvetica", leading=14)
    S_BULLET    = _style("bullet",   fontSize=9,  textColor=C_TEXT,     spaceAfter=3,  fontName="Helvetica",
                         leftIndent=14, bulletIndent=4, leading=13)
    S_SMALL     = _style("small",    fontSize=7,  textColor=C_MUTED,    fontName="Helvetica")
    S_CENTER    = _style("center",   fontSize=9,  textColor=C_MUTED,    alignment=TA_CENTER, fontName="Helvetica")

    today = datetime.date.today().strftime("%d %B %Y")

    # ==================================================================
    # PAGE 1 – Cover / Summary
    # ==================================================================

    story.append(Spacer(1, 0.4 * cm))
    story.append(Paragraph("SME Digital Transformation", S_TITLE))
    story.append(Paragraph("Maturity Assessment Report", S_TITLE))
    story.append(HRFlowable(width="100%", thickness=1, color=C_ACCENT, spaceAfter=6))
    story.append(Spacer(1, 0.2 * cm))

    # Company meta table
    meta = [
        ["Company",   company_name],
        ["Sector",    sector],
        ["Employees", employee_band],
        ["Date",      today],
    ]
    meta_tbl = Table(meta, colWidths=[3.5 * cm, 12 * cm])
    meta_tbl.setStyle(TableStyle([
        ("FONTNAME",  (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",  (0, 0), (-1, -1), 9),
        ("TEXTCOLOR", (0, 0), (0, -1),  C_MUTED),
        ("TEXTCOLOR", (1, 0), (1, -1),  C_TEXT),
        ("TOPPADDING",    (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
    ]))
    story.append(meta_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # Score banner
    tier_color = TIER_COLORS.get(classification, C_ACCENT)
    score_data = [
        [Paragraph(f"<b>{overall_score:.2f}</b> / 5.0", _style("sc", fontSize=28, textColor=tier_color, fontName="Helvetica-Bold")),
         Paragraph(f"<b>{classification}</b>", _style("cl", fontSize=16, textColor=tier_color, fontName="Helvetica-Bold"))],
        [Paragraph("Overall Maturity Score", S_SMALL),
         Paragraph("Classification", S_SMALL)],
    ]
    score_tbl = Table(score_data, colWidths=[7 * cm, 9 * cm])
    score_tbl.setStyle(TableStyle([
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("BACKGROUND",    (0, 0), (-1, -1), C_DARK),
        ("ROUNDEDCORNERS", [6]),
        ("TOPPADDING",    (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(score_tbl)
    story.append(Spacer(1, 0.6 * cm))

    # Charts side-by-side
    radar_img = _fig_to_rl_image(radar_fig, 8.5, 8.5)
    bar_img   = _fig_to_rl_image(bar_fig,   8.5, 5.5)

    story.append(Paragraph("Domain Scores", S_H2))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=6))

    charts_tbl = Table([[radar_img, bar_img]], colWidths=[8.8 * cm, 8.8 * cm])
    charts_tbl.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("ALIGN",  (0, 0), (-1, -1), "CENTER"),
    ]))
    story.append(charts_tbl)
    story.append(Spacer(1, 0.4 * cm))

    # ==================================================================
    # PAGE 2 – Domain breakdown
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("Domain-by-Domain Analysis", S_H2))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=8))

    domain_rows = [
        [
            Paragraph("<b>Domain</b>", S_SMALL),
            Paragraph("<b>Weight</b>", S_SMALL),
            Paragraph("<b>Fuzzy Score</b>", S_SMALL),
            Paragraph("<b>Scaled (1–5)</b>", S_SMALL),
            Paragraph("<b>Contribution</b>", S_SMALL),
        ]
    ]
    for dr in domain_results:
        domain_rows.append([
            Paragraph(f"{dr.label}", S_BODY),
            Paragraph(f"{int(dr.weight * 100)}%", S_BODY),
            Paragraph(f"{dr.fuzzy_avg:.4f}", S_BODY),
            Paragraph(f"{dr.scaled_score:.2f}", S_BODY),
            Paragraph(f"{dr.weighted_contribution:.4f}", S_BODY),
        ])

    dtbl = Table(domain_rows, colWidths=[5.5 * cm, 2 * cm, 3 * cm, 3 * cm, 3.5 * cm])
    dtbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  C_DARK),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  C_MUTED),
        ("FONTNAME",      (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_BG, C_DARK]),
        ("TEXTCOLOR",     (0, 1), (-1, -1), C_TEXT),
        ("ALIGN",         (1, 0), (-1, -1), "CENTER"),
        ("GRID",          (0, 0), (-1, -1), 0.3, C_DARK),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(dtbl)
    story.append(Spacer(1, 0.6 * cm))

    # Fuzzy logic explainer
    story.append(Paragraph("Scoring Methodology", S_H2))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=6))
    story.append(Paragraph(
        "Each Likert answer (1–5) is converted to a Trapezoidal Fuzzy Number (TFN) on [0, 1], "
        "defuzzified with the Centre-of-Area (CoA) method, and re-scaled to [1, 5]. "
        "The weighted maturity index is the dot product of domain scores and their weights "
        "(A31: 25 %, A21: 15 %, B31: 20 %, C33: 25 %, D11: 15 %), following Li (2022).",
        S_BODY,
    ))
    story.append(Spacer(1, 0.4 * cm))

    # TFN table
    tfn_header = ["Score", "Linguistic Label", "TFN (a, b, c, d)", "CoA (defuzzified)"]
    tfn_data_rows = {
        1: ("Very Low",    "(0.00, 0.00, 0.10, 0.25)", "0.0417"),
        2: ("Low",         "(0.15, 0.25, 0.35, 0.50)", "0.3125"),
        3: ("Moderate",    "(0.35, 0.50, 0.50, 0.65)", "0.5000"),
        4: ("High",        "(0.50, 0.65, 0.75, 0.90)", "0.7000"),
        5: ("Very High",   "(0.75, 0.90, 1.00, 1.00)", "0.9167"),
    }
    tfn_rows = [[Paragraph(h, S_SMALL) for h in tfn_header]]
    for k, (lbl, tfn, coa) in tfn_data_rows.items():
        tfn_rows.append([Paragraph(str(k), S_BODY), Paragraph(lbl, S_BODY),
                         Paragraph(tfn, S_BODY), Paragraph(coa, S_BODY)])

    ttbl = Table(tfn_rows, colWidths=[2 * cm, 4 * cm, 6 * cm, 4 * cm])
    ttbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  C_DARK),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  C_MUTED),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_BG, C_DARK]),
        ("TEXTCOLOR",     (0, 1), (-1, -1), C_TEXT),
        ("FONTNAME",      (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("GRID",          (0, 0), (-1, -1), 0.3, C_DARK),
        ("TOPPADDING",    (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(ttbl)
    story.append(Spacer(1, 0.6 * cm))

    # Transition cost
    story.append(Paragraph("Transition Cost Estimate (HK Model)", S_H2))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=6))

    if tc["cost"] is not None:
        story.append(Paragraph(
            f"The HK Model estimates the relative investment required to advance from "
            f"<b>{classification}</b> to <b>{tc['next_tier']}</b>:",
            S_BODY,
        ))
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph(
            f"<b>C = ½ · c · δ²  =  ½ × {tc['coefficient_c']} × {tc['delta']}²  =  {tc['cost']}</b>",
            _style("formula", fontSize=11, textColor=C_ACCENT, fontName="Helvetica-Bold", alignment=TA_CENTER),
        ))
        story.append(Spacer(1, 0.2 * cm))
        story.append(Paragraph(
            f"where δ = {tc['delta']} (gap to next threshold at {tc['next_tier']}) and "
            f"c = {tc['coefficient_c']} (size-band coefficient for {tc['employee_band']} employees). "
            "This is a dimensionless index; multiply by your estimated per-point transformation "
            "budget to obtain a monetary estimate.",
            S_BODY,
        ))
    else:
        story.append(Paragraph(
            "Your organisation is already classified as a Digital Leader. "
            "Focus on sustaining and extending your digital advantage.",
            S_BODY,
        ))

    # ==================================================================
    # PAGE 3 – Recommendations
    # ==================================================================
    story.append(PageBreak())
    story.append(Paragraph("Strategic Recommendations", S_H2))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=8))
    story.append(Paragraph(
        f"Based on your classification as a <b>{classification}</b>, "
        "the following priority actions are recommended:",
        S_BODY,
    ))
    story.append(Spacer(1, 0.3 * cm))

    for i, rec in enumerate(RECOMMENDATIONS.get(classification, []), start=1):
        story.append(Paragraph(f"<b>{i}.</b>  {rec}", S_BULLET))

    story.append(Spacer(1, 0.8 * cm))
    story.append(Paragraph("Maturity Tier Reference", S_H2))
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=8))

    tier_rows = [
        [Paragraph("<b>Tier</b>", S_SMALL), Paragraph("<b>Score Range</b>", S_SMALL),
         Paragraph("<b>Description</b>", S_SMALL)],
        [Paragraph("Digital Beginner",    S_BODY), Paragraph("0.0 – 2.0", S_BODY),
         Paragraph("Digital activities are isolated and reactive. Minimal technology adoption.", S_BODY)],
        [Paragraph("Digital Transformer", S_BODY), Paragraph("2.0 – 3.5", S_BODY),
         Paragraph("Active digitisation underway; integration gaps remain; strategy formalising.", S_BODY)],
        [Paragraph("Digital Leader",      S_BODY), Paragraph("3.5 – 5.0", S_BODY),
         Paragraph("Data-driven, customer-centric, and agile. Digital is a core competitive asset.", S_BODY)],
    ]
    tier_tbl = Table(tier_rows, colWidths=[4 * cm, 3.5 * cm, 10 * cm])
    tier_tbl.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0),  C_DARK),
        ("TEXTCOLOR",     (0, 0), (-1, 0),  C_MUTED),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [C_BG, C_DARK]),
        ("TEXTCOLOR",     (0, 1), (-1, -1), C_TEXT),
        ("FONTNAME",      (0, 0), (-1, -1), "Helvetica"),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("GRID",          (0, 0), (-1, -1), 0.3, C_DARK),
        ("TOPPADDING",    (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    story.append(tier_tbl)
    story.append(Spacer(1, 0.5 * cm))

    # Footer note
    story.append(HRFlowable(width="100%", thickness=0.5, color=C_DARK, spaceAfter=4))
    story.append(Paragraph(
        "This report was generated by the SME Digital Maturity Tool. "
        "Methodology based on: Li, X. (2022). Evaluation of Digital Transformation Maturity of "
        "Small and Medium-Sized Entrepreneurial Enterprises Based on Multicriteria Framework. "
        "<i>Mathematical Problems in Engineering.</i>",
        S_SMALL,
    ))
    story.append(Paragraph(f"Generated on {today}", S_SMALL))

    doc.build(story)
    return buf.getvalue()
