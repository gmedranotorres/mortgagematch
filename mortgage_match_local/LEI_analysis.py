import xml.etree.ElementTree as ET
from pathlib import Path

xml_path = Path("/Users/gabriela/capp30122/data/raw/20260215-gleif-concatenated-file-lei2.xml")
record_tag = "{http://www.gleif.org/data/schema/leidata/2016}LEIRecord"

count = 0
for event, elem in ET.iterparse(xml_path, events=("end",)):
    if elem.tag == record_tag:
        lei = elem.findtext(".//{*}LEI")
        country = elem.findtext(".//{*}LegalAddress/{*}Country")

        # ✅ LegalName is usually the text of <LegalName> itself
        legal_name = elem.findtext(".//{*}LegalName")

        # Fallback (just in case some records are nested differently)
        if not legal_name:
            legal_name = elem.findtext(".//{*}LegalName/{*}Name")

        print(f"{count+1}. LEI: {lei}")
        print(f"   Name: {legal_name}")
        print(f"   Country: {country}")
        print("-" * 60)

        count += 1
        elem.clear()

        if count == 10:
            break