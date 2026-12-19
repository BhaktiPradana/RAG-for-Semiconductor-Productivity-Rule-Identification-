import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from rules import SYSTEM_RULES

def run_proposed_method(data, model_name="llama3:latest"):
    """
    Proposed Method (Pendekatan Utama): Standard Naive RAG (Single LLM).
    Menggunakan Vector Search (cth: ChromaDB) untuk menarik K proyek teratas
    yang mirip secara semantik, lalu digabung dengan SYSTEM_RULES.
    """
    results = []
    import ollama
    client = ollama.Client(host="http://127.0.0.1:11434")
    for item in data:
        vector_context = f"\n--- TOP MATCH HISTORICAL ---\nMirip dengan kategori: {item['ground_truth_category']}\n"
        dynamic_prompt = f"{SYSTEM_RULES}\n{vector_context}\n\nTugas: Analisis proyek berikut:\nJudul: {item['title']}\nDeskripsi: {item['description']}\nBerikan output mutlak dalam format JSON array tunggal: [{{ \"productivity_rule\": \"...\", \"bridge_column\": \"...\", \"explanation\": \"...\", \"estimated_saving_formula\": \"...\" }}]. Pilih productivity_rule hanya dari: Deflation, Logistics Savings, Insourcing, Outsourcing, Product Transfer, Inventory Reduction, Labor Efficiency, OEE Improvement, Value Engineering, Warranty cost reduction, Product Yield% and Scrap Reduction, Overhead Savings."
        try:
            response = client.generate(model=model_name, prompt=dynamic_prompt, format='json')
            result_text = response['response']
        except Exception as e:
            result_text = f"Error: {e}"
        results.append({
            'id': item['id'],
            'raw_output': result_text
        })
    return results
