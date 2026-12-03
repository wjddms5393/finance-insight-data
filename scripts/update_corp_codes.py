#!/usr/bin/env python3
"""Download and normalize the official OpenDART corporate-code archive."""
import io, json, os, urllib.request, zipfile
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
    raise SystemExit("OpenDART response was not a ZIP archive: " + payload[:400].decode("utf-8", errors="replace"))
with zipfile.ZipFile(io.BytesIO(payload)) as archive:
    xml_names = [name for name in archive.namelist() if name.lower().endswith(".xml")]
    if not xml_names:
        raise SystemExit("No XML file found in OpenDART ZIP")
    root = ET.fromstring(archive.read(xml_names[0]))
records, seen = [], set()
for item in root.findall(".//list"):
    def val(tag):
        node = item.find(tag)
        return (node.text or "").strip() if node is not None else ""
    code, name = val("corp_code"), val("corp_name")
    if not code or not name or code in seen:
        continue
    seen.add(code)
    records.append({"corpCode":code,"corpName":name,"corpEngName":val("corp_eng_name") or None,
                    "stockCode":val("stock_code") or None,"modifyDate":val("modify_date") or None})
if len(records) < 10000:
    raise SystemExit(f"Validation failed: only {len(records)} records; refusing to overwrite existing data")
records.sort(key=lambda x:(x["corpName"],x["corpCode"]))
os.makedirs("data",exist_ok=True)
with open("data/corp_codes.json","w",encoding="utf-8") as f:
    json.dump({"source":"OpenDART","updatedAt":datetime.now(timezone.utc).isoformat(),
               "count":len(records),"companies":records},f,ensure_ascii=False,separators=(",",":"))
print(f"Updated {len(records)} companies")
