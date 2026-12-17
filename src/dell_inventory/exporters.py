"""JSON, CSV and Excel exporters."""
import csv
import json
from pathlib import Path
from typing import Iterable
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter
from .models import SystemConfiguration

def export_json(configs: Iterable[SystemConfiguration], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps([c.to_dict() for c in configs], indent=2, ensure_ascii=False), encoding="utf-8")

def export_csv(configs: Iterable[SystemConfiguration], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["service_tag", "manufacturer", "model", "category", "quantity", "part_number", "description", "source_section", "source_url", "retrieved_at"]
    with path.open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for config in configs:
            for component in config.components:
                writer.writerow({
                    "service_tag": config.service_tag, "manufacturer": config.manufacturer, "model": config.model,
                    "category": component.category, "quantity": component.quantity, "part_number": component.part_number,
                    "description": component.description, "source_section": component.source_section,
                    "source_url": config.source_url, "retrieved_at": config.retrieved_at,
                })

def export_excel(configs: Iterable[SystemConfiguration], path: Path) -> None:
    configs = list(configs)
    path.parent.mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    systems = wb.active
    systems.title = "Systems"
    systems.append(["Service Tag", "Manufacturer", "Model", "Configuration Type", "Source URL", "Retrieved At", "Warnings"])
    parts = wb.create_sheet("Components")
    parts.append(["Service Tag", "Category", "Quantity", "Dell Part Number", "Description", "Source Section", "Raw Text"])
    for config in configs:
        systems.append([config.service_tag, config.manufacturer, config.model, "Original factory configuration", config.source_url, config.retrieved_at, "; ".join(config.warnings)])
        for c in config.components:
            parts.append([config.service_tag, c.category, c.quantity, c.part_number, c.description, c.source_section, c.raw_text])
    fill = PatternFill("solid", fgColor="17365D")
    for sheet in wb.worksheets:
        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions
        for cell in sheet[1]:
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = fill
        for col in sheet.columns:
            width = min(max(len(str(cell.value or "")) for cell in col) + 2, 70)
            sheet.column_dimensions[get_column_letter(col[0].column)].width = max(12, width)
    wb.save(path)
