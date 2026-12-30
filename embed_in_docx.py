"""
embed_in_docx.py
================
Embeds a 1×1 invisible tracking pixel (external image reference) into a
Word document (.docx) so that when the file is opened, the tracking URL
is silently fetched — triggering the honey-token alert.

Usage:
    python embed_in_docx.py --file secret_report.docx --token-url "http://127.0.0.1:5000/track/<token_id>/pixel.png"

Requirements:
    pip install python-docx requests
"""

import argparse
import os
import sys
from docx import Document
from docx.shared import Pt, Emu
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import zipfile
import shutil
import uuid


def embed_tracking_pixel_in_docx(input_path: str, tracking_url: str, output_path: str = None):
    """
    Embed an invisible external image reference (tracking pixel) into a .docx file.
    When Word opens the file and auto-loads remote content, the URL is fetched.
    """
    if not os.path.exists(input_path):
        print(f"[ERROR] File not found: {input_path}")
        sys.exit(1)

    if output_path is None:
        base, ext = os.path.splitext(input_path)
        output_path = f"{base}_tracked{ext}"

    # Load the document
    doc = Document(input_path)

    # ── Method: Add a hidden paragraph with an external image hyperlink ──
    # This uses Word's external image relationship to load the tracking URL
    paragraph = doc.add_paragraph()
    run = paragraph.add_run()

    # Make the paragraph hidden (font size 1pt, white text)
    run.font.size = Pt(1)
    run.font.color.rgb = None  # transparent

    # Add a field instruction that loads the remote image
    # (Works similarly to a mail merge field for external images)
    fld_char_begin = OxmlElement('w:fldChar')
    fld_char_begin.set(qn('w:fldCharType'), 'begin')

    instr_text = OxmlElement('w:instrText')
    instr_text.text = f' INCLUDEPICTURE "{tracking_url}" \\* MERGEFORMAT \\d '

    fld_char_end = OxmlElement('w:fldChar')
    fld_char_end.set(qn('w:fldCharType'), 'end')

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)

    doc.save(output_path)

    print(f"[✓] Honey-Token embedded successfully!")
    print(f"    Input : {input_path}")
    print(f"    Output: {output_path}")
    print(f"    Token : {tracking_url}")
    print()
    print("    When this document is opened with Word (remote content enabled),")
    print("    the tracking server will log the opener's IP and device info.")


def create_sample_docx(output_path: str, tracking_url: str):
    """Create a sample honey-token document from scratch."""
    doc = Document()

    # Add decoy content
    doc.add_heading('Confidential — Q4 Financial Report', 0)
    doc.add_paragraph(
        'This document contains sensitive financial information for internal use only. '
        'Unauthorized distribution is strictly prohibited.'
    )
    doc.add_heading('Summary', level=1)
    doc.add_paragraph('Revenue for Q4 exceeded projections by 12%. Full analysis follows...')

    # Embed invisible tracking pixel
    p = doc.add_paragraph()
    run = p.add_run()
    run.font.size = Pt(1)

    fld_char_begin = OxmlElement('w:fldChar')
    fld_char_begin.set(qn('w:fldCharType'), 'begin')
    instr_text = OxmlElement('w:instrText')
    instr_text.text = f' INCLUDEPICTURE "{tracking_url}" \\* MERGEFORMAT \\d '
    fld_char_end = OxmlElement('w:fldChar')
    fld_char_end.set(qn('w:fldCharType'), 'end')

    run._r.append(fld_char_begin)
    run._r.append(instr_text)
    run._r.append(fld_char_end)

    doc.save(output_path)
    print(f"[✓] Sample honey-token document created: {output_path}")
    print(f"    Tracking URL embedded: {tracking_url}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Embed a honey-token tracking pixel into a Word document.")
    parser.add_argument("--file", help="Path to existing .docx file to embed token into")
    parser.add_argument("--token-url", required=True, help="The tracking pixel URL from the Flask server")
    parser.add_argument("--output", help="Output file path (default: <filename>_tracked.docx)")
    parser.add_argument("--create-sample", action="store_true", help="Create a sample decoy document")
    args = parser.parse_args()

    if args.create_sample:
        out = args.output or "honey_document.docx"
        create_sample_docx(out, args.token_url)
    elif args.file:
        embed_tracking_pixel_in_docx(args.file, args.token_url, args.output)
    else:
        print("Use --file <path> to embed into existing doc, or --create-sample to create a new honey document.")
        parser.print_help()
