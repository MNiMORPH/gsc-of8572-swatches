# Handoff: Build an open, reusable swatch library from GSC Open File 8572

## Objective

Convert the Geological Survey of Canada's *Cartographic symbol standard for
geological map production* (Open File 8572, v1.0, 2020) from its native
ESRI-proprietary distribution into an open, portable pattern/symbol library —
prioritizing the **surficial/Quaternary symbology** (till, glaciofluvial,
glaciolacustrine, eolian, organic, etc.), with bedrock and marine symbology as
a stretch goal.

End use: styling GRASS/QGIS/Illustrator map products and stratigraphic
columns for Quaternary/glacial geomorphology work, as a single consistent
source rather than mixing FGDC + BGS + ad hoc fills.

## Why this doesn't already exist

Checked before starting this build (July 2026):
- USGS NGMDB/GeMS hosts an ArcGIS style (`GSC_FGDC_GeologicMapSymbols`)
  bundling FGDC symbols with a **2010-vintage** GSC symbol set — this
  predates OF 8572 (2020) and is a different, older standard. Worth a look
  for structural precedent (how they paired FGDC + GSC codes), but it is not
  a substitute and is ArcGIS-only.
- `gsymblib` (github.com/afrigeri/geologic-symbols-qgis) is a QGIS symbol
  library explicitly designed to support multiple source standards, but only
  FGDC is implemented so far. Could be a good target format / potential
  upstream contribution once this conversion exists, but do not assume its
  internal conventions are authoritative — verify against the OF 8572 source
  document directly.
- No GitHub repo, QGIS resource-sharing package, or dataset converts OF 8572
  itself into SVG, QML, or any open format. This is new work.

## Source material

- Open File 8572, GEOSCAN record, DOI: https://doi.org/10.4095/327025
- Distributed as a single `.zip` containing (per the publication's own
  contents list — confirm on download, don't assume):
  - The standard document itself (PDF)
  - An ESRI ArcGIS **style** file (format unconfirmed — could be legacy
    binary `.style` or the SQLite-based `.stylx` used by ArcGIS Pro; check
    file signature/magic bytes before choosing a parsing strategy)
  - Four TrueType fonts: `GSC_SymbolStandard1.ttf`, `GSC_SymbolStandard2.ttf`,
    `GSC_SymbolStandard3.ttf`, `GSCGeology2015.ttf` (needed for point/line
    symbols that render as font glyphs — likely not needed for area-fill
    lithology/surficial patterns, but confirm)
  - A PDF feature-modification request form (not needed for this task)

## Licensing

GSC/NRCan publications are Crown copyright, typically released under the
**Open Government Licence – Canada**, which permits reuse, redistribution,
and adaptation with attribution — but this has not been separately verified
for OF 8572. Before publishing or redistributing any converted output:
1. Locate and read the specific licence terms bundled with or linked from
   the OF 8572 GEOSCAN record.
2. Draft an attribution/provenance statement for the output README citing
   Geological Survey of Canada, Open File 8572, v1.0, 2020,
   https://doi.org/10.4095/327025 — do not remove or obscure this in any
   derived product.

## Phase 1 — Reconnaissance (do this before writing any conversion code)

1. Download and unzip the OF 8572 package from GEOSCAN.
2. Inventory every file; note formats, sizes, and any embedded documentation
   not mentioned above.
3. Identify the style file's actual format (inspect header bytes / try
   `file` and `sqlite3` before assuming). This determines the whole parsing
   strategy:
   - If SQLite-based (`.stylx`): query directly, much simpler.
   - If legacy binary `.style`: this is the hard case — may require ArcGIS/
     ArcPy access, a third-party parser, or reverse-engineering the format.
     Flag this explicitly if hit — don't silently produce partial/wrong
     output.
4. Cross-reference the style file's symbol codes against the PDF standard's
   listed codes (till blanket = Tb, glaciofluvial = GF, glaciolacustrine =
   GL, eolian veneer = Ev, etc.) to confirm the numbering/naming scheme
   before building an extraction pipeline around it.
5. Report back before proceeding to Phase 2: what format the style file
   actually is, how many symbols total, how many are area-fill (polygon)
   patterns vs. point/line symbols, and whether the font files are load-
   bearing for the surficial/glacial subset specifically.

## Phase 2 — Extraction

- Build a script (Python preferred, given GIS tooling ecosystem) to extract
  each symbol: code, description, keywords, color, legend order, and the
  actual fill geometry/pattern.
- Prioritize the **Surficial** symbol set first (till, glaciofluvial,
  glaciolacustrine, glaciomarine, eolian, organic, colluvial, alluvial,
  bedrock/regolith) — this is the immediate need. Bedrock and marine
  symbology can follow once the pipeline is proven.
- Output each pattern as a standalone SVG (lossless vector, matching the
  approach used by the FGDC repackaging at
  github.com/davenquinn/geologic-patterns, which is a reasonable structural
  model even though the source standard differs).

## Phase 3 — Packaging

- Produce:
  - `/svg/` — one SVG per symbol, named by GSC code (e.g. `Tb.svg`, `GF.svg`)
  - A metadata index (JSON or CSV) mapping code → description → keywords →
    legend order → source page/section in the OF 8572 PDF, for traceability
  - A QGIS style bundle (`.xml`, importable via Style Manager) generated
    from the same source data, so the set is usable without touching SVGs
    directly
  - A `README.md` documenting provenance, licensing, what's covered
    (surficial-only vs. complete) vs. what's deferred, and how to regenerate
    the QGIS bundle if symbols are added later
- Verify a sample of converted symbols visually against the original PDF
  standard before calling any phase done — don't trust the pipeline output
  without a manual spot-check.

## Explicit non-goals for this pass

- Full bedrock and marine symbol coverage (defer unless trivial once the
  pipeline exists)
- Recreating GSC's font-based point/line symbols unless they're needed for
  the surficial/glacial subset
- Illustrator/Adobe-format output (SVG + QGIS XML covers the actual need)

## Open questions to resolve early, not late

- Is the style file SQLite or legacy binary? (Determines feasibility of a
  clean automated pipeline vs. a much harder reverse-engineering task.)
- Does OF 8572's surficial symbol set fully supersede the 2010-vintage GSC
  set already bundled in USGS's `GSC_FGDC_GeologicMapSymbols`, or are there
  naming differences worth reconciling?
- What Open Government Licence terms actually apply, and does the README
  need anything beyond a standard attribution line?
