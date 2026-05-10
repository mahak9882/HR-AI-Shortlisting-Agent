"""
PDF Report Generator using ReportLab.
Produces a professional shortlist report with:
- Candidate ranking table
- Per-dimension rubric scores with progress bars
- Recommendation badges
- Justifications per dimension
"""
 
import logging
import os
from datetime import datetime
from pathlib import Path
from typing import Any
 
logger = logging.getLogger(__name__)
 
 
def generate_pdf_report(job_run_data: dict[str, Any], output_dir: str = "./reports") -> str:
    """
    Generate a PDF shortlist report.
    Returns the path to the generated PDF.
    """
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import mm
        from reportlab.platypus import (
            SimpleDocTemplate, Table, TableStyle, Paragraph,
            Spacer, HRFlowable, KeepTogether
        )
        from reportlab.lib.enums import TA_CENTER, TA_LEFT
    except ImportError:
        raise ImportError("ReportLab not installed. Run: pip install reportlab")
 
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    job_run_id = job_run_data.get("job_run_id", "unknown")
    filename   = f"shortlist_{job_run_id[:8]}_{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath   = os.path.join(output_dir, filename)
 
    doc    = SimpleDocTemplate(filepath, pagesize=A4,
                                rightMargin=15*mm, leftMargin=15*mm,
                                topMargin=20*mm, bottomMargin=15*mm)
    styles = getSampleStyleSheet()
    story  = []
 
    # ── Palette ──────────────────────────────────────────────────────────────
    DARK       = colors.HexColor("#1a1a2e")
    ACCENT     = colors.HexColor("#4361ee")
    HIRE_GREEN = colors.HexColor("#06d6a0")
    NO_HIRE    = colors.HexColor("#ef233c")
    REVIEW     = colors.HexColor("#f4a261")
    LIGHT_BG   = colors.HexColor("#f8f9fa")
    MID_GRAY   = colors.HexColor("#6c757d")
 
    title_style = ParagraphStyle("Title", parent=styles["Heading1"],
                                  fontSize=22, textColor=DARK,
                                  spaceAfter=6, alignment=TA_CENTER)
    sub_style   = ParagraphStyle("Sub", parent=styles["Normal"],
                                  fontSize=10, textColor=MID_GRAY,
                                  spaceAfter=4, alignment=TA_CENTER)
    h2_style    = ParagraphStyle("H2", parent=styles["Heading2"],
                                  fontSize=14, textColor=DARK, spaceBefore=12)
    body_style  = ParagraphStyle("Body", parent=styles["Normal"],
                                  fontSize=9, textColor=DARK, leading=13)
    just_style  = ParagraphStyle("Just", parent=styles["Normal"],
                                  fontSize=8, textColor=MID_GRAY, leftIndent=10)
 
    # ── Header ────────────────────────────────────────────────────────────────
    story.append(Paragraph("HR Candidate Shortlist Report", title_style))
    jd = job_run_data.get("jd_structured", {})
    story.append(Paragraph(f"Role: {jd.get('role_title', 'N/A')}  |  "
                            f"Run ID: {job_run_id[:8]}  |  "
                            f"Generated: {datetime.utcnow().strftime('%d %b %Y %H:%M')} UTC",
                            sub_style))
    story.append(HRFlowable(width="100%", thickness=1, color=ACCENT, spaceAfter=12))
 
    # ── Summary Table ─────────────────────────────────────────────────────────
    candidates = job_run_data.get("candidates", [])
    story.append(Paragraph("Candidate Rankings", h2_style))
    story.append(Spacer(1, 4))
 
    table_data = [["Rank", "Name", "Skills", "Exp", "Edu", "Projects", "Comm", "Total", "Rec."]]
    for i, c in enumerate(candidates, 1):
        scores = c.get("scores", {})
        rec    = c.get("recommendation", "REVIEW")
        table_data.append([
            str(i),
            c.get("name", "N/A")[:28],
            f"{scores.get('skills',{}).get('score', 0):.1f}",
            f"{scores.get('experience',{}).get('score', 0):.1f}",
            f"{scores.get('education',{}).get('score', 0):.1f}",
            f"{scores.get('projects',{}).get('score', 0):.1f}",
            f"{scores.get('communication',{}).get('score', 0):.1f}",
            f"{c.get('total_score', 0):.2f}",
            rec,
        ])
 
    col_widths = [12*mm, 55*mm, 17*mm, 17*mm, 17*mm, 17*mm, 17*mm, 18*mm, 20*mm]
    tbl = Table(table_data, colWidths=col_widths, repeatRows=1)
 
    def rec_color(rec: str):
        return {
            "HIRE":    HIRE_GREEN,
            "NO-HIRE": NO_HIRE,
            "REVIEW":  REVIEW,
        }.get(rec, MID_GRAY)
 
    tbl_style = [
        ("BACKGROUND",  (0, 0), (-1, 0),  DARK),
        ("TEXTCOLOR",   (0, 0), (-1, 0),  colors.white),
        ("FONTNAME",    (0, 0), (-1, 0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0, 0), (-1, 0),  8),
        ("ALIGN",       (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",      (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [LIGHT_BG, colors.white]),
        ("FONTSIZE",    (0, 1), (-1, -1), 8),
        ("GRID",        (0, 0), (-1, -1), 0.3, colors.HexColor("#dee2e6")),
        ("TOPPADDING",  (0, 0), (-1, -1), 5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]
    # Color recommendation column
    for i, c in enumerate(candidates, 1):
        rec = c.get("recommendation", "REVIEW")
        tbl_style.append(("BACKGROUND", (8, i), (8, i), rec_color(rec)))
        tbl_style.append(("TEXTCOLOR",  (8, i), (8, i), colors.white))
        tbl_style.append(("FONTNAME",   (8, i), (8, i), "Helvetica-Bold"))
 
    tbl.setStyle(TableStyle(tbl_style))
    story.append(tbl)
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dee2e6")))
 
    # ── Per-Candidate Detail Cards ────────────────────────────────────────────
    story.append(Paragraph("Candidate Detail Breakdown", h2_style))
 
    for i, c in enumerate(candidates, 1):
        scores = c.get("scores", {})
        rec    = c.get("recommendation", "REVIEW")
        name   = c.get("name", "Unknown")
 
        card_elements = []
        card_elements.append(Spacer(1, 8))
 
        # Candidate header
        header_data = [[
            Paragraph(f"#{i}  {name}", ParagraphStyle(
                "CName", parent=styles["Normal"],
                fontSize=11, textColor=colors.white, fontName="Helvetica-Bold"
            )),
            Paragraph(f"Total: {c.get('total_score', 0):.2f} / 10", ParagraphStyle(
                "CScore", parent=styles["Normal"],
                fontSize=11, textColor=colors.white, alignment=TA_CENTER
            )),
            Paragraph(rec, ParagraphStyle(
                "CRec", parent=styles["Normal"],
                fontSize=11, textColor=rec_color(rec), fontName="Helvetica-Bold", alignment=TA_CENTER
            )),
        ]]
        header_tbl = Table(header_data, colWidths=[100*mm, 50*mm, 25*mm])
        header_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0, 0), (-1, -1), DARK),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
            ("TOPPADDING",    (0, 0), (-1, -1), 8),
            ("LEFTPADDING",   (0, 0), (0, -1),  10),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ]))
        card_elements.append(header_tbl)
 
        # Dimension rows
        dims = [
            ("Skills Match",          "skills",        0.30),
            ("Experience Relevance",  "experience",    0.25),
            ("Education & Certs",     "education",     0.15),
            ("Projects / Portfolio",  "projects",      0.20),
            ("Communication Quality", "communication", 0.10),
        ]
        for label, key, weight in dims:
            dim_data = scores.get(key, {})
            score    = dim_data.get("score", 0)
            just     = dim_data.get("justification", "N/A")
 
            row_data = [[
                Paragraph(f"<b>{label}</b>  (weight {int(weight*100)}%)", body_style),
                Paragraph(f"<b>{score:.1f}</b>/10", ParagraphStyle(
                    "Sc", parent=styles["Normal"],
                    fontSize=9, fontName="Helvetica-Bold",
                    textColor=ACCENT, alignment=TA_CENTER,
                )),
            ]]
            row_tbl = Table(row_data, colWidths=[135*mm, 30*mm])
            row_tbl.setStyle(TableStyle([
                ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
                ("TOPPADDING",    (0, 0), (-1, -1), 4),
                ("LEFTPADDING",   (0, 0), (0, -1),  8),
            ]))
            card_elements.append(row_tbl)
            card_elements.append(Paragraph(f"↳ {just}", just_style))
 
        # Recommendation reason
        reason = scores.get("recommendation_reason", "")
        if reason:
            card_elements.append(Spacer(1, 4))
            card_elements.append(Paragraph(
                f"<b>Summary:</b> {reason}",
                ParagraphStyle("Reason", parent=styles["Normal"],
                               fontSize=8.5, textColor=DARK, leftIndent=8, spaceBefore=4)
            ))
 
        story.append(KeepTogether(card_elements))
        story.append(Spacer(1, 6))
 
    # ── Footer ────────────────────────────────────────────────────────────────
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor("#dee2e6")))
    story.append(Paragraph(
        "Generated by HR Resume & LinkedIn Shortlisting Agent  |  For internal HR use only",
        ParagraphStyle("Footer", parent=styles["Normal"],
                       fontSize=7, textColor=MID_GRAY, alignment=TA_CENTER, spaceBefore=6)
    ))
 
    doc.build(story)
    logger.info(f"PDF report generated: {filepath}")
    return filepath
 