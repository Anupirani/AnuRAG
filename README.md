# AnuRAG

AnuRAG is a document question-answering application built with Streamlit. It loads documents from the `data/` directory, creates or loads a FAISS vector index, retrieves relevant context, and uses a Groq-hosted language model to generate answers.

## Features

- Ask questions through a Streamlit chat interface
- Semantic search with Sentence Transformers and FAISS
- Supports PDF, TXT, CSV, XLSX, DOCX, and JSON files
- Configurable number of retrieved context chunks
- Includes notebooks for document loading and experimentation

## Requirements

- Python 3.13 or newer
- A Groq API key

## Installation

Clone the repository and create a virtual environment:

```powershell
git clone https://github.com/Anupirani/AnuRAG.git
cd AnuRAG
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key
```

Never commit `.env` or expose your API key. If a key is exposed, revoke it and create a replacement in the Groq console.

## Run the application

```powershell
streamlit run app.py
```

Open the URL displayed by Streamlit, normally `http://localhost:8501`.

On startup, AnuRAG loads the existing files in `faiss_store/`. If the FAISS index or metadata file is missing, it loads documents from `data/`, generates embeddings, and builds the index automatically.

## Add documents

Place supported files anywhere under `data/`:

- `.pdf`
- `.txt`
- `.csv`
- `.xlsx`
- `.docx`
- `.json`

To rebuild the index after changing the source documents, remove `faiss_store/faiss.index` and `faiss_store/metadata.pkl`, then restart the application.

## Project structure

```text
app.py                 Streamlit application
src/data_loader.py     Document loading
src/embedding.py       Chunking and embedding pipeline
src/vectorstore.py     FAISS index management
src/search.py          Retrieval and Groq response generation
data/                  Source documents and stored Chroma data
faiss_store/           Persisted FAISS index and metadata
notebook/              Exploration and document-processing notebooks
```

## Notes

The first run may download the `all-MiniLM-L6-v2` embedding model. A valid `GROQ_API_KEY` is required when the application initializes the RAG search component.
