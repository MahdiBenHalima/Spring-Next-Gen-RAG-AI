from pathlib import Path
from datetime import datetime
import uuid

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_RIGHT
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle
)
from reportlab.lib.units import cm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    Table,
    TableStyle
)


# ==========================================================
# RFP AI PORTFOLIO
# Executive Report Generator
# ==========================================================

COMPANY_NAME = "RFP AI PORTFOLIO"

REPORT_TITLE = "Executive Analysis Report"

REPORT_VERSION = "1.0"

REPORT_AUTHOR = "RFP AI Portfolio"

CONFIDENTIALITY = "Confidential"

# ==========================================================
# OUTPUT DIRECTORY
# ==========================================================

today = datetime.now()

OUTPUT_DIR = (
    Path("storage")
    / "outputs"
    / today.strftime("%Y")
    / today.strftime("%m")
)

OUTPUT_DIR.mkdir(
    parents=True,
    exist_ok=True
)

# ==========================================================
# STYLES
# ==========================================================

styles = getSampleStyleSheet()

TITLE_STYLE = ParagraphStyle(
    "TITLE",
    parent=styles["Heading1"],
    alignment=TA_CENTER,
    fontSize=24,
    leading=30,
    textColor=colors.HexColor("#003366"),
    spaceAfter=18
)

SUBTITLE_STYLE = ParagraphStyle(
    "SUBTITLE",
    parent=styles["Heading2"],
    alignment=TA_CENTER,
    fontSize=16,
    leading=22,
    textColor=colors.HexColor("#4F81BD"),
    spaceAfter=18
)

SECTION_STYLE = ParagraphStyle(
    "SECTION",
    parent=styles["Heading2"],
    fontSize=18,
    textColor=colors.HexColor("#003366"),
    spaceAfter=10
)

BODY_STYLE = ParagraphStyle(
    "BODY",
    parent=styles["BodyText"],
    fontSize=11,
    leading=18,
    spaceAfter=10
)

CENTER_STYLE = ParagraphStyle(
    "CENTER",
    parent=BODY_STYLE,
    alignment=TA_CENTER
)

FOOTER_STYLE = ParagraphStyle(
    "FOOTER",
    parent=BODY_STYLE,
    alignment=TA_RIGHT,
    fontSize=9,
    textColor=colors.grey
)

# ==========================================================
# PDF HEADER / FOOTER
# ==========================================================

