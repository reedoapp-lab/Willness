"""Build a fixed-layout EPUB 3 for each printable PDF.

Each page is rendered to JPEG at 120 dpi and placed in its own EPUB page,
so the layout matches the PDF on e-readers. Run: python3 build_epub.py
Needs poppler (pdftoppm) and Pillow.
"""
import glob
import os
import shutil
import subprocess
import tempfile
import zipfile
from xml.sax.saxutils import escape

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "epub")
DPI = 120
BOOKS = [
    ("Willness-Fit-Planner-2027-Vegetarian-GREEN.pdf", "Willness Fit Planner 2027 - Vegetarian Edition", "vegetarian"),
    ("Willness-Fit-Planner-2027-Vegan-ORANGE.pdf", "Willness Fit Planner 2027 - Vegan Edition", "vegan"),
    ("Willness-Fit-Planner-2027-Meat-Lovers-RED.pdf", "Willness Fit Planner 2027 - Meat Lovers Edition", "meat-lovers"),
]


def container_xml():
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<container version="1.0" '
            'xmlns="urn:oasis:names:tc:opendocument:xmlns:container">'
            '<rootfiles><rootfile full-path="OEBPS/content.opf" '
            'media-type="application/oebps-package+xml"/></rootfiles></container>')


def page_xhtml(n, w, h):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xml:lang="en">
<head><meta charset="utf-8"/><title>Page {n}</title>
<meta name="viewport" content="width={w}, height={h}"/>
<style>html,body{{margin:0;padding:0}}img{{display:block;width:100%;height:100%}}</style></head>
<body><img src="../images/p{n:03d}.jpg" alt="Page {n}"/></body></html>"""


def build(pdf_name, title, slug):
    src = os.path.join(HERE, pdf_name)
    os.makedirs(OUT, exist_ok=True)
    target = os.path.join(OUT, f"Willness-Fit-Planner-2027-{slug}.epub")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["pdftoppm", "-jpeg", "-jpegopt", "quality=85", "-r", str(DPI), src,
                        os.path.join(tmp, "p")], check=True)
        pages = sorted(glob.glob(os.path.join(tmp, "p-*.jpg")))
        w, h = Image.open(pages[0]).size
        n_pages = len(pages)
        root = os.path.join(tmp, "book")
        oebps = os.path.join(root, "OEBPS")
        os.makedirs(os.path.join(oebps, "images"))
        os.makedirs(os.path.join(oebps, "text"))
        os.makedirs(os.path.join(root, "META-INF"))
        for i, p in enumerate(pages, 1):
            shutil.copy(p, os.path.join(oebps, "images", f"p{i:03d}.jpg"))
            with open(os.path.join(oebps, "text", f"p{i:03d}.xhtml"), "w", encoding="utf-8") as fh:
                fh.write(page_xhtml(i, w, h))
        manifest = ['<item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>',
                    '<item id="cover-img" href="images/p001.jpg" media-type="image/jpeg" properties="cover-image"/>']
        spine = []
        for i in range(1, n_pages + 1):
            manifest.append(f'<item id="pg{i}" href="text/p{i:03d}.xhtml" media-type="application/xhtml+xml"/>')
            manifest.append(f'<item id="img{i}" href="images/p{i:03d}.jpg" media-type="image/jpeg"/>') if i > 1 else None
            spine.append(f'<itemref idref="pg{i}" properties="rendition:page-spread-center"/>')
        opf = f"""<?xml version="1.0" encoding="UTF-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">urn:willness:fit-planner-2027:{slug}</dc:identifier>
<dc:title>{escape(title)}</dc:title><dc:language>en</dc:language><dc:creator>Willness</dc:creator>
<meta property="dcterms:modified">2026-12-10T00:00:00Z</meta>
<meta property="rendition:layout">pre-paginated</meta>
<meta property="rendition:orientation">portrait</meta>
<meta property="rendition:spread">none</meta>
</metadata>
<manifest>
{chr(10).join(m for m in manifest if m)}
</manifest>
<spine>
{chr(10).join(spine)}
</spine>
</package>"""
        with open(os.path.join(oebps, "content.opf"), "w", encoding="utf-8") as fh:
            fh.write(opf)
        nav = f"""<?xml version="1.0" encoding="UTF-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><meta charset="utf-8"/><title>Contents</title></head>
<body><nav epub:type="toc"><ol><li><a href="text/p001.xhtml">{escape(title)}</a></li></ol></nav></body></html>"""
        with open(os.path.join(oebps, "nav.xhtml"), "w", encoding="utf-8") as fh:
            fh.write(nav)
        with open(os.path.join(root, "META-INF", "container.xml"), "w", encoding="utf-8") as fh:
            fh.write(container_xml())
        with open(os.path.join(root, "mimetype"), "w", encoding="ascii") as fh:
            fh.write("application/epub+zip")
        if os.path.exists(target):
            os.remove(target)
        with zipfile.ZipFile(target, "w") as zf:
            zf.write(os.path.join(root, "mimetype"), "mimetype", compress_type=zipfile.ZIP_STORED)
            for base, _, files in os.walk(root):
                for f in files:
                    full = os.path.join(base, f)
                    arc = os.path.relpath(full, root)
                    if arc == "mimetype":
                        continue
                    zf.write(full, arc, compress_type=zipfile.ZIP_DEFLATED)
    print("Wrote", target, f"({n_pages} pages)")


if __name__ == "__main__":
    for pdf, title, slug in BOOKS:
        build(pdf, title, slug)
