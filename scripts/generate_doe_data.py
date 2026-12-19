import pyodbc
import pandas as pd
import time
import re
import os
import sys

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from baselines.baseline_1_traditional import run_baseline_1
from baselines.baseline_2_lora import run_baseline_2
from baselines.baseline_3_advanced_rag import run_baseline_3
from baselines.baseline_4_multi_agent import run_baseline_4
from baselines.proposed_naive_rag import run_proposed_method

from dotenv import load_dotenv


env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path=env_path)


DB_CONN_STR = os.getenv(
    "DB_CONNECTION_STRING", 
    "Driver={ODBC Driver 17 for SQL Server};Server=DESKTOP-ABQLQF1\\SQLEXPRESS;Database=ExcelitasCI;Trusted_Connection=yes;"
)

def get_ground_truth_from_mssql():
    """Mengambil dataset validasi dari SSMS"""
    data = []
    try:
        conn = pyodbc.connect(DB_CONN_STR)
        cursor = conn.cursor()
        query = """
            SELECT Id, ProjectTitle, ProjectDescription, Actual_Rule, SavingFormula, Actual_Saving_USD 
            FROM dbo.AnalysisLog 
            WHERE Method_Used = 'Ground Truth'
        """
        cursor.execute(query)
        rows = cursor.fetchall()
        for row in rows:
            data.append({
                'id': row[0],
                'title': row[1] if row[1] else "Untitled",
                'description': row[2] if row[2] else "",
                'ground_truth_category': row[3] if row[3] else "Unassigned",
                'ground_truth_formula': row[4] if row[4] else "None",
                'ground_truth_saving': row[5] if row[5] else "0"
            })
        conn.close()
        return data
    except Exception as e:
        print(f"Gagal koneksi ke MSSQL: {e}")
        print("Menggunakan dummy data...")
        return [
            {'id': 1, 'title': 'Test A', 'description': 'desc A', 'ground_truth_category': 'Deflation', 'ground_truth_saving': 100},
            {'id': 2, 'title': 'Test B', 'description': 'desc B', 'ground_truth_category': 'Insourcing', 'ground_truth_saving': 200}
        ]

def calculate_accuracy(pred_rule, ground_truth_cat, pred_formula, ground_truth_formula):
    """Fungsi helper untuk cek akurasi LLM output dengan data aktual"""
    acc_cat = 1 if str(ground_truth_cat).lower().strip() == str(pred_rule).lower().strip() else 0
    import re
    gt_words = set(re.findall(r'[a-zA-Z]{3,}', str(ground_truth_formula).lower()))
    acc_saving = 0
    if len(gt_words) > 0:
        pred_words = set(re.findall(r'[a-zA-Z]{3,}', str(pred_formula).lower()))
        overlap = gt_words.intersection(pred_words)
        if len(overlap) >= len(gt_words) * 0.5: 
            acc_saving = 1
    else:
        if str(ground_truth_formula).lower().strip() in str(pred_formula).lower().strip():
            acc_saving = 1
    return acc_cat, acc_saving

