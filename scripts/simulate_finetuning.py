import pyodbc
import os
import subprocess
import json
import sys

from dotenv import load_dotenv

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from rules import SYSTEM_RULES

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path=env_path)

DB_CONN_STR = os.getenv(
    "DB_CONNECTION_STRING", 
    "Driver={ODBC Driver 17 for SQL Server};Server=DESKTOP-ABQLQF1\\SQLEXPRESS;Database=ExcelitasCI;Trusted_Connection=yes;"
)

def get_ground_truth():
    data = []
    try:
        conn = pyodbc.connect(DB_CONN_STR)
        cursor = conn.cursor()
        query = """
            SELECT ProjectTitle, ProjectDescription, Actual_Rule, SavingFormula, BridgeColumn
            FROM dbo.AnalysisLog 
            WHERE Method_Used = 'Ground Truth'
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        for row in rows:
            data.append({
                'title': row[0] if row[0] else "Untitled",
                'description': row[1] if row[1] else "",
                'rule': row[2] if row[2] else "Unassigned",
                'formula': row[3] if row[3] else "-",
                'bridge': row[4] if row[4] else "-"
            })
        conn.close()
    except Exception as e:
        print(f"Error fetching ground truth: {e}")
    return data

def main():
    print("Mengekstrak Ground Truth dari MSSQL untuk bahan fine-tuning...")
    gt_data = get_ground_truth()
    if not gt_data:
        print("Data Ground Truth kosong atau gagal diambil.")
        return

    print(f"Berhasil mengekstrak {len(gt_data)} data. Menyusun JSONL dataset dan Modelfile...")
    data_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'data'))
    os.makedirs(data_dir, exist_ok=True)
    jsonl_path = os.path.join(data_dir, 'finetune_dataset.jsonl')
    with open(jsonl_path, 'w', encoding='utf-8') as f:
        for item in gt_data:
            record = {
                "messages": [
                    {"role": "user", "content": f"Title: {item['title']}\nDescription: {item['description']}\nOutput Kategori, Bridge Column, dan Estimasi Saving dalam format JSON array tunggal."},
                    {"role": "assistant", "content": json.dumps([{"productivity_rule": item['rule'], "bridge_column": item['bridge'], "explanation": "Berdasarkan rules domain Excelitas", "estimated_saving_formula": item['formula']}])}
                ]
            }
            f.write(json.dumps(record) + '\n')
    print(f"Dataset fine-tuning tersimpan di: {jsonl_path}")
    modelfile_path = os.path.join(data_dir, 'Modelfile')
    system_prompt = f"{SYSTEM_RULES}\n\nAnda adalah AI Expert untuk kategori proyek Continuous Improvement. Berikut adalah contoh data referensi (fine-tuned knowledge):\n\n"
    sample_size = min(15, len(gt_data))
    for i in range(sample_size):
        item = gt_data[i]
        system_prompt += f"Example {i+1}:\n"
        system_prompt += f"Input Title: {item['title']}\n"
        system_prompt += f"Input Description: {item['description']}\n"
        system_prompt += f"Expected JSON Output: {json.dumps([{'productivity_rule': item['rule'], 'bridge_column': item['bridge'], 'explanation': 'Trained instance', 'estimated_saving_formula': item['formula']}])}\n\n"
    modelfile_content = f"""FROM llama3:latest
SYSTEM \"\"\"
{system_prompt}
\"\"\"
"""
    with open(modelfile_path, 'w', encoding='utf-8') as f:
        f.write(modelfile_content)
    print("Modelfile berhasil dibuat. Membangun model Ollama 'llama3-finetuned-ci:latest'...")
    try:
        subprocess.run(["ollama", "create", "llama3-finetuned-ci:latest", "-f", modelfile_path], check=True)
        print("Model 'llama3-finetuned-ci:latest' berhasil dibuat (disimulasikan) dan siap digunakan!")
    except Exception as e:
        print(f"Gagal membangun model Ollama: {e}")

if __name__ == "__main__":
    main()
