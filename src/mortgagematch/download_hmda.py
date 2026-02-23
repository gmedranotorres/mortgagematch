import requests
from .config import RAW_DIR, DEFAULT_YEAR


def main():
    state = "IL"
    year = DEFAULT_YEAR

    # codes for origination and denial are 1 and 3 used in HMDA
    actions = "1,3"

    #building the API link
    base_url = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"
    url = base_url + f"?states={state}&years={year}&actions_taken={actions}"

    #downloading the file
    response = requests.get(url, timeout=300)

    if response.status_code != 200:
        return

    #saving the CSV file
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out_file = RAW_DIR / f"hmda_{year}.csv"
    out_file.write_bytes(response.content)

if __name__ == "__main__":
    main()
