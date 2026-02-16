import csv
import xml.etree.ElementTree as ET
from pathlib import Path

from config import DEFAULT_YEAR, RAW_DIR

XML_PATH = RAW_DIR / "20260215-gleif-concatenated-file-lei2.xml"
OUT_PATH = RAW_DIR / f"hmda_lenders_{DEFAULT_YEAR}.csv"

record_tag = "{http://www.gleif.org/data/schema/leidata/2016}LEIRecord"

# Option A: build lookup for ONLY the top lenders in your screenshot (fastest)
target_leis = {
    "549300FGXN1K3HLB1R50",
    "549300HW662MN1WU8550",
    "549300U3721PJGQZYY68",
    "7H6GLXDRUGQFU57RNE97",
    "2WHM8VNJH63UN14OL754",
    "6BYL5QZYBDK8S7L73M02",
    "3Y4U8VZURTYWI1W2K376",
    "X05BVSK68TQ7YTOSNR22",
    "549300VZVN841I2ILS84",
    "B4TYDEB6GKMZO031MB27",
    "AD6GFRVSDT01YPT1CS68",
    "QFROUN1UWUYU0DVIWD51",
    "549300AG64NHILB7ZP05",
    "549300MGPZBLQDIL7538",
    "549300DD5QQUHO6PCH70",
}

found = {}

with OUT_PATH.open("w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["lei", "lender_name"])

    for event, elem in ET.iterparse(XML_PATH, events=("end",)):
        if elem.tag == record_tag:
            lei = elem.findtext(".//{*}LEI")
            if lei in target_leis:
                lender_name = elem.findtext(".//{*}LegalName")  # LegalName is text directly
                w.writerow([lei, lender_name])
                found[lei] = True

                if len(found) == len(target_leis):
                    elem.clear()
                    break

            elem.clear()

print(f"✅ Wrote: {OUT_PATH}")
print(f"✅ Found {len(found)} of {len(target_leis)} LEIs")
missing = sorted(target_leis - set(found.keys()))
if missing:
    print("⚠️ Missing:", missing)