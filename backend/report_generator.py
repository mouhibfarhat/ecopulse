from fpdf import FPDF
from datetime import datetime
import os

class PDFReport(FPDF):
    def header(self):
        self.set_font('Arial', 'B', 15)
        self.cell(0, 10, 'EcoPulse Environmental Audit Report', 0, 1, 'C')
        self.ln(5)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, title):
        self.set_font('Arial', 'B', 12)
        self.set_fill_color(200, 220, 255)
        self.cell(0, 6, title, 0, 1, 'L', 1)
        self.ln(4)

    def chapter_body(self, body):
        self.set_font('Arial', '', 11)
        self.multi_cell(0, 5, body)
        self.ln()

def generate_audit_report(stats, history_summary):
    pdf = PDFReport()
    pdf.add_page()
    
    # 1. General Info
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 10, f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", 0, 1)
    pdf.cell(0, 10, f"Facility: Simulated SME Prototype", 0, 1)
    pdf.ln(5)

    # 2. Executive Summary
    pdf.chapter_title("Executive Summary")
    summary_text = (
        f"Current Green Score: {stats['green_score']}/100\n"
        f"Compliance Status: {stats['compliance_status']}\n"
        f"Compliance Rate: {stats['compliance_percent']}%\n"
        f"Estimated Carbon Footprint: {stats['carbon_footprint_kg']} kgCO2/h"
    )
    pdf.chapter_body(summary_text)

    # 3. Recommendations
    pdf.chapter_title("AI Recommendations")
    if stats['recommendations']:
        rec_text = "\n".join([f"- {rec}" for rec in stats['recommendations']])
    else:
        rec_text = "No critical issues detected. System operating optimally."
    pdf.chapter_body(rec_text)

    # 4. Data Summary
    pdf.chapter_title("Recent Sensor Data Summary (Last 1 Hour)")
    data_text = (
        f"Average CO2 Level: {history_summary['avg_co2']:.1f} ppm\n"
        f"Average Energy Usage: {history_summary['avg_energy']:.1f} kW\n"
        f"Peak CO2 Level: {history_summary['max_co2']:.1f} ppm"
    )
    pdf.chapter_body(data_text)

    # 5. Certification
    pdf.ln(10)
    pdf.set_font('Arial', 'B', 14)
    if stats['green_score'] >= 80:
        pdf.set_text_color(0, 128, 0)
        pdf.cell(0, 10, "CERTIFIED SUSTAINABLE", 0, 1, 'C')
    else:
        pdf.set_text_color(200, 0, 0)
        pdf.cell(0, 10, "ACTION REQUIRED", 0, 1, 'C')

    # Output
    output_path = "audit_report.pdf"
    pdf.output(output_path)
    return output_path