def get_synthetic_data_for_doe():
    """Membuat project baru sebagai bahan DOE test untuk Baseline 2"""
    return [
        {
            'id': 1001,
            'title': 'Automated Optical Inspection (AOI) Machine Upgrade',
            'description': 'Upgrading the AOI machine software to reduce false reject rates by 15%, saving operator review time.',
            'ground_truth_category': 'Labor Efficiency',
            'ground_truth_formula': '(Old_Review_Time - New_Review_Time) * Operator_Rate * Volume',
            'ground_truth_saving': 5000
        },
        {
            'id': 1002,
            'title': 'Shift from Air Freight to Sea Freight for Component X',
            'description': 'Changing logistics mode for heavy component X from air to sea freight to reduce transportation costs.',
            'ground_truth_category': 'Logistics Savings',
            'ground_truth_formula': '(Air_Rate - Sea_Rate) * Weight',
            'ground_truth_saving': 12000
        },
        {
            'id': 1003,
            'title': 'In-house assembly of Sub-module Y',
            'description': 'Bringing the assembly of sub-module Y in-house instead of outsourcing to supplier Z.',
            'ground_truth_category': 'Insourcing',
            'ground_truth_formula': '(Supplier_Price - In_House_Cost) * Quantity',
            'ground_truth_saving': 25000
        },
        {
            'id': 1004,
            'title': 'Renegotiate contract for Raw Material A',
            'description': 'Negotiated a 5% price reduction for Raw Material A with the main supplier due to volume commitment.',
            'ground_truth_category': 'Deflation',
            'ground_truth_formula': '(Old_Price - New_Price) * Annual_Volume',
            'ground_truth_saving': 8000
        },
        {
            'id': 1005,
            'title': 'Yield Improvement on Line 3',
            'description': 'Optimized the curing profile on Line 3, reducing scrap rate from 4% to 2%.',
            'ground_truth_category': 'Product Yield% and Scrap Reduction',
            'ground_truth_formula': '(Old_Scrap_Rate - New_Scrap_Rate) * Production_Volume * Material_Cost',
            'ground_truth_saving': 15000
        },
        {
            'id': 1006,
            'title': 'Outsource Stamping Process to Supplier Z',
            'description': 'Due to bottleneck and zero in-house machine capacity, we are outsourcing stamping production to Supplier Z. Internal standard cost is $5.00/unit while supplier purchase price is $4.00/unit. Annual volume is 20000 units.',
            'ground_truth_category': 'Outsourcing',
            'ground_truth_formula': 'Scenario 1 (No Capacity): (Std Cost - Purchase Price) * Qty',
            'ground_truth_saving': 20000
        },
        {
            'id': 1007,
            'title': 'Warehouse Lease Termination',
            'description': 'Terminated lease for external warehouse 4, moving storage to internal facility to save overhead.',
            'ground_truth_category': 'Overhead Savings',
            'ground_truth_formula': 'Old_Lease_Cost - New_Lease_Cost',
            'ground_truth_saving': 50000
        },
        {
            'id': 1008,
            'title': 'Reducing Days of Supply for Raw Material B',
            'description': 'Implemented JIT delivery for RM B, reducing inventory from 45 days to 20 days.',
            'ground_truth_category': 'Inventory Reduction',
            'ground_truth_formula': '(Baseline_DOS - New_DOS) * Daily_COGS',
            'ground_truth_saving': 30000
        },
        {
            'id': 1009,
            'title': 'Transfer Production Line to Site B',
            'description': 'Relocating sensor assembly line from Site A to Site B for labor and operational arbitrage.',
            'ground_truth_category': 'Product Transfer',
            'ground_truth_formula': 'Total_Mfg_Cost_Site_A - Total_Mfg_Cost_Site_B',
            'ground_truth_saving': 120000
        },
        {
            'id': 1010,
            'title': 'OEE Optimization on Bottleneck Tester',
            'description': 'Improved uptime on final tester by 10%, adding 5000 units of capacity per month.',
            'ground_truth_category': 'OEE Improvement',
            'ground_truth_formula': '(Current_Qty - Baseline_Qty) * Contribution_Margin',
            'ground_truth_saving': 60000
        },
        {
            'id': 1011,
            'title': 'Redesign PCB Layout to remove connector',
            'description': 'Modified PCB design to eliminate the need for J1 connector, saving $0.50 per unit on material cost.',
            'ground_truth_category': 'Value Engineering',
            'ground_truth_formula': 'Sub-formula a (Redesign): (Baseline_Cost - Net_Cost) * Quantity',
            'ground_truth_saving': 10000
        },
        {
            'id': 1012,
            'title': 'Reduce Warranty returns by better screening',
            'description': 'Added final electrical test to prevent DOA failures in field, reducing rework costs.',
            'ground_truth_category': 'Warranty cost reduction',
            'ground_truth_formula': '(Old_Rework_Rate - New_Rework_Rate) * Rework_Cost * Volume',
            'ground_truth_saving': 45000
        },
        {
            'id': 1013,
            'title': 'Re-route Sea Freight via Hub',
            'description': 'Changed shipping lane from direct to hub-and-spoke via Taiwan, reducing cost per container by $400.',
            'ground_truth_category': 'Logistics Savings',
            'ground_truth_formula': '(Old_Lane_Cost - New_Lane_Cost) * Total_Containers',
            'ground_truth_saving': 20000
        },
        {
            'id': 1014,
            'title': 'Switch to locally sourced packaging',
            'description': 'Found a local supplier for carton boxes, reducing purchase price compared to last year.',
            'ground_truth_category': 'Deflation',
            'ground_truth_formula': '(Last_Year_Price - Actual_Price) * Volume',
            'ground_truth_saving': 8500
        },
        {
            'id': 1015,
            'title': 'In-house Molding for Plastic Housing',
            'description': 'Utilizing idle molding machine to produce housing internally instead of buying from Vendor C.',
            'ground_truth_category': 'Insourcing',
            'ground_truth_formula': '(Vendor_Price - Internal_VC) * Quantity',
            'ground_truth_saving': 32000
        }
    ]

