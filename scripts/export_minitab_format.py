import os
import pandas as pd
import pyodbc
from dotenv import load_dotenv

env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '.env'))
load_dotenv(dotenv_path=env_path)
DB_CONN_STR = os.getenv("DB_CONNECTION_STRING")

def export_minitab():
    print("Mengekstrak data dari MSSQL untuk Minitab Worksheet...")
    conn = pyodbc.connect(DB_CONN_STR)
    query = """
        SELECT ProjectTitle, Actual_Rule, Predicted_Rule, Is_Rule_Match, Processing_Time_Sec, Method_Used 
        FROM dbo.AnalysisLog 
        WHERE Method_Used != 'Ground Truth' AND Method_Used IS NOT NULL
    """
    df = pd.read_sql(query, conn)
    conn.close()

    if df.empty:
        print("Tidak ada data eksperimen di database.")
        return

    eval_dir = os.path.join(os.path.dirname(__file__), '..', 'evaluation')
    os.makedirs(eval_dir, exist_ok=True)

    stacked_file = os.path.join(eval_dir, 'minitab_stacked_all.csv')
    df.to_csv(stacked_file, index=False)
    print(f"[1] Berhasil diekspor: {stacked_file} (Format Stacked/Gabungan)")

    df_paired = df[df['Method_Used'].isin(['1_Traditional', '5_NaiveRAG'])]
    if not df_paired.empty:
        pivot_acc = df_paired.pivot(index='ProjectTitle', columns='Method_Used', values='Is_Rule_Match').reset_index()
        pivot_acc.rename(columns={
            '1_Traditional': 'Acc_1_Traditional',
            '5_NaiveRAG': 'Acc_5_NaiveRAG'
        }, inplace=True)
        pivot_lat = df_paired.pivot(index='ProjectTitle', columns='Method_Used', values='Processing_Time_Sec').reset_index()
        pivot_lat.rename(columns={
            '1_Traditional': 'Lat_1_Traditional',
            '5_NaiveRAG': 'Lat_5_NaiveRAG'
        }, inplace=True)
        df_wide = pd.merge(pivot_acc, pivot_lat, on='ProjectTitle')
        paired_file = os.path.join(eval_dir, 'minitab_paired_b1_vs_b5.csv')
        df_wide.to_csv(paired_file, index=False)
        print(f"[2] Berhasil diekspor: {paired_file} (Format Wide untuk Paired T-Test/McNemar)")
    else:
        print("Data untuk Baseline 1 dan 5 tidak lengkap untuk format Paired.")
    print("\n[3] Mengekspor data eksperimen secara terpisah untuk tiap Baseline...")
    for method_name in df['Method_Used'].unique():
        df_method = df[df['Method_Used'] == method_name]
        filename = f'doe_results_{method_name.lower()}.csv'
        output_file = os.path.join(eval_dir, filename)
        try:
            df_method.to_csv(output_file, index=False)
            print(f"- Berhasil diekspor: {output_file}")
        except PermissionError:
            print(f"GAGAL: {output_file} sedang dibuka di Excel/Minitab. Harap tutup file tersebut.")

if __name__ == "__main__":
    export_minitab()
