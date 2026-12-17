from __future__ import annotations

import csv
import json
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .models import ServerConfiguration

CSV_FIELDS = [
    "service_tag", "manufacturer", "model", "configuration_type", "category",
    "sku_number", "sku_description", "part_number", "part_description",
    "quantity", "commodity_name", "source_url", "retrieved_at",
]

def _rows(configs):
    for config in configs:
        for component in config.components:
            yield {
                "service_tag": config.service_tag, "manufacturer": config.manufacturer,
                "model": config.model, "configuration_type": config.configuration_type,
                "category": component.category, "sku_number": component.sku_number,
                "sku_description": component.sku_description, "part_number": component.part_number,
                "part_description": component.part_description, "quantity": component.quantity,
                "commodity_name": component.commodity_name, "source_url": config.source_url,
                "retrieved_at": config.retrieved_at,
            }

def export_json(configs, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([c.to_dict() for c in configs], indent=2, ensure_ascii=False), encoding="utf-8")

def export_csv(configs, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(_rows(configs))

def export_xlsx(configs, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    summary = wb.active
    summary.title = "Servers"
    summary.append(["Service Tag", "Manufacturer", "Model", "Configuration", "Components", "Source URL", "Retrieved At"])
    for config in configs:
        summary.append([config.service_tag, config.manufacturer, config.model, config.configuration_type,
                        len(config.components), config.source_url, config.retrieved_at])
    components = wb.create_sheet("Components")
    components.append(CSV_FIELDS)
    for row in _rows(configs):
        components.append([row.get(field, "") for field in CSV_FIELDS])
    raw = wb.create_sheet("Raw JSON")
    raw.append(["Service Tag", "Raw Dell payload JSON"])
    for config in configs:
        raw.append([config.service_tag, json.dumps(config.raw_payload, ensure_ascii=False)])
    for sheet in wb.worksheets:
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill("solid", fgColor="1F4E78")
        for column in sheet.columns:
            values = [len(str(cell.value or "")) for cell in column]
            width = min(max(max(values, default=10) + 2, 12), 65)
            sheet.column_dimensions[get_column_letter(column[0].column)].width = width
    wb.save(path)
