#!/usr/bin/env python3
"""Extract the GSC Open File 8572 *surficial* area-fill swatches to open formats.

Strategy (no proprietary tooling, no ArcGIS):
  * ``SurficialStyleChart.pdf`` is 100% vector. We render it two ways with
    poppler: ``pdftotext -bbox`` for every code/description with coordinates,
    and ``pdftocairo -svg`` for the vector geometry.
  * Each surficial material is a swatch = a filled rectangle in the left column
    (x ~= 75.7 pt, 43.8 x 19.2 pt) carrying the material colour, with the GSC
    code drawn on top and the description to its right.
  * Most materials are solid-colour coded; we read the exact fill colour and
    emit a clean, editable square SVG tile plus a metadata row.
  * A couple (glacier ice / snowpack) are white-based with a fine vector
    *texture* rendered as a transform-placed clipped pattern. Those cannot be
    reconstructed by coordinate filtering, so we crop that swatch region from
    the PDF (Ghostscript) and convert the crop to a faithful vector SVG tile.
  * ``*1`` sub-variant codes (e.g. Th1, Tb1) share their parent's area colour
    and are recorded in the metadata as variants rather than duplicated.

Outputs:
  svg/surficial/<code>.svg              one tile per symbol
  metadata/surficial_symbols.csv/.json  code -> desc -> category -> colour -> ref
  qgis/gsc_of8572_surficial.xml         QGIS Style Manager bundle

Source: Geological Survey of Canada, Open File 8572, v1.0, 2020.
https://doi.org/10.4095/327025  (data licensed under the Open Government
Licence - Canada; see ATTRIBUTION.md).
"""
import csv
import html
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "source", "SurficialStyleChart.pdf")
SVG_DIR = os.path.join(ROOT, "svg", "surficial")
META_DIR = os.path.join(ROOT, "metadata")
QGIS_DIR = os.path.join(ROOT, "qgis")
WORK = os.path.join(ROOT, "source", "_work")

PAGE_H = 3024.0  # pt; from the SVG viewBox (0 0 1944 3024)

# GSC surficial taxonomy branch (3.01.<branch>.*) -> material category.
CATEGORY = {
    "01": "Colluvial and mass-wasting", "02": "Organic", "03": "Eolian",
    "04": "Alluvial", "05": "Lacustrine", "06": "Marine", "07": "Glaciofluvial",
    "08": "Glaciolacustrine", "09": "Glaciomarine", "10": "Till",
    "11": "Weathered bedrock or regolith", "12": "Undifferentiated",
    "13": "Bedrock", "14": "Anthropogenic", "15": "Glacier ice or snowpack",
    "16": "Volcanic",
}


def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def bbox(d):
    n = list(map(float, re.findall(r"-?\d+\.?\d*", d)))
    xs, ys = n[0::2], n[1::2]
    return min(xs), min(ys), max(xs), max(ys)


def parse_words(bbox_html):
    return [(float(a), float(b), float(c), float(d), html.unescape(w))
            for a, b, c, d, w in re.findall(
                r'<word xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" '
                r'yMax="([\d.]+)">(.*?)</word>', bbox_html)]


def parse_swatches(svg):
    """Left-column filled base rectangles: (x0,y0,x1,y1,(r,g,b))."""
    out = []
    for r, g, b, d in re.findall(
            r'<path style="[^"]*?fill:rgb\(([\d.]+)%,([\d.]+)%,([\d.]+)%\)'
            r'[^"]*?"\s+d="([^"]+)"', svg):
        x0, y0, x1, y1 = bbox(d)
        if 73 <= x0 <= 80 and 40 <= (x1 - x0) <= 48 and 17 <= (y1 - y0) <= 22:
            out.append((x0, y0, x1, y1,
                        (round(float(r) * 2.55), round(float(g) * 2.55),
                         round(float(b) * 2.55))))
    return out


