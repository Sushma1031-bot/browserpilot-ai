"""
BrowserPilot AI - Report Agent / Generator
Builds PDF, CSV, and JSON reports for a completed task: instruction, time,
websites visited, extracted data, screenshots, and the final recommendation.
"""
import json
import os
import uuid
from datetime import datetime

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (
    Image,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from config import settings


class ReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.styles.add(
            ParagraphStyle(name="BPTitle", fontSize=20, leading=24, spaceAfter=12, textColor=colors.HexColor("#1E1B4B"))
        )
        self.styles.add(
            ParagraphStyle(name="BPHeading", fontSize=13, leading=18, spaceBefore=14, spaceAfter=6, textColor=colors.HexColor("#4338CA"))
        )

    def generate(self, task: dict, result: dict, screenshots: list[str]) -> dict:
        """task: row from the tasks table. result: workflow output dict with
        keys like 'items', 'websites_visited', 'recommendation'.
        Returns dict of {pdf_path, csv_path, json_path}."""
        report_id = str(uuid.uuid4())[:8]
        base_name = f"{task['id']}_{report_id}"

        json_path = self._write_json(base_name, task, result)
        csv_path = self._write_csv(base_name, result)
        pdf_path = self._write_pdf(base_name, task, result, screenshots)

        return {"report_id": report_id, "pdf_path": pdf_path, "csv_path": csv_path, "json_path": json_path}

    # ------------------------------------------------------------------

    def _write_json(self, base_name: str, task: dict, result: dict) -> str:
        path = os.path.join(settings.REPORTS_DIR, f"{base_name}.json")
        payload = {
            "task": task["instruction"],
            "workflow": task["workflow"],
            "generated_at": datetime.utcnow().isoformat(),
            "websites_visited": result.get("websites_visited", []),
            "items": result.get("items", []),
            "recommendation": result.get("recommendation", ""),
        }
        with open(path, "w") as f:
            json.dump(payload, f, indent=2)
        return path

    def _write_csv(self, base_name: str, result: dict) -> str:
        path = os.path.join(settings.REPORTS_DIR, f"{base_name}.csv")
        items = result.get("items", [])
        df = pd.DataFrame(items) if items else pd.DataFrame([{"note": "no data extracted"}])
        df.to_csv(path, index=False)
        return path

    def _write_pdf(self, base_name: str, task: dict, result: dict, screenshots: list[str]) -> str:
        path = os.path.join(settings.REPORTS_DIR, f"{base_name}.pdf")
        doc = SimpleDocTemplate(path, pagesize=A4, topMargin=2 * cm, bottomMargin=2 * cm)
        story = []

        story.append(Paragraph("BrowserPilot AI - Task Report", self.styles["BPTitle"]))
        story.append(Paragraph(f"<b>Task:</b> {task['instruction']}", self.styles["Normal"]))
        story.append(Paragraph(f"<b>Workflow:</b> {task['workflow']}", self.styles["Normal"]))
        story.append(Paragraph(f"<b>Generated:</b> {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", self.styles["Normal"]))
        story.append(Spacer(1, 10))

        websites = result.get("websites_visited", [])
        if websites:
            story.append(Paragraph("Websites Visited", self.styles["BPHeading"]))
            story.append(Paragraph(", ".join(websites), self.styles["Normal"]))

        items = result.get("items", [])
        if items:
            story.append(Paragraph("Extracted Data", self.styles["BPHeading"]))
            keys = list(items[0].keys())
            table_data = [keys] + [[str(item.get(k, "")) for k in keys] for item in items[:25]]
            table = Table(table_data, hAlign="LEFT")
            table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#4338CA")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                        ("FONTSIZE", (0, 0), (-1, -1), 8),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#D1D5DB")),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F3F4F6")]),
                    ]
                )
            )
            story.append(table)

        recommendation = result.get("recommendation")
        if recommendation:
            story.append(Paragraph("Final Recommendation", self.styles["BPHeading"]))
            story.append(Paragraph(recommendation, self.styles["Normal"]))

        if screenshots:
            story.append(Paragraph("Screenshots", self.styles["BPHeading"]))
            for shot in screenshots[:6]:
                if os.path.exists(shot):
                    try:
                        story.append(Image(shot, width=15 * cm, height=8.5 * cm))
                        story.append(Spacer(1, 8))
                    except Exception:
                        continue

        doc.build(story)
        return path


report_generator = ReportGenerator()
