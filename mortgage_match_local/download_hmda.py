import requests

from config import DEFAULT_YEAR, RAW_DIR


def main():
    # What we want to download
    state = "IL"
    year = DEFAULT_YEAR

    # HMDA action codes:
    # 1 = originated, 3 = denied
    actions = "1,3"

    base_url = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"
    url = base_url + f"?states={state}&years={year}&actions_taken={actions}"

    print("Downloading from this link:")
    print(url)

    RAW_DIR.mkdir(parents=True, exist_ok=True)

    response = requests.get(url, timeout=300)
    if response.status_code != 200:
        print("Download failed.")
        print("Status code:", response.status_code)
        print("First part of the message:")
        print(response.text[:300])
        return

    out_file = RAW_DIR / f"hmda_{year}.csv"
    out_file.write_bytes(response.content)

    print("Saved file here:", out_file)


if __name__ == "__main__":
    main()