def crop_pattern_svg(x0, y0, x1, y1, out_svg):
    """Crop a label-free vertical strip of a textured swatch to a vector SVG.

    The GSC code is drawn centred on the swatch (x >~ 91 pt), so the left strip
    (x0 .. ~91) is pure texture. We crop that strip from the PDF via Ghostscript
    (PDF space is bottom-left origin) and convert it to SVG with pdftocairo.
    """
    os.makedirs(WORK, exist_ok=True)
    strip_x1 = min(x1, x0 + 15.0)  # left ~15 pt = texture only
    pdf_box = [x0, PAGE_H - y1, strip_x1, PAGE_H - y0]  # ll.x ll.y ur.x ur.y
    cropped = os.path.join(WORK, "crop.pdf")
    run(["gs", "-q", "-o", cropped, "-sDEVICE=pdfwrite",
         "-dFirstPage=1", "-dLastPage=1",
         "-c", "[/CropBox [%f %f %f %f] /PAGES pdfmark" % tuple(pdf_box),
         "-f", SRC])
    run(["pdftocairo", "-svg", cropped, out_svg])


SWATCH_TMPL = (
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<svg xmlns="http://www.w3.org/2000/svg" width="100" height="100" '
    'viewBox="0 0 100 100">\n'
    '  <title>GSC OF 8572 surficial: {code} - {desc}</title>\n'
    '  <rect width="100" height="100" fill="{color}"/>\n'
    '</svg>\n'
)


