"""
generate_pdf.py — Converts HTML slide files in reports/{timestamp}/
into a landscape PDF using Playwright (headless Chromium) screenshots.

Usage:
    python generate_pdf.py <slides_dir> <output_pdf>

    slides_dir: folder containing slide_001.html, slide_002.html ...
    output_pdf: output PDF path

Example:
    python generate_pdf.py ../reports/20260514_120000 ../reports/20260514_120000/AWS_Solution_Proposal.pdf
"""

import os
import sys
import glob
import io
from playwright.sync_api import sync_playwright
from PIL import Image


SLIDE_WIDTH = 1920
SLIDE_HEIGHT = 1080


def collect_slide_files(slides_dir: str) -> list[str]:
    """Collect slide_*.html files in the folder, sorted by filename."""
    pattern = os.path.join(slides_dir, "slide_*.html")
    files = sorted(glob.glob(pattern))
    if not files:
        print(f"[Error] No slide_*.html files found in {slides_dir}")
        sys.exit(1)
    return files


def slides_to_pdf(slide_files: list[str], output_pdf: str):
    """
    Use Playwright headless Chromium to screenshot each HTML slide,
    then merge into a single PDF with Pillow.
    """
    images: list[Image.Image] = []

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": SLIDE_WIDTH, "height": SLIDE_HEIGHT})

        for i, html_path in enumerate(slide_files):
            abs_path = os.path.abspath(html_path)
            file_url = f"file://{abs_path}"
            page.goto(file_url, wait_until="networkidle")
            png_bytes = page.screenshot(type="png")
            img = Image.open(io.BytesIO(png_bytes)).convert("RGB")
            images.append(img)
            print(f"  [Captured] slide {i+1}/{len(slide_files)}: {os.path.basename(html_path)}")

        browser.close()

    if not images:
        print("[Error] No slides were captured successfully")
        sys.exit(1)

    os.makedirs(os.path.dirname(output_pdf), exist_ok=True)
    images[0].save(output_pdf, save_all=True, append_images=images[1:])
    print(f"[Success] PDF report generated at: {output_pdf} ({len(images)} slides)")


if __name__ == "__main__":
    import datetime

    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_root = os.path.dirname(script_dir)
    # Resolve workspace root: workspace/skills/iEMS_product_offering/scripts -> workspace/
    workspace_root = os.path.dirname(os.path.dirname(skill_root))

    if len(sys.argv) >= 3:
        slides_dir = sys.argv[1]
        output_pdf = sys.argv[2]
    else:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        # Output to workspace/reports/ (persisted and accessible by OpenClaw gateway)
        slides_dir = os.path.join(workspace_root, "reports", timestamp)
        output_pdf = os.path.join(slides_dir, f"AWS_Solution_Proposal_{timestamp}.pdf")

    slide_files = collect_slide_files(slides_dir)
    print(f"[Info] Found {len(slide_files)} slide files, starting capture...")
    slides_to_pdf(slide_files, output_pdf)
