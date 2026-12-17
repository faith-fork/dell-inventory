# Dell Inventory

Python CLI for retrieving Dell servers' **Original Configuration (as shipped)** by Service Tag and exporting the result to Excel, CSV and JSON.

## Scope

v1 reads the original factory configuration published through Dell Support. It does not query iDRAC and does not claim to represent currently installed hardware. The data model preserves Dell SKU numbers, Dell part numbers, descriptions, quantities and the raw source payload.

## Install

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -e '.[dev]'
```

## Single Service Tag

```bash
dell-inventory --outdir exports --formats xlsx,csv,json lookup GTF2SF3
```

## Bulk lookup

Create a CSV with a `service_tag` column, then run:

```bash
dell-inventory --outdir exports --formats xlsx,csv,json --delay 2 batch service_tags.csv
```

The batch produces combined Excel, CSV and JSON files. Failed lookups are recorded in `lookup_errors.csv`.

## Excel workbook

- **Servers:** one row per server.
- **Components:** one row per returned component / piece part.
- **Raw JSON:** original payload captured from Dell Support for audit and parser troubleshooting.

## Source and limitations

This implementation reads the Dell Support product configuration page and parses its embedded configuration payload. It is an unofficial page parser, not a supported public API contract. Dell may change the page markup or payload delivery, rate-limit requests, or block automated access. The client uses ordinary HTTP requests and does not bypass authentication, CAPTCHAs or access controls.

Dell's documented Product Specifications workflow distinguishes Original Configuration from current installed hardware. Live lookup of Service Tag GTF2SF3 remains to be validated in an environment with access to Dell's full page response.

## Tests

```bash
pytest -q
ruff check .
```

## Roadmap

1. Validate live extraction against GTF2SF3 and compare every Dell part/quantity with the web UI.
2. Harden against Dell page variations and add sanitized captured fixtures.
3. Add iDRAC Redfish discovery as a separate data source.
4. Compare factory-shipped and currently installed configurations.

Do not commit credentials, cookies, customer Service Tag lists or actual inventory exports.
