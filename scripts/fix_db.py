import pyodbc
from dotenv import load_dotenv
import os

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path=env_path)
DB_CONN_STR = os.getenv("DB_CONNECTION_STRING")

try:
    conn = pyodbc.connect(DB_CONN_STR)
    cursor = conn.cursor()
    print("Menghapus data eksperimen yang gagal (Actual_Rule = 'Unassigned')...")
    cursor.execute("DELETE FROM dbo.AnalysisLog WHERE Method_Used IS NOT NULL AND Actual_Rule = 'Unassigned'")
    print("Memperbaiki kolom ProductivityRule yang NULL menjadi nilai Actual_Rule...")
    cursor.execute("UPDATE dbo.AnalysisLog SET ProductivityRule = Actual_Rule WHERE ProductivityRule IS NULL")
    print("Memperbaiki kolom SavingFormula yang NULL menjadi nilai Actual_Saving_USD...")
    cursor.execute("UPDATE dbo.AnalysisLog SET SavingFormula = CAST(Actual_Saving_USD AS NVARCHAR(50)) WHERE SavingFormula IS NULL")
    conn.commit()
    cursor.execute("SELECT COUNT(*) FROM dbo.AnalysisLog")
    count = cursor.fetchone()[0]
    print(f"Total baris saat ini setelah dibersihkan: {count}")
    conn.close()
    print("Database berhasil diperbaiki!")
except Exception as e:
    print(f"Error: {e}")
