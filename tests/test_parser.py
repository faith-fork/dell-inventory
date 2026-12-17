from pathlib import Path

from dell_inventory.parser import components_from_payload, extract_embedded_payload

FIXTURE = Path(__file__).parent / "fixtures" / "dell_parts.html"

def test_extracts_hidden_dell_parts_json():
    payload = extract_embedded_payload(FIXTURE.read_text(encoding="utf-8"))
    components = components_from_payload(payload)
    assert len(components) == 2
    assert components[0].part_number == "400-BLBG"
    assert components[0].quantity == "1"
    assert "18TB" in components[0].part_description
    assert components[0].category == "Storage"
    assert components[1].category == "Processor"

def test_nested_parts_are_not_duplicated():
    payload = [{"SkuNumber": "SKU-1", "SkuDescription": "Drive", "Parts": [
        {"PartNumber": "P-1", "Description": "SAS HDD", "Qty": 2}
    ]}]
    components = components_from_payload(payload)
    assert len(components) == 1
    assert components[0].sku_number == "SKU-1"
    assert components[0].quantity == "2"
