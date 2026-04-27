
from concurrent.futures import ThreadPoolExecutor, as_completed

from scripts.fetch_dates import get_all_dates
from scripts.download import download_file
from scripts.transform import run as transform_run
from scripts.load import run as load_run


# ----------------------------
# PIPELINE STATS TRACKER
# ----------------------------
class PipelineStats:
    def __init__(self):
        self.total = 0

        self.downloaded = 0
        self.download_failed = 0

        self.transformed = 0
        self.transform_failed = 0

        self.loaded = 0
        self.load_failed = 0


# ----------------------------
# DOWNLOAD STAGE
# ----------------------------
def download_batch(dates, stats, max_workers=6):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(download_file, d): d for d in dates}

        for future in as_completed(futures):
            date = futures[future]
            try:
                future.result()
                stats.downloaded += 1
            except Exception as e:
                stats.download_failed += 1
                print(f"[DOWNLOAD FAILED] {date} -> {e}")


# ----------------------------
# TRANSFORM & LOAD STAGE (Combined for atomicity and speed)
# ----------------------------
def process_date(date, stats):
    try:
        # Transform
        transform_run(date)
        stats.transformed += 1
        
        # Load
        load_run(date)
        stats.loaded += 1
    except Exception as e:
        stats.transform_failed += 1
        stats.load_failed += 1
        print(f"[PROCESS FAILED] {date} -> {e}")

def process_batch(dates, stats, max_workers=4):
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = [executor.submit(process_date, d, stats) for d in dates]
        for future in as_completed(futures):
            future.result()


# ----------------------------
# MAIN PIPELINE
# ----------------------------
def main():
    print("Fetching available dates...")

    date_objects = get_all_dates()

    # ensure correct chronological order
    date_objects = sorted(date_objects, key=lambda x: x["dt"])

    raw_dates = [d["raw"] for d in date_objects]

    stats = PipelineStats()
    stats.total = len(raw_dates)

    print(f"Total files found: {stats.total}")

    # ----------------------------
    # DOWNLOAD
    # ----------------------------
    print("\nStarting DOWNLOAD stage...")
    download_batch(raw_dates, stats)

    # ----------------------------
    # TRANSFORM & LOAD
    # ----------------------------
    print("\nStarting TRANSFORM & LOAD stage...")
    process_batch(raw_dates, stats)

    # ----------------------------
    # FINAL SUMMARY
    # ----------------------------
    print("\n================ PIPELINE SUMMARY ================")
    print(f"Total files        : {stats.total}")

    print(f"\nDownloaded         : {stats.downloaded}")
    print(f"Download failed    : {stats.download_failed}")

    print(f"\nProcessed (T&L)    : {stats.loaded}")
    print(f"Process failed     : {stats.load_failed}")

    print("==================================================")


if __name__ == "__main__":
    main()