def add_header_footer(canvas, doc):

    canvas.saveState()

    canvas.setFont(
        "Helvetica-Bold",
        10
    )

    canvas.drawString(
        2 * cm,
        28.5 * cm,
        COMPANY_NAME
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawRightString(
        19 * cm,
        28.5 * cm,
        REPORT_TITLE
    )

    canvas.line(
        2 * cm,
        28.2 * cm,
        19 * cm,
        28.2 * cm
    )

    canvas.line(
        2 * cm,
        1.7 * cm,
        19 * cm,
        1.7 * cm
    )

    canvas.setFont(
        "Helvetica",
        9
    )

    canvas.drawString(
        2 * cm,
        1.2 * cm,
        COMPANY_NAME
    )

    canvas.drawRightString(
        19 * cm,
        1.2 * cm,
        f"Page {doc.page}"
    )

    canvas.restoreState()

# ==========================================================
# SECTION GENERATOR
# ==========================================================

def add_section(

    story,

    title,

    content

):

    story.append(
        Paragraph(
            title,
            SECTION_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            0.2 * cm
        )
    )

    story.append(
        Paragraph(
            content.replace(
                "\n",
                "<br/>"
            ),
            BODY_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            0.6 * cm
        )
    )

# ==========================================================
# TABLE OF CONTENTS
# ==========================================================

def add_table_of_contents(story):

    story.append(
        Paragraph(
            "Table of Contents",
            SECTION_STYLE
        )
    )

    toc = [

        ["1", "Executive Summary"],

        ["2", "Tender Presentation"],

        ["3", "Requirements Analysis"],

        ["4", "Technical Study"],

        ["5", "Resource Analysis"],

        ["6", "Financial Analysis"],

        ["6.1", "Financial ROI Analysis"],

        ["7", "Risk Analysis"],

        ["8", "GO / NO GO Decision"],

        ["9", "Action Plan"],

        ["10", "Conclusion"]

    ]

    table = Table(
        toc,
        colWidths=[1.5 * cm, 13 * cm]
    )

    table.setStyle(
        TableStyle(
            [

                ("GRID", (0,0), (-1,-1), 0.3, colors.grey),

                ("BACKGROUND",(0,0),(-1,-1),colors.whitesmoke),

                ("FONTNAME",(0,0),(-1,-1),"Helvetica"),

                ("BOTTOMPADDING",(0,0),(-1,-1),6)

            ]
        )
    )

    story.append(table)

    story.append(PageBreak())

# ==========================================================
# COVER PAGE
# ==========================================================

def add_cover_page(story, report):

    story.append(
        Spacer(
            1,
            2 * cm
        )
    )

    story.append(
        Paragraph(
            COMPANY_NAME,
            TITLE_STYLE
        )
    )

    story.append(
        Paragraph(
            "AI Tender Analysis Platform",
            SUBTITLE_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            2 * cm
        )
    )

    story.append(
        Paragraph(
            REPORT_TITLE,
            TITLE_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            1.5 * cm
        )
    )

    story.append(
        Paragraph(
            report.cover_page,
            CENTER_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            2 * cm
        )
    )

    story.append(
        Paragraph(
            f"<b>Date :</b> {datetime.now().strftime('%d/%m/%Y')}",
            CENTER_STYLE
        )
    )

    story.append(
        Paragraph(
            f"<b>Version :</b> {REPORT_VERSION}",
            CENTER_STYLE
        )
    )

    story.append(
        Paragraph(
            f"<b>Prepared by :</b> {REPORT_AUTHOR}",
            CENTER_STYLE
        )
    )

    story.append(
        Paragraph(
            f"<b>Classification :</b> {CONFIDENTIALITY}",
            CENTER_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            4 * cm
        )
    )

    story.append(
        Paragraph(
            "AI Portfolio",
            FOOTER_STYLE
        )
    )

    story.append(PageBreak())


# ==========================================================
# MAIN PDF
# ==========================================================

def generate_final_report_pdf(report):

    filename = (
        f"executive_report_{uuid.uuid4().hex[:8]}.pdf"
    )

    pdf_path = OUTPUT_DIR / filename

    doc = SimpleDocTemplate(

        str(pdf_path),

        rightMargin=2 * cm,

        leftMargin=2 * cm,

        topMargin=2 * cm,

        bottomMargin=2 * cm

    )

    story = []

    # ===========================================
    # COVER PAGE
    # ===========================================

    add_cover_page(
        story,
        report
    )

    # ===========================================
    # TABLE OF CONTENTS
    # ===========================================

    add_table_of_contents(
        story
    )

    # ===========================================
    # DASHBOARD
    # ===========================================

    add_dashboard(
        story,
        report
    )

    # ===========================================
    # EXECUTIVE SUMMARY
    # ===========================================

    add_section(
        story,
        "1. Executive Summary",
        report.executive_summary
    )

    # ===========================================

    add_section(
        story,
        "2. Tender Presentation",
        report.tender_presentation
    )

    # ===========================================

    add_section(
        story,
        "3. Requirements Analysis",
        report.requirements_analysis
    )

    # ===========================================

    add_section(
        story,
        "4. Technical Study",
        report.technical_study
    )

    # ===========================================

    add_section(
        story,
        "5. Resource Analysis",
        report.resource_analysis
    )

    add_resource_table(
        story,
        report
    )

    # ===========================================

    add_section(
        story,
        "6. Financial Analysis",
        report.financial_analysis
    )

    add_budget_table(
        story,
        report
    )

    add_roi_section(
        story,
        report
    )

    # ===========================================

    add_section(
        story,
        "7. Risk Analysis",
        report.risk_analysis
    )

    add_risk_table(
        story,
        report
    )

    # ===========================================

    add_section(
        story,
        "8. GO / NO GO Decision",
        report.go_no_go_analysis
    )

    add_go_no_go_dashboard(
        story,
        report
    )

    # ===========================================

    add_section(
        story,
        "9. Action Plan",
        report.action_plan
    )

    # ===========================================

    add_section(
        story,
        "10. Conclusion",
        report.conclusion
    )

    # ===========================================
    # BUILD
    # ===========================================

    doc.build(

        story,

        onFirstPage=add_header_footer,

        onLaterPages=add_header_footer

    )

    return (
        f"/api/v1/files/"
        f"{today.year}/"
        f"{today.month:02d}/"
        f"{filename}"
    )
# ==========================================================
# EXECUTIVE DASHBOARD
# ==========================================================

def add_dashboard(story, report):

    story.append(
        Paragraph(
            "Executive Dashboard",
            SECTION_STYLE
        )
    )

    data = [

        ["Indicator", "Value"],

        ["Decision", report.go_no_go_analysis[:60] + "..."],

        ["Financial Analysis", report.financial_analysis[:60] + "..."],

        ["Risk Analysis", report.risk_analysis[:60] + "..."],

        ["Technical Study", report.technical_study[:60] + "..."]

    ]

    table = Table(

        data,

        colWidths=[6*cm,10*cm]

    )

    table.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#003366")),

            ("TEXTCOLOR",(0,0),(-1,0),colors.white),

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

            ("BOTTOMPADDING",(0,0),(-1,0),8),

            ("BACKGROUND",(0,1),(-1,-1),colors.whitesmoke)

        ])

    )

    story.append(table)

    story.append(Spacer(1,0.8*cm))