def run_experiment():
    print("Mengekstrak data Ground Truth dari MSSQL...")
    mssql_data = get_ground_truth_from_mssql()
    print("Mengekstrak data sintetis baru sebagai bahan DOE...")
    synthetic_data = get_synthetic_data_for_doe()
    dataset = mssql_data[:10] + synthetic_data
    experiment_results = []
    methods = {
        "1_Traditional": run_baseline_1,
        "2_LoRA": run_baseline_2,
        "3_CRAG": run_baseline_3,
        "4_MultiAgent": run_baseline_4,
        "5_NaiveRAG": run_proposed_method
    }
    print(f"Menjalankan Eksperimen pada {len(dataset)} observasi...")
    try:
        conn = pyodbc.connect(DB_CONN_STR)
        cursor = conn.cursor()
        print("Menghapus data hasil eksperimen (train) sebelumnya di MSSQL...")
        cursor.execute("DELETE FROM dbo.AnalysisLog WHERE Method_Used != 'Ground Truth'")
        conn.commit()
    except Exception as e:
        print(f"Gagal koneksi untuk insert MSSQL: {e}")
        return
    run_order = 1
    for item in dataset:
        complexity = len(item['description'].split()) 
        for method_name, method_func in methods.items():
            start_time = time.time()
            result = method_func([item])[0] 
            end_time = time.time()
            latency = end_time - start_time
            import json
            import re
            raw_output = str(result.get('raw_output', result.get('predicted_category', '')))
            predicted_rule = "Unassigned"
            bridge_column = "-"
            predicted_saving_text = "-"
            try:
                json_match = re.search(r'\[\s*\{.*?\}\s*\]', raw_output, re.DOTALL)
                if json_match:
                    parsed_json = json.loads(json_match.group(0))
                else:
                    json_match = re.search(r'\{.*?\}', raw_output, re.DOTALL)
                    if json_match:
                        parsed_json = [json.loads(json_match.group(0))]
                    else:
                        parsed_json = []
                if isinstance(parsed_json, list) and len(parsed_json) > 0:
                    data_obj = parsed_json[0]
                    predicted_rule = data_obj.get("productivity_rule", "Unassigned")
                    bridge_column = data_obj.get("bridge_column", "-")
                    predicted_saving_text = (
                        data_obj.get("estimated_saving_formula")
                        or data_obj.get("formula_breakdown")
                        or "-"
                    )
            except Exception as e:
                print(f"Failed to parse JSON for item {item['id']}: {e}")
                if "productivity_rule" in raw_output:
                    try:
                        m = re.search(r'"productivity_rule"\s*:\s*"([^"]+)"', raw_output)
                        if m: predicted_rule = m.group(1)
                    except: pass
            predicted_rule = str(predicted_rule) if predicted_rule else "Unassigned"
            bridge_column = str(bridge_column)[:50] if bridge_column else "-" 
            predicted_saving_text = str(predicted_saving_text)[:200] if predicted_saving_text else "-"
            if predicted_rule == "Unassigned" and result.get('predicted_category'):
                predicted_rule = str(result.get('predicted_category'))
            predicted_saving = 0.0
            acc_cat, acc_saving = calculate_accuracy(
                predicted_rule, item['ground_truth_category'],
                predicted_saving_text, item['ground_truth_formula']
            )
            experiment_results.append({
                "Project Title": item['title'],
                "Actual Rule": item['ground_truth_category'],
                "Predicted Rule": predicted_rule,
                "Is Rule Match": "Yes" if acc_cat == 1 else "No",
                "Processing Time": round(latency, 4),
                "Method Used": method_name
            })
            try:
                cursor.execute("""
                    INSERT INTO AnalysisLog (
                        ProjectTitle, ProjectDescription, Actual_Rule, Actual_Saving_USD,
                        Predicted_Rule, Predicted_Saving_USD, Is_Rule_Match, Processing_Time_Sec, Method_Used, BridgeColumn
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    item['title'], item['description'], item['ground_truth_category'], item['ground_truth_saving'],
                    predicted_rule, predicted_saving, acc_cat, round(latency, 4), method_name, bridge_column
                ))
            except Exception as e:
                print(f"Error inserting to MSSQL: {e}")
            run_order += 1

    conn.commit()
    conn.close()

    df = pd.DataFrame(experiment_results)
    print("\nProses ekspor hasil (train) ke file terpisah untuk Minitab:")
    for method_name in methods.keys():
        df_method = df[df['Method Used'] == method_name]
        filename = f'doe_results_{method_name.lower()}.csv'
        output_file = os.path.join(os.path.dirname(__file__), '..', 'evaluation', filename)
        try:
            df_method.to_csv(output_file, index=False)
            print(f"- Tersimpan: {output_file}")
        except PermissionError:
            print(f"- GAGAL: {output_file} sedang dibuka di aplikasi lain (misal: Excel/Minitab). Harap tutup terlebih dahulu.")
    print("\nSeluruh Eksperimen & Export Selesai!")

if __name__ == "__main__":
    run_experiment()
