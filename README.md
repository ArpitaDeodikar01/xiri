# XIRI ASK - Explainable Insurance Risk Intelligence

A financial decision-support system that analyzes insurance policies to predict financial liability and risk exposure.

## Features

- **Policy Ingestion**: Upload and process insurance policy PDFs
- **RAG Retrieval**: Extract relevant clauses using vector similarity
- **Structured Extraction**: Convert policy text to JSON format
- **Liability Simulation**: Calculate out-of-pocket costs for hospitalization
- **Fuzzy Risk Assessment**: Compute risk probabilities using fuzzy logic

## Tech Stack

- Frontend: Streamlit
- Backend: FastAPI
- Vector DB: ChromaDB
- Embeddings: sentence-transformers
- LLM: OpenAI API
- PDF Parsing: pdfplumber
- Risk Analysis: scikit-fuzzy

## Installation

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Set up environment variables in `data/.env`:
```
OPENAI_API_KEY=your_api_key_here
CHROMA_DB_PATH=./chroma_db
```

## Usage

1. Start the API server:
```bash
python api.py
```

2. Run the Streamlit app:
```bash
streamlit run app.py
```

3. Open browser to `http://localhost:8501`

## API Endpoints

- `POST /upload` - Upload and process insurance policy PDF
- `GET /analyze` - Analyze policy for liability and risk

## Project Structure

```
xiri/
├── app.py              # Streamlit frontend
├── api.py              # FastAPI backend
├── config.py           # Configuration
├── rag/                # RAG components
│   ├── ingest.py       # PDF processing
│   ├── retrieve.py     # Vector retrieval
│   └── extract_json.py # Structured extraction
├── engine/             # Analysis engines
│   ├── liability.py    # Financial liability
│   └── fuzzy_risk.py   # Risk assessment
├── prompts/            # LLM prompts
└── data/               # Configuration files
```
