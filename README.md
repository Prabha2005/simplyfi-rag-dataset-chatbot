# RAG Dataset Chatbot

A grounded Retrieval-Augmented Generation (RAG) chatbot for a fictional college FAQ dataset. It retrieves relevant FAQ records with embeddings and FAISS, passes only records above a similarity threshold to a Groq-hosted model, and refuses questions that are not supported by the dataset.

The fallback is:

> I could not find this information in the provided dataset.

## Features

- Loads CSV or JSON datasets.
- Normalizes column names and removes blank answers/questions.
- Removes case-insensitive duplicate question-and-answer pairs.
- Generates searchable text from category, question, answer, and optional chunking.
- Uses `sentence-transformers/all-MiniLM-L6-v2` embeddings.
- Uses exact FAISS inner-product/cosine search because embeddings are normalized.
- Applies a configurable top-k and 0.35 default similarity threshold.
- Uses Groq chat completion generation with temperature 0.
- Returns exact fallback text when no record passes retrieval or the model declines.
- Provides a Streamlit chat UI with history, source records, scores, and settings.
- Provides a 15-case evaluation runner that writes `test_report.md`.
- Caches the FAISS index and document metadata in `storage/`.

## Complete project structure

```text
rag-dataset-chatbot/
├── .env                       # Local secrets/configuration; redacted in documentation
├── .env.example               # Non-secret environment template
├── .gitignore                 # Excludes secrets, virtualenvs, caches, and storage
├── README.md                  # Main project documentation
├── PROJECT_OVERVIEW.md        # Comprehensive implementation and operation reference
├── app.py                     # Streamlit application
├── check_groq.py              # Groq credential and model-access check
├── evaluate.py                # 15-case evaluation and report generator
├── requirements.txt           # Python dependencies
├── test_report.md             # Latest evaluation report
├── data/
│   └── college_faq.csv        # 39 source rows
├── storage/
│   ├── faiss.index            # Cached exact-search FAISS index
│   └── documents.json         # Cached document metadata and fingerprint
└── src/
    ├── __init__.py
    ├── chatbot.py             # End-to-end RAG pipeline and chat result model
    ├── config.py              # Paths, columns, models, top-k, threshold, fallback
    ├── data_loader.py         # CSV/JSON loading and cleaning
    ├── embeddings.py          # Sentence Transformers wrapper
    ├── llm.py                 # Groq client, prompt, and error handling
    ├── preprocessing.py       # Text chunking and document construction
    ├── retriever.py           # Embedding query and similarity-threshold gate
    └── vector_store.py        # FAISS build/search/save/load logic
```

Generated `__pycache__/` directories and `*.pyc` files are intentionally ignored. The project cache currently includes `src/__pycache__/`.

## Architecture

```text
Question
  -> clean and normalize dataset
  -> encode dataset text with all-MiniLM-L6-v2
  -> cache normalized vectors in FAISS
  -> encode the user question
  -> retrieve top-k records
  -> discard records below the similarity threshold
  -> if none remain, return the exact fallback without calling Groq
  -> otherwise send only relevant records to Groq
  -> normalize an LLM-declared fallback to the exact fallback
  -> return answer plus source IDs and similarity scores
```

## Requirements

- Python 3.10 or later.
- Internet access for the first embedding-model download and Groq API calls.
- A valid Groq API key.
- Packages in `requirements.txt`: pandas, NumPy, Sentence Transformers, FAISS CPU, Groq, Streamlit, and python-dotenv.

## Setup on Windows

```powershell
cd D:\prabha\rag-dataset-chatbot
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
Copy-Item .env.example .env
```

Edit `.env` and set:

```text
GROQ_API_KEY=your_real_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
DATASET_PATH=optional_absolute_or_relative_csv_or_json_path
```

`GROQ_MODEL` and `DATASET_PATH` are optional. The application default model is `llama-3.3-70b-versatile`, but the current local `.env` should be reviewed because model availability changes over time. Never commit real API keys.

## Run

Start the web application:

