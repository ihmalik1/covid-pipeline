import os
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_daily_reports"

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "data", "raw")

os.makedirs(OUTPUT_DIR, exist_ok=True)


def build_url(report_date_raw):
    return f"{BASE_URL}/{report_date_raw}.csv"


# ----------------------------
# SINGLE FILE DOWNLOAD (optimized)
# ----------------------------
def download_file(report_date_raw, session=None):

    file_path = os.path.join(OUTPUT_DIR, f"{report_date_raw}.csv")

    # Skip if already exists
    if os.path.exists(file_path):
        print(f"Skipped (exists): {report_date_raw}")
        return

    url = build_url(report_date_raw)

    try:
        s = session or requests
        response = s.get(url, timeout=10)

        if response.status_code == 200:
            with open(file_path, "wb") as f:
                f.write(response.content)
            print(f"Downloaded: {report_date_raw}")
        else:
            print(f"Failed: {report_date_raw} | Status: {response.status_code}")

    except Exception as e:
        print(f"Error downloading {report_date_raw}: {e}")


# ----------------------------
# PARALLEL DOWNLOAD
# ----------------------------
def download_bulk(dates, max_workers=10):

    print(f"Starting parallel download with {max_workers} workers...")

    with requests.Session() as session:
        with ThreadPoolExecutor(max_workers=max_workers) as executor:

            futures = [
                executor.submit(download_file, date, session)
                for date in dates
            ]

            for future in as_completed(futures):
                future.result()  # raises exception if any

    print("Download phase completed")