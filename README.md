# Dell Inventory

Python CLI for retrieving Dell servers' **Original Configuration (as shipped)** by Service Tag and exporting the result to Excel, CSV and JSON.

## Scope

The data model preserves Dell SKU numbers, Dell part numbers, descriptions, quantities and the raw source payload. This is factory-shipped hardware, not a report of currently installed hardware.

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

## Import a browser-saved page

If the Dell configuration page is accessible in a browser and its saved HTML contains the embedded original-configuration payload:

```bash
dell-inventory --outdir exports --formats xlsx,csv,json import-html GTF2SF3 ./GTF2SF3.html
```

This is a fallback only. It cannot help when Dell's page itself is inaccessible or the saved page omits the configuration payload.

## Excel workbook

- **Servers:** one row per server.
- **Components:** one row per returned component / piece part.
- **Raw JSON:** original payload captured from Dell Support for audit and parser troubleshooting.

## Dell source and API status

The current live provider parses Dell's public Support configuration page. It is an unofficial page parser, not a supported public API contract. Dell may change the page, rate-limit requests or deny access. The client does not bypass authentication, CAPTCHAs or access controls.

Dell's current TechDirect API guidance describes REST APIs using HTTPS, OAuth and JSON, with enrollment and API access managed in the TechDirect dashboard. However, Dell's publicly visible API catalog currently lists a TechDirect PC Management API, not a public Service Tag **as-shipped configuration** endpoint. A Dell procurement integration document describes a TechDirect Services API that can return warranty data and as-shipped configuration, but it does not provide a current public endpoint/schema or prove that this capability is enabled for every customer.

Therefore, do not configure this project with guessed Dell URLs or reuse the warranty API as though it returns factory parts. Before implementing the official provider, obtain from Dell:
- confirmation that the TechDirect Services API / as-shipped configuration feed is available for our Dell customer account and India region;
- current API/SDK documentation and supported API version;
- OAuth flow, token URL, scopes/audience and credential provisioning process;
- exact endpoint and request parameters for lookup by Service Tag (including bulk limits);
- response schema and examples containing SKU, Dell part number, description and quantity;
- rate limits, pagination, retention and support arrangements.

See [Dell API access and onboarding notes](docs/dell-api-access.md) for a ready-to-send request.

## Tests

```bash
pytest -q
ruff check .
```

## Roadmap

1. Confirm live extraction against GTF2SF3 where Dell access is available.
2. Obtain the current Dell as-shipped API/SDK contract and implement an authorized provider against its documented schema.
3. Add sanitized response fixtures and contract tests for the official provider.
4. Add iDRAC Redfish discovery as a separate source for currently installed hardware.
5. Compare factory-shipped and currently installed configurations.

Do not commit credentials, cookies, customer Service Tag lists or actual inventory exports.
