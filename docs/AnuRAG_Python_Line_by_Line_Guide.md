# AnuRAG Python Code: Line-by-Line Learning Guide

This guide explains the Python code in AnuRAG, what each statement does, why it exists, and how the files work together. Blank lines are formatting only and are omitted from the explanations.

## 1. The complete execution flow

1. `app.py` starts the Streamlit user interface.
2. A user enters a question and chooses `top_k`, the number of context chunks to retrieve.
3. `src/search.py` creates `RAGSearch` and loads the FAISS index.
4. `src/vectorstore.py` embeds the question and finds nearby vectors.
5. `src/search.py` joins the matching text and sends it to the Groq model.
6. Streamlit displays the generated answer and stores the conversation in session state.

## 2. `app.py`

| Line or statement | What it does and why |
|---|---|
| `import streamlit as st` | Imports Streamlit and gives it the short name `st`, making the UI API easier to read. |
| `from src.search import RAGSearch` | Imports the application-level search class that connects retrieval to the Groq language model. |
| `st.set_page_config(...)` | Sets browser title, icon, centered layout, and expanded sidebar before other UI elements are created. Streamlit requires page configuration early. |
| `page_title="AnuRAG"` | Sets the browser tab title. |
| `page_icon="📚"` | Provides the browser and Streamlit page icon. |
| `layout="centered"` | Keeps the primary chat content readable instead of stretching it across the screen. |
| `initial_sidebar_state="expanded"` | Opens the settings sidebar on the first load. |
| `st.title(...)` | Displays the main application heading. |
| `st.caption(...)` | Adds a short description below the heading. |
| `@st.cache_resource(...)` | Caches the expensive `RAGSearch` object so the embedding model and index are not recreated on every Streamlit rerun. |
| `def get_rag_search():` | Defines a small factory function for the cached search object. |
| `return RAGSearch()` | Constructs and returns the RAG pipeline the first time it is needed. |
| `with st.sidebar:` | Places all indented settings controls in Streamlit's sidebar. |
| `st.header("Settings")` | Labels the settings area. |
| `top_k = st.slider(...)` | Creates a slider and stores the selected number of retrieved chunks. More chunks provide more context but can make prompts larger. |
| `if st.button(...):` | Runs the indented block only when the user clicks the clear button. |
| `st.session_state.messages = []` | Deletes the current conversation from Streamlit's session state. |
| `st.rerun()` | Reruns the script immediately so the cleared chat disappears from the screen. |
| `st.divider()` | Adds a visual separator in the sidebar. |
| `st.caption(...)` | Explains where answers come from. |
| `if "messages" not in st.session_state:` | Checks whether this browser session has created its conversation list yet. |
| `st.session_state.messages = []` | Initializes the conversation list on the first run. Session state persists values across Streamlit reruns. |
| `for message in st.session_state.messages:` | Replays all prior messages whenever Streamlit reruns the script. |
| `with st.chat_message(message["role"]):` | Creates a chat bubble styled according to the stored role, such as `user` or `assistant`. |
| `st.markdown(message["content"])` | Renders the saved message as Markdown. |
| `if prompt := st.chat_input(...):` | Shows a chat input, assigns its non-empty result to `prompt`, and enters the block only when the user submits text. This is the assignment-expression pattern. |
| `st.session_state.messages.append(...)` | Saves the new user message so it survives the next rerun. |
| `with st.chat_message("user"):` | Opens a user chat bubble for the current question. |
| `st.markdown(prompt)` | Displays the submitted question. |
| `with st.chat_message("assistant"):` | Opens the assistant response bubble. |
| `with st.spinner(...):` | Shows a loading indicator while retrieval and model generation run. |
| `try:` | Starts error handling around initialization and the model request. |
| `rag_search = get_rag_search()` | Gets the cached RAG service. |
| `answer = rag_search.search_and_summarize(prompt, top_k=top_k)` | Retrieves relevant chunks and asks Groq to summarize them for the question. |
| `except Exception as error:` | Catches unexpected runtime failures so the UI can show a useful message instead of crashing. |
| `answer = f"...{error}"` | Includes the failure text in the assistant response for local debugging. |
| `st.error(...)` | Displays a visible error box with configuration guidance. |
| `st.markdown(answer)` | Renders the answer in the assistant bubble. |
| `st.session_state.messages.append(...)` | Saves the assistant answer for future reruns and display. |

## 3. `src/data_loader.py`

