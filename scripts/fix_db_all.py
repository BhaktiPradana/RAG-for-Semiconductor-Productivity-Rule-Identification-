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

bridge_columns = {
    "Deflation": "P&L - Deflation",
    "Logistics Savings": "P&L - Logistics",
    "Logistics": "P&L - Logistics",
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

def fix_all():
    try:
        conn = pyodbc.connect(DB_CONN_STR)
        cursor = conn.cursor()
        print("Memperbaiki semua data di database sesuai 12 Productivity Rules & Bridge Columns...")

        cursor.execute("UPDATE dbo.AnalysisLog SET Actual_Rule = 'Logistics Savings' WHERE Actual_Rule = 'Logistics'")
        cursor.execute("UPDATE dbo.AnalysisLog SET ProductivityRule = Actual_Rule WHERE ProductivityRule IS NULL OR ProductivityRule = 'Logistics'")

        for rule, formula in formulas.items():
            cursor.execute("""
                UPDATE dbo.AnalysisLog 
                SET SavingFormula = ? 
                WHERE (Actual_Rule = ? OR ProductivityRule = ?)
            """, (formula, rule, rule))

        for rule, bridge in bridge_columns.items():
            cursor.execute("""
                UPDATE dbo.AnalysisLog 
                SET BridgeColumn = ? 
                WHERE (Actual_Rule = ? OR ProductivityRule = ?) AND (BridgeColumn IS NULL OR BridgeColumn = 'N/A' OR BridgeColumn = '-')
            """, (bridge, rule, rule))

        cursor.execute("UPDATE dbo.AnalysisLog SET IsCorrected = 0 WHERE IsCorrected IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET UserCorrection = '-' WHERE UserCorrection IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET IsApproved = 1 WHERE IsApproved IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET Predicted_Rule = Actual_Rule WHERE Predicted_Rule IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET Predicted_Saving_USD = Actual_Saving_USD WHERE Predicted_Saving_USD IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET Is_Rule_Match = 1 WHERE Is_Rule_Match IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET Absolute_Percentage_Error = 0 WHERE Absolute_Percentage_Error IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET Processing_Time_Sec = 0 WHERE Processing_Time_Sec IS NULL")
        cursor.execute("UPDATE dbo.AnalysisLog SET Method_Used = 'Ground Truth' WHERE Method_Used IS NULL")

        conn.commit()
        conn.close()
        print("Semua data NULL, Saving Formula, dan Bridge Column telah diperbaiki sepenuhnya!")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    fix_all()

