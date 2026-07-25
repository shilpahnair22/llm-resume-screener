# 🧠 LLM-Powered Resume Screening System

A local LLM-based system that scores resumes (0–100) against job descriptions,
identifies missing skills, and generates an explanation — all running on your
own machine via [Ollama](https://ollama.com), with a Streamlit UI.

## Features
- Upload a resume (PDF / DOCX / TXT) or paste text directly
- Paste any job description
- Get back a structured JSON result:
  - `score` (0–100)
  - `missing_skills`
  - `matched_skills`
  - `explanation`
- Clean Streamlit interface with score gauge and skill breakdown
- 100% local inference — no API keys, no data leaves your machine

## Project Structure
```
resume-screening-llm/
├── app.py              # Streamlit UI
├── llm_scorer.py        # Talks to local LLM (Ollama), returns structured JSON
├── resume_parser.py     # Extracts text from PDF/DOCX/TXT resumes
├── requirements.txt
└── README.md
```

## Setup (VS Code)

### 1. Clone / open the folder in VS Code
Open the `resume-screening-llm` folder in VS Code.

### 2. Create a virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Install Ollama and pull a model
Download Ollama from https://ollama.com, then run:
```bash
ollama pull llama3.1
```
(You can substitute a smaller/faster model like `phi3` or `mistral` if your
machine has limited RAM/GPU.)

Make sure the Ollama service is running (it usually starts automatically after
installation; otherwise run `ollama serve`).

### 5. Run the app
```bash
streamlit run app.py
```
This opens the app in your browser at `http://localhost:8501`.

## How It Works
1. **Resume parsing** — `resume_parser.py` extracts raw text from the uploaded
   PDF/DOCX/TXT file using `pdfplumber` / `python-docx`.
2. **LLM scoring** — `llm_scorer.py` builds a structured prompt containing the
   job description and resume text, sends it to the local LLM via Ollama's
   REST API, and parses the model's JSON response.
3. **UI** — `app.py` renders the results: score, matched skills, missing
   skills, and a written explanation.

## Possible Extensions (good talking points for interviews)
- Batch-score multiple resumes against one job description and rank them
- Add a database (SQLite) to store past evaluations
- Add authentication for a multi-recruiter setup
- Swap Ollama for an API-based LLM (OpenAI/Anthropic) via a config flag
- Add semantic similarity (embeddings) as a secondary signal alongside LLM scoring
- Export results to PDF/CSV report

## Resume Bullet (matches this project)
> Developed a Local LLM-based system to score resumes (0–100) against job
> descriptions. Generates missing skills and explanations using LLM
> reasoning. Integrated structured JSON output and Streamlit interface for
> interactive evaluation. System improves efficiency, accuracy, and
> interpretability of resume screening.
