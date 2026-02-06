import os
import requests

from mortgagematch.config import DEFAULT_YEAR


def main():
    # Step 1: choose what we want to download
    # IL = Illinois
    state = "IL"
    year = DEFAULT_YEAR

    # HMDA action codes:
    # 1 = originated
    # 3 = denied
    actions = "1,3"

    # Step 2: build the API link (this is the download link)
    base_url = "https://ffiec.cfpb.gov/v2/data-browser-api/view/csv"
    url = base_url + f"?states={state}&years={year}&actions_taken={actions}"

    print("Downloading from this link:")
    print(url)

    # Step 3: make sure the folder exists
    os.makedirs("data/raw", exist_ok=True)

    # Step 4: download the file
    response = requests.get(url, timeout=300)

    # If something goes wrong, stop and show the error
    if response.status_code != 200:
        print("Download failed.")
        print("Status code:", response.status_code)
        print("First part of the message:")
        print(response.text[:300])
        return

    # Step 5: save the CSV file
    out_file = f"data/raw/hmda_{year}.csv"
    with open(out_file, "wb") as f:
        f.write(response.content)

    print("Saved file here:", out_file)


if __name__ == "__main__":
    main()
