"""Replace page 1 of each printable PDF with its cover from assets/covers/.

Run after build_fitness.py. Needs pypdf (pip install pypdf).
Only page 1 is swapped; the other pages are copied as they are.
"""
import os
from pypdf import PdfReader, PdfWriter

HERE = os.path.dirname(os.path.abspath(__file__))
COVERS = {
    "Willness-Fit-Planner-2027-Vegetarian-GREEN.pdf": "vegetarian-cover.pdf",
    "Willness-Fit-Planner-2027-Vegan-ORANGE.pdf": "vegan-cover.pdf",
    "Willness-Fit-Planner-2027-Meat-Lovers-RED.pdf": "meat-cover.pdf",
}


def apply(pdf_path, cover_path):
    planner = PdfReader(pdf_path)
    cover = PdfReader(cover_path).pages[0]
    writer = PdfWriter(clone_from=planner)
    writer.insert_page(cover, 0)  # new cover in front
    writer.remove_page(1)         # drop the old first page; the rest stays as it was
    tmp = pdf_path + ".tmp"
    with open(tmp, "wb") as fh:
        writer.write(fh)
    os.replace(tmp, pdf_path)


if __name__ == "__main__":
    for pdf, cover in COVERS.items():
        apply(os.path.join(HERE, pdf), os.path.join(HERE, "assets", "covers", cover))
        print("Applied cover to", pdf)