# ==========================================================
# RESOURCE TABLE
# ==========================================================

def add_resource_table(story, report):

    story.append(
        Paragraph(
            "Resource Planning",
            SECTION_STYLE
        )
    )

    data = [

        [
            "Role",
            "Charge (HJ)"
        ]

    ]

    for resource in report.resource_result.ressources:

        data.append(

            [

                resource.role,

                str(resource.charge_hj)

            ]

        )

    data.append(

        [

            "TOTAL",

            str(report.resource_result.total_hj)

        ]

    )

    table = Table(

        data,

        colWidths=[10 * cm, 5 * cm]

    )

    table.setStyle(

        TableStyle([

            ("BACKGROUND", (0,0), (-1,0), colors.HexColor("#1F4E79")),

            ("TEXTCOLOR", (0,0), (-1,0), colors.white),

            ("GRID", (0,0), (-1,-1), 0.5, colors.grey),

            ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),

            ("BACKGROUND", (0,1), (-1,-2), colors.whitesmoke),

            ("BACKGROUND", (0,-1), (-1,-1), colors.HexColor("#D9EAD3")),

            ("FONTNAME", (0,-1), (-1,-1), "Helvetica-Bold"),

            ("ALIGN", (1,1), (-1,-1), "CENTER"),

            ("BOTTOMPADDING", (0,0), (-1,0), 8)

        ])

    )

    story.append(table)

    story.append(
        Spacer(
            1,
            0.6 * cm
        )
    )

def add_budget_table(story, report):

    story.append(
        Paragraph(
            "Budget Details",
            SECTION_STYLE
        )
    )

    data = [

        [
            "Role",
            "Charge (HJ)",
            "TJM (€)",
            "Cost (€)"
        ]

    ]

    for ligne in report.budget_result.lignes:

        data.append(

            [

                ligne.role,

                str(ligne.charge_hj),

                f"{ligne.tjm:.2f}",

                f"{ligne.cost:.2f}"

            ]

        )

    data.append(

        [

            "",

            "",

            "TOTAL",

            f"{report.budget_result.total_cost:.2f} €"

        ]

    )

    table = Table(

        data,

        colWidths=[6*cm,3*cm,3*cm,4*cm]

    )

    table.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#1F4E79")),

            ("TEXTCOLOR",(0,0),(-1,0),colors.white),

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

            ("BACKGROUND",(0,1),(-1,-2),colors.whitesmoke),

            ("BACKGROUND",(0,-1),(-1,-1),colors.HexColor("#D9EAD3")),

            ("FONTNAME",(0,-1),(-1,-1),"Helvetica-Bold"),

            ("ALIGN",(1,1),(-1,-1),"CENTER"),

            ("BOTTOMPADDING",(0,0),(-1,0),8)

        ])

    )

    story.append(table)

    story.append(
        Spacer(
            1,
            0.6*cm
        )
    )

# ==========================================================
# ROI ANALYSIS
# ==========================================================

