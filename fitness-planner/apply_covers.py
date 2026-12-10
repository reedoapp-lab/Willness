"""Replace page 1 of each printable PDF with its cover from assets/covers/.

Run after build_fitness.py. Uses poppler's pdfseparate and pdfunite.
"""
import glob
import os
import subprocess
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
COVERS = {
    "Willness-Fit-Planner-2027-Vegetarian-GREEN.pdf": "vegetarian-cover.pdf",
    "Willness-Fit-Planner-2027-Vegan-ORANGE.pdf": "vegan-cover.pdf",
    "Willness-Fit-Planner-2027-Meat-Lovers-RED.pdf": "meat-cover.pdf",
}


def apply(pdf_path, cover_path):
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdfseparate", "-f", "2", "-l", "9999", pdf_path, os.path.join(tmp, "p-%d.pdf")],
                       check=False, capture_output=True)
        inner = sorted(glob.glob(os.path.join(tmp, "p-*.pdf")),
                       key=lambda p: int(os.path.basename(p)[2:-4]))
        out = os.path.join(tmp, "out.pdf")
        subprocess.run(["pdfunite", cover_path, *inner, out], check=True)
        os.replace(out, pdf_path)


if __name__ == "__main__":
    for pdf, cover in COVERS.items():
        apply(os.path.join(HERE, pdf), os.path.join(HERE, "assets", "covers", cover))
        print("Applied cover to", pdf)
