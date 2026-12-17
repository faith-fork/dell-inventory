from __future__ import annotations

import argparse
import csv
import logging
import sys
from pathlib import Path

from .client import DellSupportClient, DellSupportError
from .exporters import export_csv, export_json, export_xlsx
from .models import ServerConfiguration
from .parser import components_from_payload, extract_embedded_payload

def _read_tags(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise ValueError("Input CSV must contain a header.")
        field = next((name for name in reader.fieldnames if name and name.strip().casefold() in
                      {"service_tag", "servicetag", "serial_number", "serial", "tag"}), None)
        if field:
            return [row[field].strip() for row in reader if row.get(field, "").strip()]
    raise ValueError("Input CSV must contain a Service Tag column (service_tag or servicetag).")

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dell-inventory", description="Export Dell original factory configuration by Service Tag.")
    parser.add_argument("--outdir", type=Path, default=Path("exports"), help="Output directory")
    parser.add_argument("--formats", default="xlsx,csv,json", help="Comma-separated formats: xlsx,csv,json")
    parser.add_argument("--delay", type=float, default=1.5, help="Delay between Dell requests in seconds")
    sub = parser.add_subparsers(dest="command", required=True)
    one = sub.add_parser("lookup", help="Look up one Service Tag")
    one.add_argument("service_tag")
    batch = sub.add_parser("batch", help="Look up Service Tags from a CSV")
    batch.add_argument("input_csv", type=Path)
    imported = sub.add_parser("import-html", help="Import a Dell configuration page saved from a browser")
    imported.add_argument("service_tag")
    imported.add_argument("html_file", type=Path, help="Saved Dell configuration page HTML")
    return parser

def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    args = build_parser().parse_args(argv)
    formats = {item.strip().lower() for item in args.formats.split(",") if item.strip()}
    invalid = formats - {"xlsx", "csv", "json"}
    if invalid or not formats:
        print(f"Unsupported output format(s): {', '.join(sorted(invalid))}", file=sys.stderr)
        return 2
    if args.command == "import-html":
        try:
            tag = DellSupportClient.validate_service_tag(args.service_tag)
            page_html = args.html_file.read_text(encoding="utf-8")
            payload = extract_embedded_payload(page_html)
            components = components_from_payload(payload)
            if not components:
                raise ValueError("The saved page contains no recognizable configuration components.")
            config = ServerConfiguration(
                service_tag=tag,
                source_url=f"https://www.dell.com/support/home/en-in/product-support/servicetag/{tag}/configuration",
                components=components,
                raw_payload=payload,
            )
            args.outdir.mkdir(parents=True, exist_ok=True)
            exporters = {"xlsx": export_xlsx, "csv": export_csv, "json": export_json}
            for fmt in sorted(formats):
                destination = args.outdir / f"{tag}.{fmt}"
                exporters[fmt]([config], destination)
                logging.info("Wrote %s", destination)
            logging.info("%s: imported %d components from saved Dell HTML", tag, len(components))
            return 0
        except (OSError, ValueError) as exc:
            logging.error("HTML import failed: %s", exc)
            return 1
    try:
        tags = [args.service_tag] if args.command == "lookup" else _read_tags(args.input_csv)
    except (OSError, ValueError) as exc:
        logging.error("%s", exc)
        return 2
    client = DellSupportClient(delay_seconds=max(0, args.delay))
    configs, failures = [], []
    for tag in tags:
        logging.info("Looking up %s", tag)
        try:
            config = client.lookup(tag)
            configs.append(config)
            logging.info("%s: %d components retrieved", config.service_tag, len(config.components))
        except (DellSupportError, ValueError) as exc:
            failures.append((tag, str(exc)))
            logging.error("%s: %s", tag, exc)
    args.outdir.mkdir(parents=True, exist_ok=True)
    if configs:
        stem = "dell_original_configuration" if len(configs) > 1 else configs[0].service_tag
        exporters = {"xlsx": export_xlsx, "csv": export_csv, "json": export_json}
        for fmt in sorted(formats):
            destination = args.outdir / f"{stem}.{fmt}"
            exporters[fmt](configs, destination)
            logging.info("Wrote %s", destination)
    if failures:
        with (args.outdir / "lookup_errors.csv").open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(["service_tag", "error"])
            writer.writerows(failures)
        logging.error("%d of %d lookups failed; see lookup_errors.csv", len(failures), len(tags))
        return 1
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
