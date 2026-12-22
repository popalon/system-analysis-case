"""Structural validation only; target requirements/UAT are not runtime PASS."""
import csv
import json
import re
from pathlib import Path
import xml.etree.ElementTree as ET

root = Path(__file__).parent
trace = list(csv.DictReader((root / "traceability.csv").open(encoding="utf-8")))
uat = list(csv.DictReader((root / "uat.csv").open(encoding="utf-8")))
ids = {r["id"] for r in uat}
assert len(ids) == len(uat) == 22
assert len({r["requirement"] for r in trace}) == 20
for row in trace:
    assert all(x in ids for x in row["uat"].split(";"))
assert all(row["status"].startswith("NOT RUN") for row in uat)
srs_ids = set(re.findall(r"(?:NFR|FR)-[0-9]{2}", (root / "04-srs.md").read_text(encoding="utf-8")))
assert {r["requirement"] for r in trace} == srs_ids
assert {r["requirement"] for r in uat} == srs_ids
for row in trace:
    for test_id in row["uat"].split(";"):
        test = next(x for x in uat if x["id"] == test_id)
        assert test["requirement"] == row["requirement"]
assert set().union(*(set(r["uat"].split(";")) for r in trace)) == ids
contract = json.loads((root / "api/openapi-target.json").read_text())
assert len(contract["paths"]) == 5
assert "NOT IMPLEMENTED" in contract["info"]["title"]
def check_refs(value):
    if isinstance(value, dict):
        if "$ref" in value:
            assert value["$ref"].startswith("#/components/schemas/")
            assert value["$ref"].split("/")[-1] in contract["components"]["schemas"]
        for item in value.values():
            check_refs(item)
    elif isinstance(value, list):
        for item in value:
            check_refs(item)
check_refs(contract)
for path, operations in contract["paths"].items():
    for method, operation in operations.items():
        assert operation["security"]
        assert all("content" in response for response in operation["responses"].values())
        if "{case_id}" in path:
            assert "404" in operation["responses"]
        if any(p["name"] == "If-Match" for p in operation["parameters"]):
            assert "412" in operation["responses"]
tree = ET.parse(root / "diagrams/to-be.bpmn")
elements = list(tree.iter())
all_ids = {e.attrib["id"] for e in elements if "id" in e.attrib}
for e in elements:
    for key in ("sourceRef", "targetRef", "bpmnElement", "processRef"):
        if key in e.attrib:
            assert e.attrib[key] in all_ids, (key, e.attrib[key])
    if e.tag.endswith("flowNodeRef"):
        assert e.text in all_ids
print(json.dumps({"xml_well_formed_and_references":"PASS", "full_BPMN_XSD_or_engine":"NOT RUN",
                  "requirements":20, "uat_scenarios":22, "proposed_api_paths":5}))
