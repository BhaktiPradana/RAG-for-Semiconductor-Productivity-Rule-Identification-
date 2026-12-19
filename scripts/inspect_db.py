import pyodbc, os
from dotenv import load_dotenv

load_dotenv(dotenv_path='a:\\Document\\Conference\\FEIA 2026 (The 2026 International Symposium on Frontier of Engineering and Industrial Applications)\\ResearchApps\\ProjectSavingAI\\.env')

conn = pyodbc.connect(os.getenv('DB_CONNECTION_STRING'))
cursor = conn.cursor()

cursor.execute("SELECT COLUMN_NAME, DATA_TYPE FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_NAME='AnalysisLog'")
for row in cursor.fetchall():
    print(f"{row.COLUMN_NAME}: {row.DATA_TYPE}")

print("\n--- FIRST ROW OF GROUND TRUTH ---")
cursor.execute("SELECT TOP 1 * FROM dbo.AnalysisLog WHERE Method_Used = 'Ground Truth'")
columns = [column[0] for column in cursor.description]
row = cursor.fetchone()
if row:
    for col, val in zip(columns, row):
        print(f"{col}: {val}")

conn.close()
