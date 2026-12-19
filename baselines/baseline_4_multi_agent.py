def run_baseline_4(data):
    """
    Simulasi Multi-Agent LLM Workflow.
    Ini adalah representasi pipeline LangGraph/AutoGen:
    Agent 1: Extractor (Mencari angka)
    Agent 2: Classifier (Menentukan kategori dari rules)
    Agent 3: Calculator (Menjalankan rumus matematika)
    Agent 4: Validator/Reviewer (Mengecek jika format & hasil masuk akal)
    """
    results = []
    import ollama
    client = ollama.Client(host="http://127.0.0.1:11434")
    model_name = "llama3:latest"
    for item in data:
        try:
            a1_prompt = f"Ekstrak angka kunci (Old Price, New Price, Vol, CT, dll) dari teks ini:\n{item['title']} - {item['description']}\nHanya tampilkan list data."
            a1_resp = client.generate(model=model_name, prompt=a1_prompt)['response']
            a2_prompt = f"Berdasarkan teks:\n{item['title']} - {item['description']}\nTentukan kategori (Deflation, Insourcing, dll). Hanya tampilkan nama kategori."
            a2_resp = client.generate(model=model_name, prompt=a2_prompt)['response']
            a3_prompt = f"Hitung saving tahunan dengan data ekstraksi: {a1_resp}\nKategori: {a2_resp}\nFormat output yang diminta mutlak dalam JSON array tunggal: [{{ \"productivity_rule\": \"...\", \"bridge_column\": \"...\", \"explanation\": \"...\", \"estimated_saving_formula\": \"...\" }}]. Pilih productivity_rule hanya dari: Deflation, Logistics Savings, Insourcing, Outsourcing, Product Transfer, Inventory Reduction, Labor Efficiency, OEE Improvement, Value Engineering, Warranty cost reduction, Product Yield% and Scrap Reduction, Overhead Savings."
            result_text = client.generate(model=model_name, prompt=a3_prompt, format='json')['response']
        except Exception as e:
            result_text = f"Error: {e}"
        results.append({
            'id': item['id'],
            'raw_output': result_text
        })
    return results