def add_roi_section(story, report):

    roi = getattr(report, "roi_result", None)

    if roi is None:
        return

    story.append(
        Paragraph(
            "Financial ROI Analysis",
            SECTION_STYLE
        )
    )

    data = [
        ["Indicator", "Value"],

        [
            "Initial Investment",
            f"{roi.investment:,.2f} €"
        ],

        [
            "Expected Annual Gains",
            f"{roi.annual_gains:,.2f} €"
        ],

        [
            "ROI Year 1",
            f"{roi.roi:.2f} %"
        ],

        [
            "Payback Period",
            (
                f"{roi.payback_months:.2f} months"
                if roi.payback_months is not None
                else "Infinite"
            )
        ]
    ]

    table = Table(
        data,
        colWidths=[7 * cm, 9 * cm]
    )

    table.setStyle(
        TableStyle([
            (
                "BACKGROUND",
                (0, 0),
                (-1, 0),
                colors.HexColor("#1F4E79")
            ),

            (
                "TEXTCOLOR",
                (0, 0),
                (-1, 0),
                colors.white
            ),

            (
                "GRID",
                (0, 0),
                (-1, -1),
                0.5,
                colors.grey
            ),

            (
                "FONTNAME",
                (0, 0),
                (-1, 0),
                "Helvetica-Bold"
            ),

            (
                "BACKGROUND",
                (0, 1),
                (-1, -1),
                colors.whitesmoke
            ),

            (
                "FONTNAME",
                (0, 1),
                (0, -1),
                "Helvetica-Bold"
            ),

            (
                "ALIGN",
                (1, 1),
                (1, -1),
                "CENTER"
            ),

            (
                "VALIGN",
                (0, 0),
                (-1, -1),
                "MIDDLE"
            ),

            (
                "BOTTOMPADDING",
                (0, 0),
                (-1, 0),
                8
            )
        ])
    )

    story.append(table)

    story.append(
        Spacer(
            1,
            0.5 * cm
        )
    )

    story.append(
        Paragraph(
            "<b>Financial Interpretation</b>",
            BODY_STYLE
        )
    )

    story.append(
        Paragraph(
            roi.analysis,
            BODY_STYLE
        )
    )

    story.append(
        Spacer(
            1,
            0.6 * cm
        )
    )

def add_risk_table(story, report):

    story.append(
        Paragraph(
            "Risk Register",
            SECTION_STYLE
        )
    )

    data = [

        [

            "Category",

            "Level",

            "Justification",

            "Recommendation"

        ]

    ]

    for risque in report.risk_result.risques:

        data.append(

            [

                risque.categorie,

                risque.niveau,

                risque.justification,

                risque.recommandation

            ]

        )

    table = Table(

        data,

        colWidths=[3*cm,2*cm,5.5*cm,5.5*cm]

    )

    table.setStyle(

        TableStyle([

            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#C0504D")),

            ("TEXTCOLOR",(0,0),(-1,0),colors.white),

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),

            ("BACKGROUND",(0,1),(-1,-1),colors.whitesmoke),

            ("VALIGN",(0,0),(-1,-1),"TOP"),

            ("BOTTOMPADDING",(0,0),(-1,0),8)

        ])

    )

    story.append(table)

    story.append(
        Spacer(
            1,
            0.6*cm
        )
    )

def add_go_no_go_dashboard(story, report):

    result = report.go_no_go_result

    decision_color = (

        colors.green

        if result.decision.upper() == "GO"

        else colors.red

    )

    story.append(

        Paragraph(

            "GO / NO GO Dashboard",

            SECTION_STYLE

        )

    )

    data = [

        ["Decision", result.decision],

        ["Global Score", f"{result.score_global:.2f}"],

        ["Technical Score", f"{result.score_technique:.2f}"],

        ["Total HJ", f"{result.total_hj:.0f}"],

        ["Total Cost", f"{result.total_cost:.2f} €"]

    ]

    table = Table(

        data,

        colWidths=[6*cm,10*cm]

    )

    table.setStyle(

        TableStyle([

            ("GRID",(0,0),(-1,-1),0.5,colors.grey),

            ("BACKGROUND",(0,0),(-1,0),decision_color),

            ("TEXTCOLOR",(0,0),(-1,0),colors.white),

            ("FONTNAME",(0,0),(-1,-1),"Helvetica-Bold"),

            ("BACKGROUND",(0,1),(-1,-1),colors.whitesmoke),

            ("BOTTOMPADDING",(0,0),(-1,0),8)

        ])

    )

    story.append(table)

    story.append(
        Spacer(
            1,
            0.5*cm
        )
    )

    story.append(
        Paragraph(
            "<b>Strengths</b>",
            BODY_STYLE
        )
    )

    for point in result.points_forts:
        story.append(
            Paragraph(
                f"• {point}",
                BODY_STYLE
            )
        )

    story.append(
        Spacer(
            1,
            0.3*cm
        )
    )

    story.append(
        Paragraph(
            "<b>Weaknesses</b>",
            BODY_STYLE
        )
    )

    for point in result.points_faibles:
        story.append(
            Paragraph(
                f"• {point}",
                BODY_STYLE
            )
        )

    story.append(
        Spacer(
            1,
            0.3*cm
        )
    )

    story.append(
        Paragraph(
            "<b>Recommendations</b>",
            BODY_STYLE
        )
    )

    for reco in result.recommandations:
        story.append(
            Paragraph(
                f"• {reco}",
                BODY_STYLE
            )
        )

    story.append(
        Spacer(
            1,
            0.8*cm
        )
    )