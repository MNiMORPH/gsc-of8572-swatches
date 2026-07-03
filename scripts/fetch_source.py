#!/usr/bin/env python3
"""Fetch the GSC Open File 8572 source package from GEOSCAN / the NRCan OSTR.

The publication landing page is a DSpace 7 Angular app that serves an HTML
shell to non-browser clients, so the download link is not discoverable by a
naive scrape. The actual bitstream lives on the DSpace REST backend. This
script resolves it and downloads ``gid_327025.zip`` (~5.7 MB) into ``source/``,
then unpacks it.

Package contents (Crown copyright; see ATTRIBUTION.md):
  of_8572_v1_0.pdf            the standard document
  SurficialStyleChart.pdf     one-page vector chart of surficial symbols  <- used
  BedrockStyleChart.pdf       one-page vector chart of bedrock symbols     <- stretch
  GSC_SymbolStandard.style    legacy ESRI (Access/Jet) style database
  GSC_SymbolStandard{1,2,3}.ttf, GSCGeology2015.ttf   symbol fonts
  of_8572_v1_0_readme.rtf     terms of use (data = Open Government Licence - Canada)

Source: Geological Survey of Canada, Open File 8572, v1.0, 2020.
https://doi.org/10.4095/327025
"""
import os
import re
import sys
import urllib.request
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE_DIR = os.path.join(os.path.dirname(HERE), "source")

# Item landing page (DSpace handle). The zip is the item's primary bitstream.
HANDLE_PAGE = "https://ostrnrcan-dostrncan.canada.ca/handle/1845/138182"
UA = "Mozilla/5.0 (X11; Linux x86_64) gsc-of8572-swatches/fetch"


def _get(url, binary=False):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=120) as r:
        data = r.read()
    return data if binary else data.decode("utf-8", "replace")


def resolve_zip_url():
    """Return (backend_content_url, filename) for the package bitstream."""
    # The SSR-rendered download page embeds the REST backend host and the
    # bitstream UUID + filename in a serialized state blob (HTML-entity encoded).
    page = _get(HANDLE_PAGE)
    uuid = re.search(r"bitstreams/([0-9a-f-]{36})", page)
    if not uuid:
        raise SystemExit("Could not find a bitstream UUID on the landing page.")
    dl_page = _get(f"https://ostrnrcan-dostrncan.canada.ca/bitstreams/{uuid.group(1)}/download")
    backend = re.search(r"(https?://[^&\"']*?/server/api/core/bitstreams/"
                        + re.escape(uuid.group(1)) + r"/content)", dl_page.replace("&q;", '"'))
    name = re.search(r'"_name"\s*:\s*"([^"]+\.zip)"', dl_page.replace("&q;", '"'))
    if not backend:
        # Fall back to the known backend host if the state blob layout changes.
        backend_url = ("https://ostr-backend-prod.azure.cloud.nrcan-rncan.gc.ca"
                       f"/server/api/core/bitstreams/{uuid.group(1)}/content")
    else:
        backend_url = backend.group(1)
    return backend_url, (name.group(1) if name else "gid_327025.zip")


def main():
    os.makedirs(SOURCE_DIR, exist_ok=True)
    url, fname = resolve_zip_url()
    dest = os.path.join(SOURCE_DIR, fname)
    print(f"Downloading {fname} from\n  {url}")
    data = _get(url, binary=True)
    if not data[:2] == b"PK":
        raise SystemExit("Downloaded file is not a zip archive; the site layout "
                         "may have changed. Inspect the response manually.")
    with open(dest, "wb") as f:
        f.write(data)
    print(f"  {len(data):,} bytes -> {dest}")
    with zipfile.ZipFile(dest) as z:
        z.extractall(SOURCE_DIR)
    print("Extracted:")
    for n in sorted(os.listdir(SOURCE_DIR)):
        print("  ", n)


if __name__ == "__main__":
    sys.exit(main())
