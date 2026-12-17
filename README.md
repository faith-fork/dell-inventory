# Dell Inventory

Python CLI to retrieve Dell servers' **original factory-shipped configuration** by Service Tag and export the captured component data to JSON, CSV, and Excel.

> **v1 scope:** Original/as-shipped configuration only. iDRAC/Redfish discovery of currently installed hardware is deliberately out of scope and can be added as a later provider.

## Features

- Single Service Tag lookup and bulk lookup from CSV.
- Dell Support website workflow through a browser automation client.
- Preserve raw Dell component descriptions and quantities; normalize common component categories without discarding source text.
- JSON, CSV, and Excel exports.
- Parser tests using a saved HTML fixture.

## Important limitations

Dell's support pages are not a stable public API contract. Browser selectors and extraction logic may need updates when Dell changes its page, consent flow, authentication requirements, or anti-automation controls. This tool does not bypass login, CAPTCHA, access controls, or rate limits.

**Live Dell page extraction has not yet been validated against Service Tag GTF2SF3.** Treat the initial implementation as a prototype until the result is compared with Dell's Product Specifications page.

Use only Service Tags and systems you are authorized to inventory. Never commit Dell credentials, session cookies, or actual inventory exports.

## Install

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e .
playwright install chromium
```

## Usage

Single Service Tag:

```bash
dell-inventory lookup GTF2SF3 --out-dir reports
```

Bulk CSV (one Service Tag per row; header may be `service_tag`, `servicetag`, or `tag`):

```bash
dell-inventory bulk examples/service_tags.csv --out-dir reports
```

Outputs: `dell_inventory.json`, `dell_inventory.csv`, and `dell_inventory.xlsx`. The workbook has Systems and Components worksheets.

## Tests

```bash
pip install -e ".[dev]"
pytest -q
```

## Roadmap

1. Validate live Dell extraction with GTF2SF3.
2. Expand selectors for Dell Product Specifications page variants and preserve Dell part numbers.
3. Add retries, request pacing, diagnostics, and optional saved HTML snapshots.
4. Add actual installed-hardware discovery through iDRAC/Redfish as v2.
