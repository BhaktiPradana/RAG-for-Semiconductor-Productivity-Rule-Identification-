import ollama

def run_baseline_2(data, model_name="llama3-finetuned-ci:latest"):
    """
    Simulasi mengeksekusi model LLM yang sudah di fine-tune khusus (LoRA).
    Pada baseline ini, prompt sangat minim dan TANPA Retrieval (RAG) maupun sistem rules yang kompleks,
    karena pengetahuan domain sudah di-'bakar' (baked-in) ke dalam bobot model.
    """
    results = []
    client = ollama.Client(host="http://127.0.0.1:11434")
    for item in data:
        prompt = f"Title: {item['title']}\nDescription: {item['description']}\nOutput Kategori, Bridge Column, dan Estimasi Saving dalam format JSON array tunggal: [{{ \"productivity_rule\": \"...\", \"bridge_column\": \"...\", \"explanation\": \"...\", \"estimated_saving_formula\": \"...\" }}]"
        try:
            response = client.generate(
                model=model_name, 
                prompt=prompt,
                format='json' 
            )
            result_text = response['response']
            import json
            parsed_data = json.loads(result_text)
            if isinstance(parsed_data, list) and len(parsed_data) > 0:
                predicted_category = parsed_data[0].get('productivity_rule', 'Unassigned')
            elif isinstance(parsed_data, dict):
                predicted_category = parsed_data.get('productivity_rule', 'Unassigned')
            else:
                predicted_category = 'Unassigned'
        except Exception as e:
            result_text = f"Error: {e}"
            predicted_category = "Error"    
        results.append({
            'id': item['id'],
            'raw_output': result_text,
            'predicted_category': predicted_category
        })
    return results
