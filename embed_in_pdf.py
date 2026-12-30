"""
embed_in_pdf.py
===============
Creates a honey-token PDF by:
1. Generating an HTML file with an invisible tracking pixel
2. Converting it to PDF using either pdfkit (wkhtmltopdf) or fpdf2

Usage:
    python embed_in_pdf.py --token-url "http://127.0.0.1:5000/track/<id>/pixel.png" --output secret.pdf

Requirements:
    pip install fpdf2
    (Optional for HTML method: pip install pdfkit + install wkhtmltopdf)
"""

import argparse
import os
import sys


def create_pdf_with_pixel_fpdf(tracking_url: str, output_path: str, doc_title: str = "Confidential Report"):
    """
    Creates a PDF with an invisible 1px image reference using fpdf2.
    Note: fpdf2 doesn't load external URLs at render time, so the pixel is
    triggered via a JavaScript launch action — use the HTML method for full tracking.
    """
    try:
        from fpdf import FPDF
    except ImportError:
        print("[ERROR] fpdf2 not installed. Run: pip install fpdf2")
        sys.exit(1)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 24)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 20, doc_title, ln=True, align="C")

    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(80, 80, 80)
    pdf.multi_cell(0, 8,
        "This document is strictly confidential. It contains sensitive "
        "organizational data intended only for authorized personnel.\n\n"
        "Unauthorized access, copying, or distribution is prohibited and "
        "may result in legal action."
    )

    pdf.ln(10)
    pdf.set_font("Helvetica", "B", 14)
    pdf.set_text_color(30, 30, 30)
    pdf.cell(0, 10, "Executive Summary", ln=True)
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(80, 80, 80)
    pdf.multi_cell(0, 8,
        "Q4 revenue exceeded projections by 14.2%. The following pages detail "
        "department-wise performance, risk analysis, and forward projections for FY2025."
    )

    # Embed tracking URL via JavaScript (opens the URL when PDF is opened)
    # This works in Adobe Reader and most PDF viewers that support JS
    js_code = f'app.launchURL("{tracking_url}", true);'
    pdf.add_page()  # JavaScript on a hidden/minimal page
    pdf.set_open_action("JavaScript", js_code)

    pdf.output(output_path)
    print(f"[✓] Honey-token PDF created: {output_path}")
    print(f"    Tracking URL: {tracking_url}")
    print()
    print("    NOTE: The tracking URL is embedded as a JavaScript action.")
    print("    It triggers when the PDF is opened in a viewer that supports JS (e.g., Adobe Reader).")
    print("    For broader compatibility, use the HTML → PDF method below.")


def create_html_and_convert(tracking_url: str, output_path: str, doc_title: str = "Confidential Report"):
    """
    Creates an HTML file with an invisible tracking pixel and converts it to PDF.
    Requires wkhtmltopdf installed on the system.
    """
    html_path = output_path.replace(".pdf", "_temp.html")

    html = f"""<!DOCTYPE html>
<html>
<head><title>{doc_title}</title></head>
<body style="font-family: Arial, sans-serif; padding: 40px; color: #222;">
  <!-- TRACKING PIXEL (invisible) -->
  <img src="{tracking_url}" width="1" height="1" style="position:absolute; opacity:0;" />

  <h1 style="color:#1a1a2e;">{doc_title}</h1>
  <p style="color:#555;">
    This document is strictly confidential. Unauthorized access is prohibited.
  </p>
  <h2>Executive Summary</h2>
  <p>Q4 revenue exceeded projections by 14.2%. Department-wise analysis follows...</p>
  <h2>Financial Highlights</h2>
  <ul>
    <li>Total Revenue: $4.2M (+14.2% YoY)</li>
    <li>Operating Expenses: $1.8M (-3.1% YoY)</li>
    <li>Net Profit Margin: 22.4%</li>
  </ul>
</body>
</html>"""

    with open(html_path, "w") as f:
        f.write(html)

    print(f"[✓] HTML with tracking pixel saved: {html_path}")

    # Try converting with wkhtmltopdf
    cmd = f'wkhtmltopdf --enable-local-file-access "{html_path}" "{output_path}"'
    result = os.system(cmd)
    if result == 0:
        os.remove(html_path)
        print(f"[✓] PDF generated: {output_path}")
    else:
        print(f"[!] wkhtmltopdf not found or failed. HTML saved at: {html_path}")
        print("    Install wkhtmltopdf from https://wkhtmltopdf.org/downloads.html")
        print("    Or use the HTML file directly and print-to-PDF in a browser.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Create a honey-token PDF document.")
    parser.add_argument("--token-url", required=True, help="Tracking pixel URL from Flask server")
    parser.add_argument("--output", default="honey_document.pdf", help="Output PDF path")
    parser.add_argument("--title", default="Confidential Report", help="Document title")
    parser.add_argument("--method", choices=["fpdf", "html"], default="fpdf",
                        help="Method to create PDF: 'fpdf' (JS-based) or 'html' (pixel-based, needs wkhtmltopdf)")
    args = parser.parse_args()

    if args.method == "html":
        create_html_and_convert(args.token_url, args.output, args.title)
    else:
        create_pdf_with_pixel_fpdf(args.token_url, args.output, args.title)