def main():
    for d in (SVG_DIR, META_DIR, QGIS_DIR):
        os.makedirs(d, exist_ok=True)
    if not os.path.exists(SRC):
        raise SystemExit("Missing source/SurficialStyleChart.pdf - run "
                         "scripts/fetch_source.py first.")

    os.makedirs(WORK, exist_ok=True)
    bbox_html_path = os.path.join(WORK, "surf_bbox.html")
    svg_path = os.path.join(WORK, "surf.svg")
    run(["pdftotext", "-bbox", SRC, bbox_html_path])
    run(["pdftocairo", "-svg", SRC, svg_path])
    words = parse_words(open(bbox_html_path, encoding="utf-8").read())
    swatches = parse_swatches(open(svg_path, encoding="utf-8").read())

    codes = [w for w in words if 80 <= w[0] <= 140 and w[1] > 240
             and re.fullmatch(r"[A-Za-z][A-Za-z0-9]{0,3}", w[4])]

    rows, seen = [], {}
    for c in codes:
        xc, yc = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
        cover = [s for s in swatches
                 if s[0] - 2 <= xc <= s[2] + 2 and s[1] - 3 <= yc <= s[3] + 3]
        # Text in the left area-fill column only (x < 500; column 2 starts ~518).
        # A swatch row can carry two baselines: the material description (holds
        # the "(3.xx...)" ref) and a variant note (e.g. "Tb1 - carbonate..").
        near = [w for w in words if 118 <= w[0] <= 500
                and abs((w[1] + w[3]) / 2 - yc) < 11]
        baselines = {}
        for w in near:
            baselines.setdefault(round(w[1] / 4) * 4, []).append(w)
        desc_line, note_line = [], []
        for _, ws in sorted(baselines.items()):
            ws.sort(key=lambda w: w[0])
            (desc_line if any(re.search(r"\(\d[\d.]+\)", w[4]) for w in ws)
             else note_line).extend(ws)
        if not desc_line and baselines:  # no ref on any line; take the longest
            desc_line = max(baselines.values(), key=lambda ws: sum(len(w[4]) for w in ws))
            desc_line.sort(key=lambda w: w[0])
        txt = " ".join(w[4] for w in desc_line)
        m = re.search(r"\((\d[\d.]+)\)", txt)
        ref = m.group(1) if m else ""
        desc = re.sub(r"\s*\([\d.]+\)", "", txt).strip()
        variant_note = " ".join(w[4] for w in sorted(note_line, key=lambda w: w[0])).strip()
        branch = ref.split(".")[2] if ref.count(".") >= 2 else ""
        code = c[4]
        variant_of = re.sub(r"\d+$", "", code) if re.search(r"\d$", code) else ""

        if not cover:
            # sub-variant sharing a parent swatch; record, resolve colour later
            if code not in seen:
                rows.append(dict(code=code, ref=ref, category=CATEGORY.get(branch, ""),
                                 description=desc, color="", patterned=False,
                                 variant_of=variant_of, variant_note=variant_note,
                                 has_swatch=False))
                seen[code] = rows[-1]
            continue

        s = cover[0]
        col = "#%02x%02x%02x" % s[4]
        # white base => textured (glacier ice / snowpack)
        patterned = all(v > 245 for v in s[4])
        if code in seen:
            continue
        row = dict(code=code, ref=ref, category=CATEGORY.get(branch, ""),
                   description=desc, color=col, patterned=patterned,
                   variant_of=variant_of, variant_note=variant_note, has_swatch=True,
                   _box=(s[0], s[1], s[2], s[3]))
        rows.append(row)
        seen[code] = row

    # resolve variant colours from parents
    for r in rows:
        if not r["color"] and r["variant_of"] in seen:
            p = seen[r["variant_of"]]
            r["color"] = p["color"]
            r["patterned"] = p["patterned"]
            if not r["category"]:
                r["category"] = p["category"]

    # emit SVG tiles
    n_solid = n_pat = 0
    for r in rows:
        code = r["code"]
        out = os.path.join(SVG_DIR, code + ".svg")
        if r["patterned"] and r.get("_box"):
            crop_pattern_svg(*r["_box"], out)
            n_pat += 1
        else:
            with open(out, "w") as f:
                f.write(SWATCH_TMPL.format(
                    code=code, desc=r["description"] or code,
                    color=r["color"] or "#ffffff"))
            n_solid += 1

    for r in rows:
        r.pop("_box", None)

    with open(os.path.join(META_DIR, "surficial_symbols.json"), "w") as f:
        json.dump(rows, f, indent=1)
    fields = ["code", "ref", "category", "description", "color",
              "patterned", "variant_of", "variant_note", "has_swatch"]
    with open(os.path.join(META_DIR, "surficial_symbols.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: r[k] for k in fields})

    write_qgis(rows)
    print(f"symbols: {len(rows)}  solid tiles: {n_solid}  textured tiles: {n_pat}")
    print(f"  -> {SVG_DIR}")
    print(f"  -> {META_DIR}/surficial_symbols.[csv,json]")
    print(f"  -> {QGIS_DIR}/gsc_of8572_surficial.xml")


def write_qgis(rows):
    """Minimal QGIS Style Manager bundle: solid fills + SVG fills for textures."""
    parts = ['<!DOCTYPE qgis_style>', '<qgis_style version="2">', '  <symbols>']
    for r in rows:
        name = f"GSC {r['code']} - {r['description']}"
        if r["patterned"]:
            svgp = f"svg/surficial/{r['code']}.svg"
            layer = ('      <layer class="SVGFill">\n'
                     f'        <Option type="Map">\n'
                     f'          <Option name="svgFile" type="QString" value="{svgp}"/>\n'
                     '          <Option name="patternWidth" type="QString" value="10"/>\n'
                     '        </Option>\n      </layer>\n')
        else:
            col = r["color"] or "#ffffff"
            rgb = ",".join(str(int(col[i:i + 2], 16)) for i in (1, 3, 5))
            layer = ('      <layer class="SimpleFill">\n'
                     '        <Option type="Map">\n'
                     f'          <Option name="color" type="QString" value="{rgb},255"/>\n'
                     '          <Option name="style" type="QString" value="solid"/>\n'
                     '          <Option name="outline_style" type="QString" value="no"/>\n'
                     '        </Option>\n      </layer>\n')
        parts.append(f'    <symbol type="fill" name="{html.escape(name)}" alpha="1">\n'
                     f'{layer}    </symbol>')
    parts += ['  </symbols>', '</qgis_style>', '']
    with open(os.path.join(QGIS_DIR, "gsc_of8572_surficial.xml"), "w") as f:
        f.write("\n".join(parts))


if __name__ == "__main__":
    sys.exit(main())
