# Code Analyst Agent

**Explore, understand, and discuss entire software projects with your own local language model.**

[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Ollama](https://img.shields.io/badge/Inference-Ollama-black)](https://ollama.com/)
[![LangGraph](https://img.shields.io/badge/Orchestration-LangGraph-1C3C3C)](https://github.com/langchain-ai/langgraph)
[![Streamlit](https://img.shields.io/badge/UI-Streamlit-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io/)

Code Analyst Agent is a local AI-powered software analysis assistant for developers, engineers, and researchers. Import a project folder, choose an Ollama language model, and interact with your codebase through a conversational interface.

The agent combines **retrieval-augmented generation (RAG)**, **tool calling**, and **persistent conversation memory** to investigate source files, explain algorithms, trace execution flow, and connect components across a project. Rather than sending the entire repository to the language model at once, it retrieves and reads relevant files on demand.

No hosted LLM API key is required for the default local setup.

## Features

- **Folder-based ingestion:** Import a directory recursively, preserving its structure and filtering irrelevant files.
- **Interactive web interface:** Drag and drop a folder, browse imported files, select a model, and chat with the agent using Streamlit.
- **Configurable local LLMs:** Choose compatible installed Ollama models and adjust their temperature.
- **Intelligent code exploration:** Combine semantic retrieval, keyword search, directory navigation, and direct source-file inspection.
- **Source-grounded analysis:** Ask for explanations of architecture, algorithms, data transformations, and execution flow with file and line references.
- **Multi-project support:** Save, switch between, reindex, and remove imported projects.
- **Persistent conversations:** Maintain independent chat threads for each project across sessions.
- **Context management:** Trim conversation history and bound graph execution to limit resource use.
- **Broad text support:** Analyze programming languages, configuration files, shell scripts, ROS definitions, Markdown documentation, and logs.
- **Read-only analysis:** Inspect imported file snapshots without executing or editing the analyzed source code.

## System architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit or CLI]

    subgraph Ingestion
        PM[Project Manager] --> F[File Loader and Filter]
        F --> P[Parser and Chunker]
        P --> EM[Ollama Embeddings]
        EM --> VS[(Chroma)]
        P --> PR[(SQLite Project Registry)]
    end

    UI -->|Import project| PM
    UI -->|Ask question| A[Code Analyst Agent]

    subgraph Agent
        A --> C[Chatbot Node]
        C <--> LLM[Local Ollama LLM]
        C -->|Tool requests| T[Tool Node]
        T -->|Results| C
        C --> M[(SQLite Checkpoints)]
    end

    T -->|Semantic retrieval| VS
    T -->|Imported file snapshots| PR
    C -->|Final answer| UI
```

### 1. Project ingestion and retrieval

When a project is imported, the application recursively discovers supported files, validates their paths and sizes, reads them as UTF-8 text, and divides them into overlapping line-based chunks. The embedding model converts the chunks into vectors stored in Chroma. Each indexed chunk retains its project ID, source path, and line range.

Project metadata and parsed source snapshots are stored in a local SQLite registry. This allows previously imported projects to be reopened without embedding everything again.

### 2. Agent execution

```mermaid
flowchart LR
    S([Start]) --> C[Chatbot]
    C --> D{Tool calls?}
    D -->|Yes| T[Tools]
    T --> C
    D -->|No| E([Final response])
```

LangGraph orchestrates the interaction between the language model and the available tools. The agent may inspect the directory structure, retrieve relevant chunks, read specific implementations, and repeat this process before returning an answer.

SQLite checkpoints preserve conversation state between requests. The chatbot also trims recent message history using an approximate token budget. Tool execution is bounded by a graph recursion limit.

### 3. Available tools

| Tool | Purpose |
| :--- | :--- |
| `get_project_info` | Inspect the currently imported project. |
| `get_project_tree` | View the project structure. |
| `list_directory` | Explore files and subdirectories at a relative path. |
| `read_file` | Read a bounded portion of a source file. |
| `read_file_lines` | Inspect specific lines of an imported file. |
| `keyword_search` | Find literal terms across imported files. |
| `semantic_search` | Find source chunks relevant to a natural-language query. |

The tools are scoped to the active project. Semantic retrieval applies project-specific metadata filters.

## Technology stack

| Layer | Technology |
| :--- | :--- |
| Programming language | Python |
| Agent orchestration | LangGraph |
| LLM and tool integration | LangChain |
| Local model inference | Ollama |
| Embedding model | `nomic-embed-text` |
| Vector database | Chroma |
| Persistence | SQLite |
| Data validation | Pydantic |
| User interface | Streamlit |

## Installation

### Prerequisites

- Python 3.11+ recommended
- [Git](https://git-scm.com/downloads)
- [Ollama](https://ollama.com/download)
- Sufficient RAM and storage for the chosen local models

### 1. Clone the repository

```bash
git clone https://github.com/DanMint/Code-Analyst-Agent.git
cd Code-Analyst-Agent
```

### 2. Create a virtual environment

**Linux, macOS, or WSL:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install the dependencies

```bash
python -m pip install --upgrade pip
python -m pip install streamlit langgraph langgraph-checkpoint-sqlite langchain-core langchain-ollama langchain-chroma pydantic
```

### 4. Prepare Ollama

Ensure the Ollama server is running. If needed, start it in a separate terminal:

```bash
ollama serve
```

Download the default chat and embedding models:

```bash
ollama pull qwen3:8b
ollama pull nomic-embed-text
```

Other installed Ollama chat models can be selected in the web interface, provided they support the agent's tool-calling workflow.

### 5. Start the application

```bash
streamlit run app.py --server.address 127.0.0.1
```

Open the local address displayed in your terminal, typically [http://localhost:8501](http://localhost:8501).

Alternatively, run the command-line interface from the repository root:

```bash
python -m src.main
```

## Usage

1. Open the application and import a project folder from the sidebar.
2. Wait for the files to be processed and indexed.
3. Select the imported project and enter the name of an installed Ollama chat model.
4. Start a new conversation or open an existing thread.
5. Ask questions about the codebase.

The repository includes a small example project in the `test/` directory, which can be used as a first import.

### Example questions

> Explain the overall architecture of this project, including the purpose of each major component.

> Identify the main entry point and walk me through the program's execution flow.

> Explain this algorithm: what are its inputs, intermediate computations, and outputs?

> How do the different modules communicate? Reference the relevant files and line numbers.

> Explain the ROS service definitions and how they connect to the rest of the project.

> Summarize the runtime errors in the imported log files and identify relevant source locations.

## Supported file formats

| Category | Extensions |
| :--- | :--- |
| Python | `.py`, `.pyi` |
| C / C++ | `.c`, `.cpp`, `.cc`, `.h`, `.hpp` |
| Java | `.java` |
| JavaScript / TypeScript | `.js`, `.jsx`, `.ts`, `.tsx` |
| Configuration and structured data | `.json`, `.yaml`, `.yml`, `.toml`, `.ini`, `.cfg`, `.conf`, `.xml` |
| Shell scripts | `.sh`, `.bash`, `.zsh` |
| Documentation | `.md`, `.markdown`, `.txt`, `.rst` |
| ROS and robotics | `.srv`, `.msg`, `.action`, `.launch`, `.urdf`, `.xacro` |
| Logs | `.log` |
| Other | `.cmake`, `.html`, `.css`, `.sql` |

The backend filter also recognizes selected filenames such as `Dockerfile`, `Makefile`, and `README`. The current web uploader checks extensions, so extensionless files are supported through direct directory ingestion, not through the browser upload workflow.

## Project structure

```text
Code-Analyst-Agent/
├── app.py                     # Streamlit application
├── src/
│   ├── main.py                # Command-line entry point
│   ├── agent/
│   │   ├── agent.py
│   │   ├── graph.py
│   │   ├── nodes.py
│   │   └── state.py
│   ├── llm/
│   │   └── model.py
│   ├── folder_ingestion/
│   │   ├── folder_loader.py
│   │   ├── file_filter.py
│   │   ├── file_parser.py
│   │   └── chunker.py
│   ├── retrieval/
│   │   ├── embeddings.py
│   │   ├── vector_store.py
│   │   ├── indexer.py
│   │   └── retriever.py
│   ├── tools/
│   │   ├── directory_tools.py
│   │   ├── file_tools.py
│   │   ├── search_tools.py
│   │   ├── project_tools.py
│   │   └── project_context.py
│   ├── memory/
│   │   ├── conversation.py
│   │   └── long_term.py
│   ├── projects/
│   │   ├── project_manager.py
│   │   └── project_metadata.py
│   └── frontend/
│       ├── uploads.py
│       └── conversations.py
├── test/                      # Example codebase
├── .gitignore
└── README.md
```

Runtime data (staged uploads, indexes, and SQLite databases) is created locally under `data/`. The standalone long-term memory module provides a scoped key-value store; automatic long-term memory integration is a future improvement.

## Configuration and limits

| Setting | Default |
| :--- | :--- |
| Chat model (web UI) | `qwen3:8b` |
| Embedding model | `nomic-embed-text` |
| Model temperature (web UI) | 0.0 |
| Maximum accepted files per project | 2,000 |
| Maximum ordinary file size | 2 MiB |
| Maximum log file size | 16 MiB |
| Maximum total project size | 128 MiB |
| Chunk size / overlap | 80 / 10 lines |
| Approximate message-history budget | 20,000 tokens |
| Graph recursion limit | 20 |

Import limits can be adjusted in `src/folder_ingestion/file_filter.py`, `src/projects/project_manager.py`, and `src/frontend/uploads.py`. Model and history settings can be modified independently. If changing the embedding model, rebuild indexes using a consistent embedding configuration.

Large projects may take substantial time to index. An agent response is not an exhaustive inspection of every file, and language-model explanations should be checked against the underlying code. The web application's reindex action operates on the staged upload, so changes to the original directory require a new upload.

## Privacy and design boundaries

Code Analyst Agent is designed for local, read-only exploration of projects you are authorized to inspect. With a local Ollama server, inference and embeddings run on the local machine.

The ingestion pipeline excludes selected development and dependency directories, symbolic links, and sensitive filenames. Tool paths are project-relative, and the system prompt instructs the agent to treat file contents as data, not instructions.

These measures are not a complete security guarantee. Logs, configuration files, stored snapshots, indexes, and conversation histories may contain confidential information. Review imported data, keep runtime storage private, and do not assume removing a project from the registry also erases staged uploads or conversations. The agent does not execute uploaded code or shell scripts.

## Roadmap

- [ ] Incremental indexing and detection of changed files
- [ ] Hierarchical repository summaries for larger codebases
- [ ] Language-aware and AST-based chunking
- [ ] Dependency and call-graph analysis
- [ ] Improved log processing and streaming ingestion
- [ ] Integration of long-term memory into the agent workflow
- [ ] Evaluation benchmarks for retrieval, answer accuracy, and tool reliability
- [ ] Additional automated tests and reproducible dependency configuration

## Author

**Daniel Mints** — [GitHub](https://github.com/DanMint)

Developed as an exploration of local LLM inference, agentic AI, retrieval-augmented generation, persistent memory, and tool-based software analysis.
