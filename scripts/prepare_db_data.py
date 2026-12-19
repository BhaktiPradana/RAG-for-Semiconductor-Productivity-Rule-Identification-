import pyodbc
import pandas as pd
import os
import re
from dotenv import load_dotenv

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path=env_path)

DB_CONN_STR = os.getenv("DB_CONNECTION_STRING")

formulas = {
    "Deflation": "(Last Year Purchase Price - Actual Purchase Price) * Actual Annual Qty",
    "Logistics Savings": "(Baseline Logistics Cost/Unit - Current Logistics Cost/Unit) * Annual Units Shipped",
    "Insourcing": "(External Purchase Price/Unit - Internal Variable Cost/Unit) * Annual Qty Produced",
    "Outsourcing": "Scenario 1 (No Capacity): (Std Cost - Purchase Price) * Qty | Scenario 2 (Free Capacity): (Variable Cost - Purchase Price) * Qty",
    "Product Transfer": "Total Manufacturing Cost Site A - Total Manufacturing Cost Site B (At specific volume)",
    "Inventory Reduction": "(Baseline DOS - New DOS) * Average Daily COGS",
    "Labor Efficiency": "(Baseline Hours/Unit - Current Hours/Unit) * Annual Units * Burdened Labor Rate",
    "OEE Improvement": "(Current Quantity - Baseline Quantity) * Contribution Margin/Unit",
    "Value Engineering": "Sub-formula a (Redesign): (Baseline Material Cost - Net New Material Cost) * Annual Qty | Sub-formula b (Usage Reduction): (Baseline Usage - New Usage) * Cost/Unit * Annual Qty Produced",
    "Warranty cost reduction": "[(Baseline Occurrence % - Current Occurrence %) * Baseline Cost to Rework/Replace * Current Volume] + [(Baseline Cost to Rework/Replace - Current Cost to Rework/Replace) * Baseline Occurrence % * Current Volume]",
    "Product Yield% and Scrap Reduction": "((1 / Baseline Yield) - (1 / Current Yield)) * Units Produced * Unyielded Variable Cost/Unit",
    "Overhead Savings": "Previous Year Historical Cost - Current Actual Cost"
}

bridge_columns = {
    "Deflation": "P&L - Deflation",
    "Logistics Savings": "P&L - Logistics",
    "Insourcing": "P&L - Insourcing",
    "Outsourcing": "P&L - Outsourcing",
    "Product Transfer": "Product Transfers",
    "Inventory Reduction": "Inventory (Non-P&L)",
    "Labor Efficiency": "P&L - DL",
    "OEE Improvement": "Volume @ Contr Mgn",
    "Value Engineering": "P&L - Value Eng",
    "Warranty cost reduction": "P&L - Warranty",
    "Product Yield% and Scrap Reduction": "P&L - Yield",
    "Overhead Savings": "P&L - Overhead"
}

def assign_rule(title, desc):
    text = (str(title) + " " + str(desc)).lower()
    if "transfer" in text or "salem" in text or "relocat" in text:
        return "Product Transfer"
    elif "inventory" in text or "dos" in text or "days of supply" in text:
        return "Inventory Reduction"
    elif "warranty" in text or "doa" in text or "field return" in text:
        return "Warranty cost reduction"
    elif "yield" in text or "scrap" in text:
        return "Product Yield% and Scrap Reduction"
    elif "overhead" in text or "utility" in text or "solar" in text or "kwh" in text or "water conservation" in text or "compressor" in text or "chiller" in text or "lease" in text:
        return "Overhead Savings"
    elif "courier" in text or "shipment" in text or "logistic" in text or "freight" in text:
        return "Logistics Savings"
    elif "insourc" in text or "inhouse" in text or "in-house" in text:
        return "Insourcing"
    elif "outsourc" in text:
        return "Outsourcing"
    elif "deflation" in text or "negotiation" in text:
        return "Deflation"
    elif "labor" in text or "dl " in text or "hr/" in text or "min/" in text or "automate" in text or "rpa" in text:
        return "Labor Efficiency"
    elif "oee" in text or "bottleneck" in text or "uptime" in text:
        return "OEE Improvement"
    else:
        return "Value Engineering"

def prepare_db():
    tsv_file = os.path.join(os.path.dirname(__file__), '..', 'data', 'raw_data.tsv')
    df = pd.read_csv(tsv_file, sep='\t')
    conn = pyodbc.connect(DB_CONN_STR)
    cursor = conn.cursor()
    print("Mereset tabel AnalysisLog (menghapus data lama)...")
    cursor.execute("DELETE FROM AnalysisLog")
    conn.commit()
    print("Memasukkan data baru dari dataset pengguna sesuai 12 Productivity Rules...")
    for index, row in df.iterrows():
        title = row['Project Name/Description']
        desc = row['Long description']
        rule = assign_rule(title, desc)
        formula = formulas.get(rule, "Unknown Formula")
        bridge = bridge_columns.get(rule, "N/A")
        saving_str = str(row.iloc[-1])
        saving_val = re.sub(r'[^\d.-]', '', saving_str)
        try:
            saving_val = float(saving_val)
        except:
            saving_val = 0.0
        cursor.execute("""
            INSERT INTO AnalysisLog (
                ProjectTitle, ProjectDescription, Actual_Rule, ProductivityRule,
                SavingFormula, BridgeColumn, Actual_Saving_USD, Predicted_Rule,
                Predicted_Saving_USD, Is_Rule_Match, Method_Used
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'Ground Truth')
        """, (title, desc, rule, rule, formula, bridge, saving_val, rule, saving_val))
    conn.commit()
    cursor.execute("SELECT Actual_Rule, COUNT(*) as c FROM AnalysisLog GROUP BY Actual_Rule")
    dist = cursor.fetchall()
    print("\nDistribusi Productivity Rule di Database:")
    for d in dist:
        print(f"- {d[0]}: {d[1]} data")
    conn.close()
    print("\nDatabase siap digunakan untuk DOE!")

if __name__ == "__main__":
    prepare_db()
