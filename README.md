# gsc-of8572-swatches

**Open, portable geological map swatches converted from the Geological Survey
of Canada's *Cartographic symbol standard for geological map production*
(Open File 8572, v1.0, 2020).**

The GSC standard ships as an ESRI-proprietary bundle (a legacy Access/Jet
`.style` database plus symbol fonts) that is only directly usable inside
ArcGIS. This repository re-expresses the **surficial / Quaternary area-fill
symbology** — till, glaciofluvial, glaciolacustrine, glaciomarine, marine,
lacustrine, alluvial, colluvial, eolian, organic, glacier ice, weathered
bedrock, volcanic — as plain **SVG tiles**, a **metadata table**, and a
**QGIS style bundle**, so it can be reused in QGIS, GRASS GIS, Illustrator/
Inkscape, and stratigraphic-column tooling from a single consistent source.

> Surficial symbology is complete (this was the immediate need). Bedrock and
> marine point/line symbology are a documented stretch goal (see below).

## What's here

| Path | Contents |
|------|----------|
| `svg/surficial/<code>.svg` | one swatch tile per GSC surficial code (e.g. `Tb.svg`, `GF.svg`, `Isn.svg`) |
| `metadata/surficial_symbols.csv` / `.json` | code → description → category → colour → GSC reference number → variant links |
| `qgis/gsc_of8572_surficial.xml` | QGIS Style Manager bundle (import via Settings → Style Manager → Import) |
| `scripts/fetch_source.py` | retrieve the Crown-copyright source package from GEOSCAN |
| `scripts/extract_surficial.py` | regenerate all swatches + metadata + QGIS bundle from the source PDF |

Most surficial materials are **solid-colour coded** in the GSC standard, so
their tiles are clean, editable colour squares carrying the exact standard
colour. A few (glacier ice / snowpack) are **textured**; those tiles are
faithful vector crops of the original pattern.

## How the conversion works (and why it needs no ArcGIS)

The `.style` database stores symbols as opaque serialized ESRI objects, so it
is *not* used. Instead the pipeline reads the package's **vector** style-chart
PDF with poppler:

1. `pdftotext -bbox` → every GSC code, description, and reference number, with
   coordinates.
2. `pdftocairo -svg` → the vector geometry; each material's swatch is a filled
   rectangle whose colour is read directly.
3. Textured swatches are cropped from the PDF (Ghostscript) and converted to
   faithful vector SVG tiles.

Dependencies: `poppler-utils` (`pdftotext`, `pdftocairo`) and `ghostscript` —
both standard, open, and already present on most GIS workstations. No Python
packages beyond the standard library; no ArcGIS/ArcPy.

## Regenerating from source

```bash
python3 scripts/fetch_source.py       # downloads gid_327025.zip into source/
python3 scripts/extract_surficial.py  # writes svg/, metadata/, qgis/
```

`source/` is git-ignored: the upstream package, the `.style` DB, and the GSC
fonts are Crown-copyright originals that are **not redistributed here** — only
the derived open swatches are.

## Coverage and deferred work

- **Done:** all surficial area-fill materials (the `3.01.*` GSC branch), with
  colour, description, category, reference number, and `*1`/`*2` sub-variant
  linkages recorded in the metadata.
- **Deferred (stretch):** bedrock area symbology (`BedrockStyleChart.pdf`);
  surficial *point* and *line* symbols (meltwater channels, contacts, striae,
  etc.), which are font-glyph based and better handled as a marker set;
  faithful *tileable* reconstruction of the textured fills as parametric SVG
  patterns rather than cropped samples.

## Licence

Dual, by design — see `ATTRIBUTION.md` for the full reasoning:

- **Swatch products** (`svg/`, `metadata/`, `qgis/`): **CC-BY-4.0**, carrying
  the required Open Government Licence – Canada attribution to GSC OF 8572
  (`LICENSE-swatches.md`, `LICENSES/CC-BY-4.0.txt`).
- **Code** (`scripts/`): **MIT** (`LICENSE`).

The source symbol *data* is licensed by NRCan under the Open Government Licence
– Canada, which permits adaptation and redistribution with attribution and is
interoperable with CC-BY-4.0.

## Acknowledgement

Contains information licensed under the Open Government Licence – Canada.
Adapted from Geological Survey of Canada, Open File 8572, "Cartographic symbol
standard for geological map production," v1.0, 2020,
<https://doi.org/10.4095/327025>. NRCan does not endorse this reproduction.
