import csv
import requests

from mortgagematch.config import RAW_DIR, DEFAULT_YEAR

#base link which download the timeseries data for rates
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"


def main():
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    #download the CSV and save it
    out_file = RAW_DIR / "mortgage30us.csv"
    response = requests.get(URL, timeout=60)

    if response.status_code != 200:
        return
    out_file.write_bytes(response.content)

    #read the file and collect rates for DEFAULT_YEAR
    rates = []
    with out_file.open("r", newline="") as f:
        reader = csv.reader(f)
        next(reader, None)

        for row in reader:
            if len(row) < 2:
                continue

            date_text = row[0].strip()
            rate_text = row[1].strip()

            #keeping only rows from the year we want
            if not date_text.startswith(str(DEFAULT_YEAR) + "-"):
                continue

            #skipping the values for holidays (where it is dot(.))
            if rate_text == "." or rate_text == "":
                continue

            try:
                rate = float(rate_text)
            except ValueError:
                continue

            rates.append(rate)

    if len(rates) == 0:
        return

    avg = sum(rates) / len(rates)

if __name__ == "__main__":
    main()