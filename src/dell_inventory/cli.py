"""CLI for Dell Service Tag factory-configuration lookup."""
from __future__ import annotations
import csv
import json
from pathlib import Path
import typer
from rich import print
from rich.progress import track
from .client import DellLookupError, lookup_factory_configuration, validate_service_tag
from .exporters import export_csv, export_excel, export_json

app = typer.Typer(help="Retrieve Dell original factory configurations by Service Tag.")

def write_outputs(configs, directory: Path) -> None:
    directory.mkdir(parents=True, exist_ok=True)
    export_json(configs, directory / "dell_inventory.json")
    export_csv(configs, directory / "dell_inventory.csv")
    export_excel(configs, directory / "dell_inventory.xlsx")

@app.command()
def lookup(service_tag: str = typer.Argument(..., help="Dell Service Tag"), out_dir: Path = typer.Option(Path("reports"), "--out-dir"), headed: bool = typer.Option(False, "--headed")):
    """Look up one server's original shipped configuration."""
    tag = validate_service_tag(service_tag)
    try:
        config = lookup_factory_configuration(tag, headless=not headed)
    except (DellLookupError, ValueError) as exc:
        print(f"[red]Lookup failed: {exc}[/red]")
        raise typer.Exit(code=1) from exc
    write_outputs([config], out_dir)
    print(f"[green]Saved factory configuration for {tag} to {out_dir}[/green]")

@app.command()
def bulk(csv_file: Path = typer.Argument(..., exists=True, readable=True), out_dir: Path = typer.Option(Path("reports"), "--out-dir"), headed: bool = typer.Option(False, "--headed")):
    """Look up Service Tags listed in a CSV file."""
    with csv_file.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames:
            raise typer.BadParameter("CSV requires a service_tag, servicetag, or tag header")
        column = next((x for x in reader.fieldnames if x.casefold() in {"service_tag", "servicetag", "tag"}), None)
        if not column:
            raise typer.BadParameter("CSV requires a service_tag, servicetag, or tag header")
        tags = [validate_service_tag(row[column]) for row in reader if row.get(column, "").strip()]
    configs, failures = [], []
    for tag in track(tags, description="Dell Service Tags"):
        try:
            configs.append(lookup_factory_configuration(tag, headless=not headed))
        except Exception as exc:
            failures.append({"service_tag": tag, "error": str(exc)})
    write_outputs(configs, out_dir)
    if failures:
        (out_dir / "lookup_errors.json").write_text(json.dumps(failures, indent=2), encoding="utf-8")
    print(f"[green]Completed {len(configs)}/{len(tags)} lookups. Outputs: {out_dir}[/green]")

if __name__ == "__main__":
    app()
