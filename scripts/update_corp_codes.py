#!/usr/bin/env python3
"""Download and normalize the official OpenDART corporate-code archive."""
import json
import os
import sys
import urllib.request
import zipfile
import io
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

API_KEY = os.environ.get("OPENDART_API_KEY", "").strip()
if not API_KEY:
    raise SystemExit("Missing OPENDART_API_KEY secret")

url = "https://opendart.fss.or.kr/api/corpCode.xml?crtfc_key=" + API_KEY
request = urllib.request.Request(url, headers={"User-Agent": "finance-insight-data/1.0"})
with urllib.request.urlopen(request, timeout=240) as response:
    payload = response.read()

if not payload.startswith(b"PK"):
    preview = payload[:500].decode("utf-8", errors="replace")
    raise SystemExit("OpenDART did not return a ZIP archive. Response: " + preview)

with zipfile.ZipFile(io.BytesIO(payload)) as archive:
    xml_names = [name for name in archive.namelist() if name.lower().endswith(".xml")]
    if not xml_names:
        raise SystemExit("The OpenDART ZIP did not contain an XML file")
    xml_bytes = archive.read(xml_names[0])

root = ET.fromstring(xml_bytes)
records = []
seen = set()
for item in root.findall(".//list"):
    def value(tag):
        node = item.find(tag)
        return (node.text or "").strip() if node is not None else ""
    corp_code = value("corp_code")
    corp_name = value("corp_name")
    if not corp_code or not corp_name or corp_code in seen:
        continue
    seen.add(corp_code)
    records.append({
        "corpCode": corp_code,
        "corpName": corp_name,
        "corpEngName": value("corp_eng_name") or None,
        "stockCode": value("stock_code") or None,
        "modifyDate": value("modify_date") or None,
    })

if len(records) < 10000:
    raise SystemExit(f"Validation failed: only {len(records)} companies parsed; refusing to overwrite the existing dataset")

records.sort(key=lambda row: (row["corpName"], row["corpCode"]))
os.makedirs("data", exist_ok=True)
output = {
    "source": "OpenDART",
    "updatedAt": datetime.now(timezone.utc).isoformat(),
    "count": len(records),
    "companies": records,
}
with open("data/corp_codes.json", "w", encoding="utf-8") as handle:
    json.dump(output, handle, ensure_ascii=False, separators=(",", ":"))
print(f"Successfully wrote {len(records)} companies to data/corp_codes.json")