| Line or statement | What it does and why |
|---|---|
| `from pathlib import Path` | Provides platform-independent file and directory paths. |
| `from typing import List, Any` | Adds type annotations: a list is returned, while loader document objects vary by library. |
| Loader imports from `langchain_community` | Brings in one loader for each supported format: PDF, text, CSV, Excel, Word, and JSON. |
| `def load_all_documents(data_dir: str) -> List[Any]:` | Defines one public function that scans a directory and returns all loaded documents. |
| `data_path = Path(data_dir).resolve()` | Converts the input string to an absolute, normalized path. |
| `documents = []` | Creates the accumulator that will contain documents from every file type. |
| `data_path.glob('**/*.pdf')` | Recursively finds PDF files in the data directory. The same pattern is used for other extensions. |
| `for pdf_file in pdf_files:` | Processes each discovered PDF independently. |
| `loader = PyPDFLoader(str(pdf_file))` | Creates a LangChain PDF loader; `str` adapts the `Path` object to the loader API. |
| `loaded = loader.load()` | Reads the file and converts its pages into LangChain document objects. |
| `documents.extend(loaded)` | Adds all pages to the shared document list. `extend` adds items individually instead of nesting a list. |
| `try` / `except Exception as e` | Prevents one unreadable file from stopping the entire directory scan and prints the specific error. |
| TXT, CSV, XLSX, DOCX, and JSON blocks | Repeat the same discover-load-extend pattern with `TextLoader`, `CSVLoader`, `UnstructuredExcelLoader`, `Docx2txtLoader`, and `JSONLoader`. This keeps the function format-agnostic. |
| `print` statements | Report paths, counts, progress, and failures, which is useful during index creation. |
| `return documents` | Gives the complete collection to the embedding/indexing pipeline. |
| `if __name__ == "__main__":` | Makes the example below run only when this file is executed directly, not when imported. |
| `docs = load_all_documents("data")` | Demonstrates loading the project data directory. |
| final `print` statements | Show the number of loaded documents and one example for a quick manual check. |

## 4. `src/embedding.py`

| Line or statement | What it does and why |
|---|---|
| `from typing import List, Any` | Describes the document-list input and flexible document object type. |
| `RecursiveCharacterTextSplitter` import | Supplies a splitter that prefers meaningful separators before cutting long text. |
| `SentenceTransformer` import | Loads a pretrained model that converts text into numeric semantic vectors. |
| `import numpy as np` | Provides the array type used by FAISS and helps describe embedding output. |
| `class EmbeddingPipeline:` | Groups text chunking and vector generation into one reusable abstraction. |
| `__init__(...)` | Accepts the model name, maximum chunk length, and overlap between neighboring chunks. |
| `self.chunk_size = chunk_size` | Stores the chunk limit for later splitting. |
| `self.chunk_overlap = chunk_overlap` | Stores repeated boundary text so context is not abruptly lost between chunks. |
| `self.model = SentenceTransformer(model_name)` | Loads the embedding model. The first run may download it. |
| `chunk_documents(...)` | Creates a splitter with the configured limits and preferred separators, then returns split documents. |
| `length_function=len` | Measures chunk size by Python character count. |
| `separators=["\n\n", "\n", " ", ""]` | Tries paragraphs, lines, spaces, and finally characters, preserving readability where possible. |
| `splitter.split_documents(documents)` | Applies the splitting strategy while retaining document metadata. |
| `embed_chunks(...)` | Extracts page text and converts each chunk into an embedding vector. |
| `texts = [chunk.page_content for chunk in chunks]` | Uses a list comprehension to build the model's text input list. |
| `self.model.encode(texts, show_progress_bar=True)` | Runs batch embedding and displays progress for potentially large datasets. |
| `return embeddings` | Passes the numeric vectors to the FAISS store. |

## 5. `src/vectorstore.py`

| Line or statement | What it does and why |
|---|---|
| `import os`, `faiss`, `numpy`, `pickle` | Supplies filesystem operations, vector search, arrays, and metadata serialization. |
| `SentenceTransformer` and `EmbeddingPipeline` imports | Allows the store to embed queries and build indexes from documents. |
| `class FaissVectorStore:` | Encapsulates index creation, persistence, loading, and searching. |
| `__init__(...)` | Configures storage location, model, and chunking parameters. |
| `os.makedirs(self.persist_dir, exist_ok=True)` | Ensures the index directory exists without failing if it already does. |
| `self.index = None` and `self.metadata = []` | Start with no FAISS index and no associated text metadata. |
| `self.model = SentenceTransformer(embedding_model)` | Loads the same embedding model used for indexed chunks, which is required for compatible vector dimensions. |
| `build_from_documents(...)` | Converts raw documents into chunks and vectors, pairs each vector with its text, and saves the result. |
| `Embeddings ... np.array(...).astype('float32')` | Converts vectors to FAISS's expected 32-bit floating-point representation. |
| `add_embeddings(...)` | Creates an `IndexFlatL2` on first use and adds vectors using Euclidean distance. |
| `self.metadata.extend(metadatas)` | Keeps each vector's source text aligned with its FAISS position. |
| `save()` | Writes `faiss.index` with FAISS and `metadata.pkl` with Python pickle. Both are needed to answer questions. |
| `load()` | Reads the persisted index and metadata back into memory. It raises `FileNotFoundError` if either required file is absent. |
| `search(query_embedding, top_k=5)` | Calls FAISS search and converts distances and indexes into dictionaries that are easy for the search layer to consume. |
| `meta = self.metadata[idx] if idx < len(self.metadata) else None` | Safely associates a result with text while avoiding an out-of-range metadata lookup. |
| `query(query_text, top_k=5)` | Embeds the user's text with the same model and delegates nearest-neighbor lookup to `search`. |

