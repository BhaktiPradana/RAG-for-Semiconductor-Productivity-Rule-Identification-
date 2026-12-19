import customtkinter as ctk
import ollama
import sys
import os
import pyodbc 
from PIL import Image
import threading
from dotenv import load_dotenv

def resource_path(relative_path):
    """ Dapatkan path absolut ke resource, bekerja untuk dev dan PyInstaller """
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from rules import SYSTEM_RULES

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("AI CI Project Saving Recommender - Enterprise CI & Finance")
        self.geometry("700x850")
        env_path = resource_path('.env')
        load_dotenv(dotenv_path=env_path)
        self.db_conn_str = os.getenv(
            "DB_CONNECTION_STRING", 
            "Driver={SQL Server Native Client 11.0};Server=DESKTOP-ABQLQF1\\SQLEXPRESS;Database=ExcelitasCI;Trusted_Connection=yes;"
        )
        self.ollama_model = os.getenv("OLLAMA_MODEL", "llama3:latest")
        self.ollama_host = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
        self.init_database()

        logo_path = resource_path(os.path.join("images", "Logo_Excelitas.png"))
        if os.path.exists(logo_path):
            logo_image = ctk.CTkImage(light_image=Image.open(logo_path),
                                     dark_image=Image.open(logo_path),
                                     size=(250, 100)) 
            self.logo_label = ctk.CTkLabel(self, image=logo_image, text="")
            self.logo_label.pack(pady=(20, 10))
        else:
            self.header = ctk.CTkLabel(self, text="CONTINUOUS IMPROVEMENT AI", font=("Roboto", 26, "bold"), text_color="#E0E0E0")
            self.header.pack(pady=(25, 5))

        self.subheader = ctk.CTkLabel(self, text="AI PROJECT SAVING ANALYZER", font=("Roboto", 14, "italic"), text_color="#888888")
        self.subheader.pack(pady=(0, 25))
        self.input_frame = ctk.CTkFrame(self, fg_color="#242424", corner_radius=15)
        self.input_frame.pack(pady=10, padx=30, fill="x")

        self.label_title = ctk.CTkLabel(self.input_frame, text="Project Title", font=("Roboto", 13, "bold"), text_color="#A9B1D6")
        self.label_title.pack(anchor="w", padx=20, pady=(15, 0))
        self.entry_title = ctk.CTkEntry(self.input_frame, placeholder_text="Enter a clear and concise project title...", height=40, font=("Roboto", 13), corner_radius=8, border_width=1)
        self.entry_title.pack(padx=20, pady=(5, 15), fill="x")

        self.label_desc = ctk.CTkLabel(self.input_frame, text="Project Description", font=("Roboto", 13, "bold"), text_color="#A9B1D6")
        self.label_desc.pack(anchor="w", padx=20, pady=(0, 0))
        self.textbox_desc = ctk.CTkTextbox(self.input_frame, height=150, font=("Roboto", 13), corner_radius=8, border_width=1)
        self.textbox_desc.pack(padx=20, pady=(5, 15), fill="x")

        self.btn_analyze = ctk.CTkButton(self, text="✨ ANALYZE WITH AI", 
                                         command=self.proses_ai, 
                                         font=("Roboto", 15, "bold"), 
                                         height=50,
                                         corner_radius=10,
                                         fg_color="#1F6AA5",
                                         hover_color="#144870")
        self.btn_analyze.pack(pady=15)

        self.progress_bar = ctk.CTkProgressBar(self, width=400, height=8, corner_radius=5)
        self.progress_bar.set(0)
        self.progress_bar.pack(pady=(0, 10))
        self.progress_bar.pack_forget() 

        self.output_frame = ctk.CTkFrame(self, fg_color="#242424", corner_radius=15)
        self.output_frame.pack(pady=10, padx=30, fill="both", expand=True)

        self.label_res = ctk.CTkLabel(self.output_frame, text="💡 AI RECOMMENDATION", font=("Roboto", 14, "bold"), text_color="#3b8ed0")
        self.label_res.pack(pady=(15, 5))

        self.result_display = ctk.CTkTextbox(self.output_frame, fg_color="#1C1C1C", text_color="#50FA7B", font=("Consolas", 13), corner_radius=10, border_spacing=10)
        self.result_display.pack(pady=(0, 15), padx=20, fill="both", expand=True)

    def init_database(self):
        """Membuat tabel jika belum ada, disesuaikan dengan skema aktual Anda"""
        try:
            conn = pyodbc.connect(self.db_conn_str)
            cursor = conn.cursor()
            cursor.execute("""
                IF NOT EXISTS (SELECT * FROM sys.objects WHERE object_id = OBJECT_ID(N'[dbo].[AnalysisLog]') AND type in (N'U'))
                BEGIN
                    CREATE TABLE [dbo].[AnalysisLog] (
                        [Id] INT IDENTITY(1,1) PRIMARY KEY,
                        [ProjectTitle] NVARCHAR(255),
                        [ProjectDescription] NVARCHAR(MAX),
                        [ProductivityRule] NVARCHAR(100),
                        [BridgeColumn] NVARCHAR(MAX),
                        [SavingFormula] NVARCHAR(MAX),
                        [CreatedAt] DATETIME DEFAULT GETDATE(),
                        [IsCorrected] BIT DEFAULT 0,
                        [UserCorrection] NVARCHAR(MAX),
                        [IsApproved] BIT DEFAULT 0
                    )
                END
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"Database Init Warning: {e}")

    def get_past_logs(self):
        """Mengambil riwayat valid untuk referensi context AI"""
        context_str = "\n\n### REFERENSI DATA HISTORIS DARI DATABASE SSMS (PROJECT SEBELUMNYA):\n"
        try:
            conn = pyodbc.connect(self.db_conn_str)
            cursor = conn.cursor()
            query = """
                SELECT TOP 5 ProjectTitle, ProjectDescription, ProductivityRule, SavingFormula, UserCorrection 
                FROM dbo.AnalysisLog 
                ORDER BY CreatedAt DESC
            """
            cursor.execute(query)
            rows = cursor.fetchall()
            conn.close()
            if not rows:
                return ""
            for i, row in enumerate(rows):
                context_str += f"\n--- PROYEK HISTORIS VALID #{i+1} ---\n"
                context_str += f"Title: {row[0]}\n"
                context_str += f"Description: {row[1]}\n"
                context_str += f"Rule Terpilih: {row[2]}\n"
                context_str += f"Kalkulasi Finansial:\n{row[3]}\n"
                if row[4]: 
                    context_str += f"Catatan Koreksi User: {row[4]}\n"
            return context_str
        except Exception as e:
            print(f"Gagal mengambil data log dari SSMS: {e}")
            return ""

    def save_to_database(self, title, desc, ai_response):
        """Menyimpan output AI ke skema kolom tabel aktual"""
        try:
            import json
            import re
            productivity_rule = "Unassigned"
            bridge_column = "Unassigned"
            saving_formula = ai_response

            parsed_data = None
            try:
                json_match = re.search(r'\[\s*\{.*?\}\s*\]', ai_response, re.DOTALL)
                if json_match:
                    parsed_data = json.loads(json_match.group(0))
                else:
                    json_match = re.search(r'\{.*?\}', ai_response, re.DOTALL)
                    if json_match:
                        parsed_data = [json.loads(json_match.group(0))]
            except Exception:
                pass

            if isinstance(parsed_data, list) and len(parsed_data) > 0:
                first_item = parsed_data[0]
                productivity_rule = first_item.get("productivity_rule", "Unassigned")
                bridge_column = first_item.get("bridge_column", "-")
                saving_formula = (
                    first_item.get("estimated_saving_formula")
                    or first_item.get("formula_breakdown")
                    or ai_response
                )
            else:
                for line in ai_response.split('\n'):
                    if line.startswith("KATEGORI:"):
                        productivity_rule = line.replace("KATEGORI:", "").strip()
                        break

            conn = pyodbc.connect(self.db_conn_str)
            cursor = conn.cursor()
            query = """
                INSERT INTO dbo.AnalysisLog 
                (ProjectTitle, ProjectDescription, ProductivityRule, BridgeColumn, SavingFormula, IsApproved) 
                VALUES (?, ?, ?, ?, ?, ?)
            """
            cursor.execute(
                query, 
                (title, desc, productivity_rule, bridge_column, saving_formula, 0)
            )
            conn.commit()
            conn.close()
            print("Data berhasil disinkronisasi ke skema database aktual SSMS.")
        except Exception as e:
            print(f"Gagal menyimpan data ke SSMS: {e}")

    def _update_ui_result(self, is_error, message):
        self.result_display.delete("1.0", "end")
        self.result_display.insert("end", message)
        self.progress_bar.stop()
        self.progress_bar.pack_forget()
        self.btn_analyze.configure(state="normal", text="✨ ANALYZE WITH AI")

    def _proses_ai_thread(self, title, desc):
        try:
            historical_context = self.get_past_logs()
            DYNAMIC_RULES = SYSTEM_RULES + historical_context
            client = ollama.Client(host=self.ollama_host)
            response = client.generate(
                model=self.ollama_model, 
                system=DYNAMIC_RULES, 
                prompt=f"Project Title: {title}\nDescription: {desc}",
                format='json'
            )
            ai_result = response['response']
            self.after(0, self._update_ui_result, False, ai_result)
            self.save_to_database(title, desc, ai_result)
        except Exception as e:
            error_msg = f"❌ Error Sistem!\nDetail: {str(e)}"
            self.after(0, self._update_ui_result, True, error_msg)

    def proses_ai(self):
        title = self.entry_title.get()
        desc = self.textbox_desc.get("1.0", "end-1c")

        if not title.strip() or not desc.strip():
            self.result_display.delete("1.0", "end")
            self.result_display.insert("end", "⚠️ Error: Please provide both Title and Description.")
            return

        self.btn_analyze.configure(state="disabled", text="⏳ THINKING...")
        self.progress_bar.pack(pady=(0, 10)) 
        self.progress_bar.configure(mode="indeterminate")
        self.progress_bar.start()
        self.result_display.delete("1.0", "end")
        self.result_display.insert("end", "Mengambil referensi historis dari SSMS dan menganalisis...")
        self.update()

        thread = threading.Thread(target=self._proses_ai_thread, args=(title, desc))
        thread.daemon = True
        thread.start()

if __name__ == "__main__":
    app = App()
    app.mainloop()