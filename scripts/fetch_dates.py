import requests
from datetime import datetime

GITHUB_API_URL = "https://api.github.com/repos/CSSEGISandData/COVID-19/contents/csse_covid_19_data/csse_covid_19_daily_reports"


def get_all_dates():
    response = requests.get(GITHUB_API_URL)
    data = response.json()

    dates = []

    for item in data:
        if item["name"].endswith(".csv"):

            raw = item["name"].replace(".csv", "")  # MM-DD-YYYY

            dt = datetime.strptime(raw, "%m-%d-%Y")

            display = dt.strftime("%d-%m-%Y")

            dates.append({
                "raw": raw,
                "dt": dt,
                "display": display
            })

    #  sort by actual date (critical)
    dates_sorted = sorted(dates, key=lambda x: x["dt"])

    return dates_sorted