import pyodbc
from dotenv import load_dotenv
import os

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path=env_path)
DB_CONN_STR = os.getenv("DB_CONNECTION_STRING")

# 12 Productivity Rules according to official Finance CI Guidelines
formulas = {
    "Deflation": "(Last Year Purchase Price - Actual Purchase Price) * Actual Annual Qty",
    "Logistics Savings": "(Baseline Logistics Cost/Unit - Current Logistics Cost/Unit) * Annual Units Shipped",
    "Logistics": "(Baseline Logistics Cost/Unit - Current Logistics Cost/Unit) * Annual Units Shipped",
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

def update_db_formulas():
    try:
        conn = pyodbc.connect(DB_CONN_STR)
        cursor = conn.cursor()
        print("Memperbaiki SavingFormula di tabel AnalysisLog sesuai 12 Productivity Rules...")
        for rule, formula in formulas.items():
            cursor.execute("""
                UPDATE dbo.AnalysisLog 
                SET SavingFormula = ? 
                WHERE (ProductivityRule = ? OR Actual_Rule = ?) AND (Method_Used IS NULL OR Method_Used = 'Ground Truth')
            """, (formula, rule, rule))
            
        cursor.execute("SELECT COUNT(*) FROM dbo.AnalysisLog WHERE SavingFormula IS NOT NULL")
        updated_count = cursor.fetchone()[0]
        conn.commit()
        conn.close()
        print(f"SavingFormula untuk seluruh 12 rules berhasil diperbarui! (Total terupdate: {updated_count})")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    update_db_formulas()