```powershell
streamlit run app.py
```

Check Groq connectivity and list available models:

```powershell
python check_groq.py
```

Run the 15-case evaluation:

```powershell
python evaluate.py
```

The first app run downloads the embedding model and builds the cached index. Later runs reuse it when the document fingerprint matches.

## Dataset behavior

The source CSV has 39 rows and 37 effective searchable records after cleaning: one duplicate row (ID 38) and one row with a missing answer (ID 39) are removed. IDs 38 and 39 are therefore not present in the cleaned index. The cleaned records cover admissions, courses, fees, hostel, placements, facilities, academics, contact, and student life.

Required columns are `question` and `answer`. Optional columns are `id` and `category`. Missing category values become `General`. Dataset loading supports `.csv` and `.json`; the default format is CSV.

To use another dataset, replace `data/college_faq.csv` or set `DATASET_PATH` in `.env`. The cache fingerprint includes document text and the embedding-model name, so changed data or model names trigger rebuilding.

## Retrieval and grounding settings

| Setting | Default | Location |
|---|---:|---|
| Top-k | 3 | `TOP_K` in `src/config.py`; sidebar slider |
| Similarity threshold | 0.35 | `SIMILARITY_THRESHOLD`; sidebar slider |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | `EMBEDDING_MODEL` |
| Groq model | `llama-3.3-70b-versatile` | `GROQ_MODEL` / `.env` |
| Fallback | Exact fixed sentence | `FALLBACK_MESSAGE` |

The threshold is a cosine similarity for normalized vectors. Lower values retrieve more records, but can introduce irrelevant context. Higher values reduce false retrieval, but can reject valid paraphrases.

## Evaluation status

`test_report.md` is a generated record from a run on 2026-12-13. It reported 3/15 passed. Three out-of-dataset questions passed because no record crossed the threshold. Twelve other cases were reported as model errors or unavailable-model errors rather than grounded answer failures; the report says the Groq model configured for that run was not available.

Always inspect the complete report and rerun after updating Groq model availability or retrieval settings.

This 3/15 score is a **historical run affected by Groq model availability**. It must not be presented as the current chatbot quality score.

## Screenshots

Submission screenshots are stored in `screenshots/`:

- [01_home.png](screenshots/01_home.png) - application startup, settings, and dataset statistics
- [02_factual_answer.png](screenshots/02_factual_answer.png) - factual course question and retrieved source records
- [03_paraphrased_question.png](screenshots/03_paraphrased_question.png) - successful paraphrased admission question
- [04_fallback_response.png](screenshots/04_fallback_response.png) - unsupported weather question and exact fallback

## Known retrieval limitation

The similarity threshold is 0.35 and is applied to cosine similarity scores. A weak or paraphrased question can miss relevant records or retrieve irrelevant records. For example, "academic programs" was manually observed as a failed paraphrase. Lowering the threshold may improve recall but can pass more weakly related records to the LLM; raising it may improve refusal precision but miss valid phrasing. Retrieval scores should therefore be reviewed with the source panel.

## Submission contents

- Application source code under `src/`
- Streamlit entry point: `app.py`
- Dataset: `data/college_faq.csv`
- Dependency list: `requirements.txt`
- Setup and usage: `README.md`
- Implementation overview: `PROJECT_OVERVIEW.md`
- Evaluation runner: `evaluate.py`
- Historical and manually verified evidence: `test_report.md`
- Application screenshots: `screenshots/`
- Environment template: `.env.example`

## Security and maintenance

- `.env` is ignored and must contain real secrets only locally.
- The API key must be redacted and rotated if it has ever been shared in logs, chat, screenshots, source control, or documentation.
- `storage/` is ignored and cache-derived; delete both cache files only when a clean rebuild is intended.
- `__pycache__/` and `*.pyc` are ignored generated files.
- The `.env.example` file is the safe configuration template and contains no credentials.

For implementation details of every source module and runtime flow, see [PROJECT_OVERVIEW.md](PROJECT_OVERVIEW.md).
