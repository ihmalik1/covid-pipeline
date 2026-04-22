import os
import requests

BASE_URL = "https://raw.githubusercontent.com/CSSEGISandData/COVID-19/master/csse_covid_19_data/csse_covid_19_daily_reports"

# Get project root dynamically
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

date_str = "01-01-2021"
def build_url(date_str):
    return f"{BASE_URL}/{date_str}.csv"


def download_file(date_str):
    url = build_url(date_str)

    output_dir = os.path.join(BASE_DIR, "data", "raw")
    os.makedirs(output_dir, exist_ok=True)

    file_path = os.path.join(output_dir, f"{date_str}.csv")

    response = requests.get(url)

    if response.status_code == 200:
        with open(file_path, "wb") as f:
            f.write(response.content)
        print(f"Downloaded successfully: {file_path}")
    else:
        print(f"Failed to download data for {date_str}")


if __name__ == "__main__":
    download_file(date_str)