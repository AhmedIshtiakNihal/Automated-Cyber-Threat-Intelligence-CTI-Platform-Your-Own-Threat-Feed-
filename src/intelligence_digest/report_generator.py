"""Generate PDF/HTML intelligence digest."""

from datetime import datetime
from pathlib import Path
from typing import Dict, List

from jinja2 import Environment, FileSystemLoader
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy import text

from src.api_server.db import get_engine
from src.utils import setup_logging


class ReportGenerator:
    def __init__(self) -> None:
        self.logger = setup_logging("digest.generator")

    def fetch_data(self) -> Dict[str, List[Dict]]:
        with get_engine().connect() as conn:
            top_iocs = conn.execute(
                text("SELECT ioc_value, ioc_type, threat_score FROM iocs ORDER BY threat_score DESC LIMIT 20")
            ).mappings().all()
            top_actors = conn.execute(
                text(
                    """
                    SELECT ta.name, COUNT(l.ioc_id) AS indicator_count
                    FROM threat_actors ta
                    LEFT JOIN ioc_threat_actor_links l ON ta.id = l.actor_id
                    GROUP BY ta.name
                    ORDER BY indicator_count DESC
                    LIMIT 10
                    """
                )
            ).mappings().all()
            new_iocs = conn.execute(
                text("SELECT ioc_value, ioc_type, last_seen FROM iocs ORDER BY last_seen DESC LIMIT 20")
            ).mappings().all()

        return {"top_iocs": top_iocs, "top_actors": top_actors, "new_iocs": new_iocs}

    def generate_pdf(self, output_path: Path) -> None:
        data = self.fetch_data()
        c = canvas.Canvas(str(output_path), pagesize=letter)
        width, height = letter

        c.setFont("Helvetica-Bold", 16)
        c.drawString(50, height - 50, "Cyber Threat Intelligence Daily Brief")
        c.setFont("Helvetica", 10)
        c.drawString(50, height - 70, f"Generated: {datetime.utcnow().isoformat()}Z")

        y = height - 110
        c.setFont("Helvetica-Bold", 12)
        c.drawString(50, y, "Top IOCs")
        y -= 20
        c.setFont("Helvetica", 9)
        for ioc in data["top_iocs"]:
            c.drawString(50, y, f"{ioc['ioc_value']} ({ioc['ioc_type']}) score={ioc['threat_score']}")
            y -= 12
            if y < 100:
                c.showPage()
                y = height - 50

        c.showPage()
        c.save()

    def generate_html(self, output_path: Path) -> None:
        data = self.fetch_data()
        env = Environment(loader=FileSystemLoader(Path(__file__).parent / "templates"))
        template = env.get_template("report.html")
        html = template.render(data=data, generated_at=datetime.utcnow().isoformat() + "Z")
        output_path.write_text(html, encoding="utf-8")
