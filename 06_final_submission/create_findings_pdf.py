"""Render the short Markdown findings source as one readable A4 PDF.

Inputs: the editable findings Markdown beside this script.
Outputs: one A4 PDF; layout assertions prevent text clipping.
"""

from pathlib import Path
from textwrap import wrap

import matplotlib
# 1. Load the shared inputs; run Python scripts from the repository root.
matplotlib.use("Agg")
import matplotlib.pyplot as plt


folder = Path(__file__).resolve().parent
source = folder / "01_findings_summary.md"
figure = plt.figure(figsize=(8.2677, 11.6929))  # A4, in inches.
y = 0.945
artists = []
for paragraph in source.read_text().strip().split("\n\n"):
    if paragraph.startswith("# "):
        text, size, weight, width = paragraph[2:], 17, "bold", 58
    elif paragraph.startswith("## "):
        text, size, weight, width = paragraph[3:], 11.2, "bold", 90
    else:
        text, size, weight, width = paragraph.replace("\n", " "), 9.8, "normal", 99
    lines = wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
    artists.append(figure.text(0.075, y, "\n".join(lines), fontsize=size, weight=weight,
                               va="top", linespacing=1.2, family="DejaVu Sans"))
    y -= len(lines) * size * 1.2 / (11.6929 * 72) + 0.009
# 2. Validate the original IDs and inputs before calculating measures.
assert y > 0.065, "Content exceeds one A4 page: shorten the Markdown before exporting."
figure.text(0.075, 0.035, "Internal sensitivity + retrospective EPC comparison | 6 December 2026", fontsize=8, color="#475569")
# Check actual rendered bounds as well as the estimated line count.
figure.canvas.draw()
renderer = figure.canvas.get_renderer()
for artist in artists:
    box = artist.get_window_extent(renderer).transformed(figure.transFigure.inverted())
    assert box.x1 < 0.965 and box.y0 > 0.065, "Text would overflow the A4 layout."
output = folder / "01_findings_summary.pdf"
figure.savefig(output, format="pdf", metadata={"Title": "Rushcliffe: housing suitability screening", "Author": "Rushcliffe assessment"})
plt.close(figure)
print(f"Saved one A4 page: {output} ({output.stat().st_size / 1000:.0f} KB)")
