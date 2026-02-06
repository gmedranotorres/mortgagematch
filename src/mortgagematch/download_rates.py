import csv
import requests

from mortgagematch.config import RAW_DIR, DEFAULT_YEAR

# This link downloads a CSV with weekly 30-year fixed mortgage rates (Freddie Mac via FRED)
URL = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US"


def main():
    # 1) Make sure data/raw exists
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # 2) Download the CSV and save it
    out_file = RAW_DIR / "mortgage30us.csv"
    response = requests.get(URL, timeout=60)
    response.raise_for_status()  # stops the program if the download failed
    out_file.write_bytes(response.content)

    # 3) Read the file and collect rates for DEFAULT_YEAR
    rates = []
    with out_file.open("r", encoding="utf-8", newline="", errors="ignore") as f:
        reader = csv.reader(f)

        # First line is header: DATE,MORTGAGE30US
        header = next(reader, None)

        for row in reader:
            # Each row looks like: ["1971-04-02", "7.33"]
            if len(row) < 2:
                continue

            date_text = row[0].strip()
            rate_text = row[1].strip()

            # Keep only rows from the year we want
            if not date_text.startswith(str(DEFAULT_YEAR) + "-"):
                continue

            # Sometimes missing values are "." so skip them
            if rate_text == "." or rate_text == "":
                continue

            try:
                rate = float(rate_text)
            except ValueError:
                continue

            rates.append(rate)

    # 4) Print results
    print(f"Saved file to: {out_file}")

    if len(rates) == 0:
        print(f"No rates found for {DEFAULT_YEAR}.")
        return

    avg = sum(rates) / len(rates)
    print(f"Average 30-year mortgage rate in {DEFAULT_YEAR}: {avg:.2f}%")


if __name__ == "__main__":
    main()
