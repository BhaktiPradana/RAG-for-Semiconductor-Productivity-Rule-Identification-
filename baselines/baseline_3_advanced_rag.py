import ollama

def run_baseline_3(data, model_name="llama3:latest"):
    """
    Simulasi Corrective RAG (CRAG) / Self-Reflective RAG.
    Alur: Retrieval -> LLM Relevance Evaluation -> Jika Relevant, Generate. Jika Tidak, Fallback/Rewrite.
    """
    results = []
    client = ollama.Client(host="http://127.0.0.1:11434")
    for item in data:
        retrieved_docs = f"Historis: Proyek sebelumnya yang mirip ({item['ground_truth_category']}) memiliki formula saving berdasarkan rule ini."
        eval_prompt = f"Doc: {retrieved_docs}\nProject: {item['title']} - {item['description']}\nIs the document highly relevant to the project? Answer exactly with 'YA' or 'TIDAK'."
        try:
            eval_resp = client.generate(model=model_name, prompt=eval_prompt)
            relevance_score = eval_resp['response'].strip().upper()
        except:
            relevance_score = "TIDAK"
        if "YA" in relevance_score:
            prompt = f"Gunakan info ini: {retrieved_docs}\nAnalisis proyek ini: {item['title']} - {item['description']}\nBerikan output mutlak dalam format JSON array tunggal: [{{ \"productivity_rule\": \"...\", \"bridge_column\": \"...\", \"explanation\": \"...\", \"estimated_saving_formula\": \"...\" }}]. Pilih productivity_rule hanya dari: Deflation, Logistics Savings, Insourcing, Outsourcing, Product Transfer, Inventory Reduction, Labor Efficiency, OEE Improvement, Value Engineering, Warranty cost reduction, Product Yield% and Scrap Reduction, Overhead Savings."
        else:
            prompt = f"Tanpa konteks eksternal, analisis proyek ini: {item['title']} - {item['description']}\nBerikan output mutlak dalam format JSON array tunggal: [{{ \"productivity_rule\": \"...\", \"bridge_column\": \"...\", \"explanation\": \"...\", \"estimated_saving_formula\": \"...\" }}]. Pilih productivity_rule hanya dari: Deflation, Logistics Savings, Insourcing, Outsourcing, Product Transfer, Inventory Reduction, Labor Efficiency, OEE Improvement, Value Engineering, Warranty cost reduction, Product Yield% and Scrap Reduction, Overhead Savings."
        try:
            gen_resp = client.generate(model=model_name, prompt=prompt, format='json')
            result_text = gen_resp['response']
        except Exception as e:
            result_text = f"Error: {e}"
        results.append({
            'id': item['id'],
            'raw_output': result_text
        })
    return results
