# RAG for Semiconductor Productivity Rule Identification & CI Saving Recommender

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/LLM-Ollama%20%2F%20LLaMA%203-111827)](#)
[![SQL Server](https://img.shields.io/badge/SQL%20Server-pyodbc-CC2927?logo=microsoftsqlserver&logoColor=white)](https://www.microsoft.com/sql-server)
[![Applied AI](https://img.shields.io/badge/Domain-Semiconductor%20%26%20CI%20AI-0A66C2)](#)

An applied AI research and enterprise desktop application combining **Retrieval-Augmented Generation (RAG)**, **local LLMs (Ollama / LLaMA 3)**, and **LoRA fine-tuning** to identify semiconductor productivity rules and recommend **Continuous Improvement (CI) financial cost-saving** classifications.

## Key Features

- **AI CI Project Saving Recommender (`ProjectSavingAI.py`)**: Dark-mode CustomTkinter desktop application connected to SQL Server (`pyodbc`) and local Ollama inference, guided by enterprise CI & Finance domain rules (`rules.py`).
- **LoRA Fine-Tuning & Experimentation (`scripts/train_lora.py`, `scripts/simulate_finetuning.py`)**: Pipeline for adapting domain-specific language models on semiconductor and CI productivity datasets.
- **Statistical & Financial Validation**:
  - Design of Experiments (DOE) data generation (`scripts/generate_doe_data.py`) & Minitab export (`scripts/export_minitab_format.py`)
  - Inter-rater agreement calculation (`scripts/calculate_inter_rater_agreement.py`)
  - Financial accuracy evaluation (`scripts/evaluate_financial_accuracy.py`)

## Getting Started

1. Ensure **Ollama** is running locally with `llama3:latest` (or configure `OLLAMA_MODEL` / `OLLAMA_HOST` in `.env`).
2. Configure your SQL Server connection string in `.env` (`DB_CONNECTION_STRING`).
3. Install dependencies and launch the application:
   ```bash
   python ProjectSavingAI.py
   ```