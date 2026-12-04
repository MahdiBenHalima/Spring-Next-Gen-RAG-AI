import os
import uuid
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)

from app.core.config import settings


def generate_pdf(
    title: str,
    data
) -> str:

    # =====================================================
    # DOSSIER DE SORTIE
    # =====================================================

    today = datetime.now()

    output_dir = os.path.join(
        settings.STORAGE_DIR,
        "outputs",
        str(today.year),
        f"{today.month:02d}"
    )

    os.makedirs(
        output_dir,
        exist_ok=True
    )

    filename = (
        f"{title.lower().replace(' ', '_')}_"
        f"{uuid.uuid4().hex[:8]}.pdf"
    )

    pdf_path = os.path.join(
        output_dir,
        filename
    )

    # =====================================================
    # PDF
    # =====================================================

    doc = SimpleDocTemplate(pdf_path)

    styles = getSampleStyleSheet()

    elements = []

    elements.append(
        Paragraph(
            f"<b>{title}</b>",
            styles["Title"]
        )
    )

    elements.append(
        Paragraph(
            today.strftime("%d/%m/%Y %H:%M:%S"),
            styles["Normal"]
        )
    )

    elements.append(
        Spacer(1, 20)
    )

    # Compatible Pydantic v2

    if hasattr(data, "model_dump"):
        data = data.model_dump()

    # =====================================================
    # RESOURCE ESTIMATION
    # =====================================================

    if isinstance(data, dict) and "ressources" in data:

        table_data = [
            ["Role", "Charge (H/J)"]
        ]

        total = 0

        for item in data["ressources"]:

            role = item.get("role", "")

            charge = item.get("charge_hj", 0)

            total += charge

            table_data.append([
                role,
                str(charge)
            ])

        table_data.append([
            "TOTAL",
            str(total)
        ])

        table = Table(table_data)

        table.setStyle(

            TableStyle([

                ("GRID", (0, 0), (-1, -1), 1, colors.black),

                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),

                ("BACKGROUND", (0, -1), (-1, -1), colors.beige),

                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),

                ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),

                ("ALIGN", (1, 1), (-1, -1), "CENTER")

            ])

        )

        elements.append(table)

    # =====================================================
    # AFFICHAGE STANDARD
    # =====================================================

    else:

        for key, value in data.items():

            if key == "pdf_path":
                continue

            if value is None:
                continue

            if isinstance(value, str) and not value.strip():
                continue

            elements.append(

                Paragraph(

                    f"<b>{key}</b>",

                    styles["Heading2"]

                )

            )

            # =====================================================
            # PLANNING
            # =====================================================

            if key == "planning":

                lines = []

                for phase in value:

                    lines.append(
                        f"<b>{phase.get('phase', '')}</b>"
                    )

                    for task in phase.get("taches", []):

                        lines.append(
                            f"• {task}"
                        )

                    lines.append("")

                text = "<br/>".join(lines)

            # =====================================================
            # LISTES
            # =====================================================

            elif isinstance(value, list):

                text = "<br/><br/>".join(
                    str(item)
                    for item in value
                )

            # =====================================================
            # DICTIONNAIRES
            # =====================================================

            elif isinstance(value, dict):

                text = "<br/>".join(
                    f"<b>{k}</b> : {v}"
                    for k, v in value.items()
                )

            # =====================================================
            # TEXTE SIMPLE
            # =====================================================

            else:

                text = str(value)

            elements.append(

                Paragraph(

                    text,

                    styles["BodyText"]

                )

            )

            elements.append(

                Spacer(1, 12)

            )

    # =====================================================
    # GENERATION PDF
    # =====================================================

    doc.build(elements)

    return f"/api/v1/files/{today.year}/{today.month:02d}/{filename}"