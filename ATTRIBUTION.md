# Provenance and attribution

## Source

- **Title:** Cartographic symbol standard for geological map production
- **Publisher:** Geological Survey of Canada (Natural Resources Canada)
- **Series:** Open File 8572, version 1.0
- **Year:** 2020
- **DOI / permanent link:** <https://doi.org/10.4095/327025>
- **GEOSCAN:** <https://geoscan.nrcan.gc.ca/>
- **Copyright:** © His Majesty the King in Right of Canada, as represented by
  the Minister of Natural Resources, 2020.

The source package (`gid_327025.zip`) contains the standard document, two
one-page style-chart PDFs (surficial and bedrock), an ESRI `.style` database,
four TrueType symbol fonts, and a readme. It is **not redistributed here**; run
`scripts/fetch_source.py` to retrieve it from the NRCan Open S&T Repository.

## Terms of use of the source (as stated in the package readme)

The readme carries **two** distinct statements, and the distinction matters:

1. For the **publication** (the document itself): the default NRCan notice —
   reproduction for *non-commercial* purposes without further permission;
   commercial reproduction requires written permission from NRCan.

2. For the **data**: *"View the licence agreement for data at
   open.canada.ca"* — i.e. the **Open Government Licence – Canada**
   (<https://open.canada.ca/en/open-government-licence-canada>), which permits
   copying, modifying, adapting, publishing, and distributing the information,
   **including commercially**, subject to attribution.

## Why this repository treats the extracted symbols as "data"

The products here (colours, geometries, codes, descriptions, legend order) are
the **symbol data** — the machine-usable content of the standard — not a
reproduction of the publication's text, layout, or prose. That content falls
under the OGL-Canada "data" terms. This is the same basis on which comparable
open reissues of government cartographic standards operate.

This is a reasoned interpretation, stated openly rather than as a guarantee.
Two conservative choices back it up:

- **Fonts and the `.style` DB are not redistributed.** Font files raise
  redistribution questions distinct from the vector data, and are unnecessary
  for the swatches (we extract glyph *outlines* where a symbol is textured).
  Users re-fetch the originals from GEOSCAN via the provided script.
- **Attribution is mandatory and preserved** in every product surface, meeting
  both OGL-Canada and CC-BY-4.0 requirements (see `LICENSE-swatches.md`).

If NRCan indicates a narrower reading for any specific symbol, that symbol can
be withdrawn without affecting the rest.

## Required attribution for downstream use

> Contains information licensed under the Open Government Licence – Canada.
> Adapted from Geological Survey of Canada, Open File 8572 (2020),
> <https://doi.org/10.4095/327025>. Swatch conversion © 2026 Andrew D. Wickert
> and the MNiMORPH project, CC-BY-4.0.

NRCan does not endorse this reproduction and it is not produced in affiliation
with NRCan.
