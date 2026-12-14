# RAG Dataset Chatbot

A grounded Retrieval-Augmented Generation (RAG) chatbot for a fictional college FAQ dataset. It retrieves relevant FAQ records using sentence embeddings and FAISS, passes only records above a similarity threshold to a Groq-hosted language model, and declines questions that are not supported by the dataset.

The exact fallback response is:

> I could not find this information in the provided dataset.

## Features

- Loads CSV or JSON datasets.
- Normalizes column names and removes blank questions and answers.
- Removes case-insensitive duplicate question-and-answer pairs.
- Generates searchable text using category, question, answer, and optional chunking.
- Uses `sentence-transformers/all-MiniLM-L6-v2` embeddings.
- Uses FAISS inner-product search with normalized embeddings for cosine similarity.
- Applies configurable top-k retrieval and a default similarity threshold of `0.35`.
- Uses Groq chat completion with temperature set to `0`.
- Returns the exact fallback response when no record passes retrieval or the model declines to answer.
- Provides a Streamlit chat interface with conversation history, retrieved sources, similarity scores, and settings.
- Includes a 15-case evaluation runner that generates `test_report.md`.
- Caches the FAISS index and document metadata locally.

## Project structure

```text
rag-dataset-chatbot/
├── .env.example               # Non-secret environment template
├── .gitignore                 # Excludes secrets, virtual environments, and caches
├── README.md                  # Project documentation
├── app.py                     # Streamlit application
├── evaluate.py                # 15-case evaluation runner
├── requirements.txt           # Python dependencies
├── test_report.md             # Evaluation report
├── data/
│   └── college_faq.csv        # Source FAQ dataset
├── screenshots/
│   ├── 01_home.png
│   ├── 02_factual_answer.png
│   ├── 03_paraphrased_question.png
│   └── 04_fallback_response.png
└── src/
    ├── __init__.py
    ├── chatbot.py             # End-to-end RAG pipeline
    ├── config.py              # Configuration and defaults
    ├── data_loader.py         # CSV/JSON loading and cleaning
    ├── embeddings.py          # Sentence Transformers wrapper
    ├── llm.py                 # Groq client and prompt handling
    ├── preprocessing.py       # Text preprocessing and document construction
    ├── retriever.py           # Similarity search and threshold filtering
    └── vector_store.py        # FAISS index build, search, and persistence
```

Generated files such as `__pycache__/`, `*.pyc`, virtual environments, and local cache files are excluded from version control.

## Architecture

```text
User Question
     |
     v
Load and clean FAQ dataset
     |
     v
Generate document embeddings
     |
     v
Build or load normalized FAISS index
     |
     v
Encode user question
     |
     v
Retrieve top-k FAQ records
     |
     v
Apply similarity threshold
     |
     +---- No relevant records
     |          |
     |          v
     |     Return exact fallback
     |
     +---- Relevant records found
                |
                v
       Send retrieved context to Groq
                |
                v
       Generate grounded response
                |
                v
       Return answer and source records
```

## Requirements

- Python 3.10 or later.
- Internet access for the initial embedding-model download and Groq API requests.
- A valid Groq API key.
- Dependencies listed in `requirements.txt`, including Pandas, NumPy, Sentence Transformers, FAISS CPU, Groq, Streamlit, and python-dotenv.

## Installation and setup

### 1. Clone the repository

```powershell
git clone https://github.com/Prabha2005/simplyfi-rag-dataset-chatbot.git
cd simplyfi-rag-dataset-chatbot
```

### 2. Create and activate a virtual environment

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Copy the example environment file:

```powershell
Copy-Item .env.example .env
```

Edit `.env` and provide your Groq API key:

```env
GROQ_API_KEY=your_real_groq_api_key
GROQ_MODEL=openai/gpt-oss-120b
DATASET_PATH=
```

`GROQ_API_KEY` is required. `GROQ_MODEL` and `DATASET_PATH` are configurable. The checked-in example specifies `openai/gpt-oss-120b`; verify that your selected model is currently available through Groq.

Never commit your real `.env` file or API credentials.

## Running the application

Start the Streamlit application:

```powershell
streamlit run app.py
```

The first run downloads the embedding model and builds the FAISS index. Subsequent runs can reuse the local cache when the document fingerprint matches.

## Running the evaluation

Run the 15-case evaluation:

```powershell
python evaluate.py
```

The evaluation runner generates or updates `test_report.md`.

## Dataset behavior

The supplied CSV contains 39 source rows and 37 searchable records after cleaning:

- One duplicate row (ID 38) is removed.
- One row with a missing answer (ID 39) is removed.

The remaining records cover admissions, courses, fees, hostel facilities, placements, academics, contact information, and student life.

Required dataset columns:

- `question`
- `answer`

Optional columns:

- `id`
- `category`

Missing category values are assigned `General`. Both CSV and JSON formats are supported.

To use another dataset, replace `data/college_faq.csv` or configure `DATASET_PATH` in `.env`.

The cache fingerprint includes document text and the embedding-model name. Changes to the dataset or embedding model trigger index rebuilding.

## Retrieval and grounding settings

| Setting | Default | Configuration |
|---|---|---|
| Top-k | 3 | `TOP_K` in `src/config.py` and sidebar |
| Similarity threshold | 0.35 | `SIMILARITY_THRESHOLD` and sidebar |
| Embedding model | `sentence-transformers/all-MiniLM-L6-v2` | `EMBEDDING_MODEL` |
| Groq model | `llama-3.3-70b-versatile` in application configuration | `GROQ_MODEL` in `.env` |
| Fallback | Exact fixed sentence | `FALLBACK_MESSAGE` |

The similarity threshold represents cosine similarity between normalized vectors.

A lower threshold can improve retrieval recall but may introduce irrelevant context. A higher threshold can improve refusal precision but may reject valid paraphrased questions.

## Evaluation status

The committed `test_report.md` contains a historical evaluation run dated 2026-12-13. It reported 3 out of 15 cases passed.

The three passing cases were unsupported questions correctly rejected because no retrieved record crossed the similarity threshold. The remaining cases encountered model errors or unavailable-model errors during that run.

This historical result should not be interpreted as a current chatbot accuracy score. The evaluation should be rerun after verifying Groq model availability and reviewing retrieval settings.

## Screenshots

The following screenshots demonstrate the application's interface and observed behavior:

1. [Home screen](screenshots/01_home.png) – application interface and dataset statistics.
2. [Factual answer](screenshots/02_factual_answer.png) – factual course question with retrieved source records.
3. [Paraphrased question](screenshots/03_paraphrased_question.png) – successful paraphrased admission question.
4. [Fallback response](screenshots/04_fallback_response.png) – unsupported weather question and exact fallback response.

## Known retrieval limitation

The default similarity threshold is `0.35`. A weakly phrased or paraphrased question may fail to retrieve the correct record or may retrieve loosely related records.

For example, the question "Which academic programs can students choose?" was observed to miss the relevant courses record in the top three results and return the fallback.

Lowering the threshold may improve recall but can allow less relevant records through. Raising it may improve refusal precision but can reject valid questions.

Retrieval scores and source records should therefore be reviewed when evaluating chatbot responses.

## Security and maintenance

- `.env` is excluded from version control and should contain local secrets only.
- `.env.example` provides a safe configuration template.
- Never commit API keys, passwords, or other credentials.
- Rotate an API key if it has been exposed in logs, screenshots, source control, or documentation.
- Generated cache files and Python bytecode are excluded from version control.
- The FAISS cache can be rebuilt when the dataset or embedding configuration changes.