## 6. `src/search.py`

| Line or statement | What it does and why |
|---|---|
| `import os` and `Path` | Reads environment variables and builds reliable project-root paths. |
| `load_dotenv(...)` | Loads `.env` files so the API key stays outside source code. The explicit root paths work regardless of the current working directory. |
| `class RAGSearch:` | Coordinates vector retrieval and language-model generation. |
| `__init__(...)` | Creates the vector store and chooses default storage, embedding, and Groq model settings. |
| `faiss_path` / `meta_path` | Identify the two files that make up the persisted FAISS knowledge base. |
| `if not (os.path.exists(...)):` | Detects a first run or incomplete index. |
| `load_all_documents("data")` | Reads source files only when an index must be built. |
| `self.vectorstore.build_from_documents(docs)` | Chunks, embeds, and persists the source documents. |
| `self.vectorstore.load()` | Reuses an existing index on normal startup, avoiding unnecessary rebuilding. |
| `groq_api_key = os.getenv("GROQ_API_KEY")` | Reads the secret from the environment. There is intentionally no hardcoded fallback. |
| `if not groq_api_key: raise ValueError(...)` | Fails early with a clear configuration error if the key is absent. |
| `ChatGroq(...)` | Creates the Groq chat-model client with the selected model and low temperature for more consistent responses. |
| `search_and_summarize(...)` | Implements retrieval-augmented generation for one question. |
| `results = self.vectorstore.query(...)` | Finds the nearest document chunks. |
| `texts = [...]` | Extracts only the stored text from valid metadata entries. |
| `context = "\n\n".join(texts)` | Combines retrieved chunks into one prompt context while preserving paragraph boundaries. |
| `if not context:` | Handles a search that produced no usable text. |
| `prompt = f"""..."""` | Builds an instruction containing the user's question and retrieved context. |
| `response = self.llm.invoke(prompt)` | Sends the prompt to Groq and waits for the model response. |
| `return response.content` | Returns only the generated answer text to Streamlit or the command-line app. |
| `if __name__ == "__main__":` | Provides a small direct-execution example without affecting imports. |

## 7. `app_before_interactive.py`

This is the earlier command-line interface. Its imports make terminal output UTF-8 compatible, then it loads documents, creates or loads the FAISS store, constructs `RAGSearch`, and enters a `while True` loop. Each iteration reads input, exits on `exit`, rejects blank questions, calls `search_and_summarize`, and prints the answer. It is useful for understanding the same pipeline without Streamlit.

- `sys.stdout.reconfigure(encoding="utf-8")` prevents Unicode output problems on Windows.
- The `os.path.exists` checks decide whether to load or build the persisted index.
- `input(...).strip()` reads a question and removes surrounding whitespace.
- `query.lower() == "exit"` makes the exit command case-insensitive.
- `continue` skips the rest of the current loop iteration after blank input.

## 8. Package files

### `src/__init__.py`

The module docstring identifies the source package. `__all__` lists the public submodules, which documents the intended package surface for wildcard imports and tooling.

### `src/anurag/__init__.py`

The `main()` function is the entry point declared by the `anurag` script in `pyproject.toml`. Its current `print` is a placeholder generated during project setup; the Streamlit application is started with `streamlit run app.py` instead.

### Notebook package files

`notebook/src/__init__.py` is the notebook copy of the package marker. `notebook/src/_init__.py` is an additional empty/placeholder module and has no runtime behavior.

## 9. Notebook copies

The files under `notebook/src/` are exploratory copies of the main modules. Their important differences are:

- `notebook/src/data_loader.py` adds section comments and uses `JSONLoader(str(json_file))` instead of passing `jq_schema='.'`.
- `notebook/src/embedding.py` imports `load_all_documents` and includes a direct-execution example that prints one embedding.
- `notebook/src/search.py` uses `load_dotenv()` relative to the current working directory, imports `data_loader` without the `src.` prefix when rebuilding, and creates `ChatGroq` without the explicit temperature.
- `notebook/src/vectorstore.py` omits the missing-file guard in `load()` and includes a direct-execution example.

For the Streamlit application, prefer the modules under `src/`, because those are the modules imported by `app.py`.

## 10. Important Python ideas used

- **Imports:** reuse libraries and project modules instead of rewriting their functionality.
- **Functions:** package a repeatable operation behind a name and parameters.
- **Classes:** keep related state and operations together.
- **Type annotations:** document expected values; they do not enforce types at runtime by themselves.
- **Context managers:** `with` safely manages UI containers and resources.
- **Exceptions:** `try` and `except` handle recoverable failures.
- **List comprehensions:** compactly transform or filter collections.
- **Environment variables:** keep credentials outside committed source code.
- **`__name__` guards:** separate importable library code from direct-run examples.

## 11. Run and experiment

```powershell
.\.venv\Scripts\Activate.ps1
streamlit run app.py
```

To understand one stage at a time, start with `load_all_documents("data")`, then inspect `EmbeddingPipeline.chunk_documents`, then build a `FaissVectorStore`, and finally call `RAGSearch.search_and_summarize` with a small `top_k` value.