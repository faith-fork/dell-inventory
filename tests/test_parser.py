from pathlib import Path
from dell_inventory.parser import classify_description, parse_dell_product_specifications

FIXTURE = Path(__file__).parent / "fixtures" / "dell_parts.html"

def test_parse_original_configuration_components():
    result = parse_dell_product_specifications(FIXTURE.read_text(), "gtf2sf3")
    assert result.service_tag == "GTF2SF3"
    assert len(result.components) == 4
    assert result.components[0].category == "Storage"
    assert result.components[1].category == "CPU"
    assert result.components[2].category == "Memory"
    assert result.components[3].category == "Network"

def test_classification_is_best_effort():
    assert classify_description("PERC H755 RAID Controller") == "RAID"
    assert classify_description("Unknown accessory") == "Other"
