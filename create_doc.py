from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

doc = Document()

# Title Style
title = doc.add_heading('COVID-19 Pipeline: Complete Line-by-Line Guide', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph("This document provides a beginner-friendly, line-by-line explanation of how the COVID-19 Data Pipeline works. We will follow the logic from the very start to the very end.")

# --- 1. THE START ---
doc.add_heading('1. The Starting Point: main.py', level=1)
doc.add_paragraph("In Python, every script starts from the bottom. Look for the 'if __name__ == \"__main__\":' block.")

table = doc.add_table(rows=1, cols=2)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = 'Line / Code'
hdr_cells[1].text = 'What it does and Why'

# Main Execution flow
data = [
    ("if __name__ == '__main__':", "This is the 'Start Button'. When you run 'python main.py', Python looks for this line to begin."),
    ("main()", "This line calls the 'main' function above it, which holds the roadmap for the whole project."),
    ("date_objects = get_all_dates()", "First step! It calls a scout (fetch_dates.py) to go to GitHub and find a list of all available files. It stores them in 'date_objects'."),
    ("sorted(date_objects...)", "This organizes the list by actual date (Jan 2020 first) so the data is processed in order."),
    ("stats = PipelineStats()", "Creates a 'Scoreboard' to keep track of how many downloads and loads succeed or fail."),
    ("download_batch(raw_dates, stats)", "It hands the list of dates to 'download_batch'. This starts the first stage of work."),
    ("process_batch(raw_dates, stats)", "This is the big one. It hands the dates to the 'Transform & Load' stage to clean and save them to the database.")
]

for code, desc in data:
    row_cells = table.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = desc

# --- 2. FETCH DATES ---
doc.add_heading('2. The Scout: scripts/fetch_dates.py', level=1)
doc.add_paragraph("This script is called first by main.py to see what work needs to be done.")

table2 = doc.add_table(rows=1, cols=2)
table2.style = 'Table Grid'
table2.rows[0].cells[0].text = 'Line / Code'
table2.rows[0].cells[1].text = 'Explanation'

data2 = [
    ("requests.get(URL)", "It sends a message to the GitHub website asking for the contents of the COVID folder."),
    ("for item in data:", "It loops through everything GitHub sent back (files, folders, etc.)."),
    ("if name.endswith('.csv'):", "It ignores everything except the actual data files (the CSVs)."),
    ("dates.append({...})", "It creates a small dictionary for each date containing the 'raw' name (01-22-2020) and a Python 'date' object for sorting.")
]

for code, desc in data2:
    row_cells = table2.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = desc

# --- 3. DOWNLOAD ---
doc.add_heading('3. The Courier: scripts/download.py', level=1)
doc.add_paragraph("Called by main.py after it has the list of dates.")

table3 = doc.add_table(rows=1, cols=2)
table3.style = 'Table Grid'
table3.rows[0].cells[0].text = 'Line / Code'
table3.rows[0].cells[1].text = 'Explanation'

data3 = [
    ("os.path.exists(file_path)", "Crucial! It checks if the file is already on your computer. If yes, it skips it to save time."),
    ("requests.get(url)", "It downloads the raw CSV from the internet."),
    ("with open(path, 'wb') as f:", "It opens a new file on your hard drive and writes the downloaded data into it."),
    ("ThreadPoolExecutor(max_workers=6)", "This creates 6 'workers' (threads). Instead of downloading 1 by 1, it downloads 6 files at the same time.")
]

for code, desc in data3:
    row_cells = table3.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = desc

# --- 4. TRANSFORM ---
doc.add_heading('4. The Chef: scripts/transform.py', level=1)
doc.add_paragraph("This is called by process_date in main.py. It cleans the 'dirty' raw data.")

table4 = doc.add_table(rows=1, cols=2)
table4.style = 'Table Grid'
table4.rows[0].cells[0].text = 'Line / Code'
table4.rows[0].cells[1].text = 'Explanation'

data4 = [
    ("pd.read_csv(raw_path)", "It uses the 'Pandas' library to open the raw file like an Excel spreadsheet in memory."),
    ("df.columns = ...str.lower()", "It makes all column names lowercase (e.g., 'Province' becomes 'province') so the code is consistent."),
    ("rename_map = {...}", "Translates old 2020 names into new 2023 names so the pipeline doesn't get confused by history."),
    ("if 'combined_key' not in df:", "If the file is from early 2020 and missing an ID, the code builds one by merging the State and Country names."),
    ("dim_df = df[dim_cols].drop_duplicates()", "It picks out location columns and removes duplicates. This creates the 'Dimension' (Where)."),
    ("fact_df = df[fact_cols]", "It picks out the case numbers and dates. This creates the 'Fact' (What/When)."),
    ("to_csv(dim_file)", "It saves the cleaned data as a new, date-specific CSV file in data/processed/.")
]

for code, desc in data4:
    row_cells = table4.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = desc

# --- 5. LOAD ---
doc.add_heading('5. The Banker: scripts/load.py', level=1)
doc.add_paragraph("The final step. It moves data from the processed CSVs into the PostgreSQL Database.")

table5 = doc.add_table(rows=1, cols=2)
table5.style = 'Table Grid'
table5.rows[0].cells[0].text = 'Line / Code'
table5.rows[0].cells[1].text = 'Explanation'

data5 = [
    ("create_engine(...)", "This creates the 'pipe' that connects Python to your PostgreSQL database."),
    ("astype(int)", "Very important! It converts numbers like '1.0' into '1' so the database doesn't reject them."),
    ("while attempt < retries:", "A safety loop. If the database is busy (deadlock), it waits a moment and tries again (up to 3 times)."),
    ("CREATE TEMP TABLE (LIKE dim_location)", "It creates a 'scratchpad' table in the database to hold data temporarily."),
    ("INSERT ... ON CONFLICT", "This is the 'UPSERT'. It adds new locations or updates old ones, ensuring we never have duplicates."),
    ("cursor.copy_expert(...)", "The fastest way to load data. It 'streams' the entire CSV file into the database in one go.")
]

for code, desc in data5:
    row_cells = table5.add_row().cells
    row_cells[0].text = code
    row_cells[1].text = desc

doc.save('COVID_PIPELINE_BEGINNERS_GUIDE.docx')
print("Successfully created COVID_PIPELINE_BEGINNERS_GUIDE.docx")
