# Campus Student Help Desk
### AI-Powered Question Answering System Using Retrieval-Augmented Generation (RAG)

## 1. Project Overview

Campus Student Help Desk is an AI-powered question-answering system that helps students obtain accurate information from official institutional documents.

The system uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from academic regulations, fee policies, examination guidelines, and institutional circulars before generating answers using Google Gemini.

It provides understandable answers along with source document names and page references.

## 2. Problem Statement

Students often need to search through multiple institutional documents to find information about attendance requirements, examination rules, fee structures, academic regulations, and other policies.

Manually searching lengthy PDF documents can be time-consuming.

This project addresses the problem by developing an AI-based help desk that retrieves relevant information from official documents and generates concise answers.

## 3. Project Objectives

- Extract information from official institute PDF documents.
- Organize extracted information into meaningful chunks.
- Generate embeddings and store them in a vector database.
- Retrieve relevant document sections using semantic search.
- Generate answers using Google Gemini.
- Provide document and page-level citations.
- Avoid generating unsupported information.
- Handle updated institutional circulars that override older regulations.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.11 | Main programming language |
| Docling | PDF document extraction |
| ChromaDB | Vector database |
| MiniLM (all-MiniLM-L6-v2) | Local embedding model |
| Google Gemini API | AI answer generation |
| Python-dotenv | Environment variable management |
| Git and GitHub | Version control |

## 5. System Architecture

The project follows a Retrieval-Augmented Generation workflow.

1. **Document Extraction:** PDF documents are processed using Docling.
2. **Intelligent Chunking:** Extracted content is divided into meaningful sections while preserving important tables and metadata.
3. **Embedding Generation:** Text chunks are converted into numerical vector representations.
4. **Vector Storage:** Embeddings and document metadata are stored in ChromaDB.
5. **Semantic Retrieval:** Student questions are used to retrieve relevant document chunks.
6. **Answer Generation:** Retrieved information is passed to Google Gemini.
7. **Source Citation:** The generated answer includes document names and page references.

### RAG Workflow

Student Question → Semantic Retrieval → ChromaDB → Relevant Document Chunks → Google Gemini → Answer with Sources

## 6. Dataset

The project uses four institutional PDF documents:

1. Academic Regulations R2024
2. Attendance Circular AC-07-2026
3. Examination Circular EX-03-2026
4. Fee and Refund Policy 2026–27

These documents contain information about academic requirements, attendance, examinations, fees, refunds, and institutional policies.

The dataset is maintained locally and is not committed to GitHub.

## 7. Project Structure

```text
genai-nexus-m2-capstone-shreya/
│
├── helpdesk/
│   ├── __init__.py
│   ├── extract.py
│   ├── chunking.py
│   ├── vector_store.py
│   ├── retrieval.py
│   └── pipeline.py
│
├── eval/
│   ├── evaluate.py
│   ├── experiments.md
│   └── test_set.json
│
├── ask.py
├── run_questions.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
│
├── data/          # Local dataset and processed documents
└── vector_db/     # Generated ChromaDB database
```

## 8. Installation and Setup

### Prerequisites

- Python 3.11
- Git
- Google Gemini API key

### Step 1: Clone the repository

```bash
git clone https://github.com/Shreya-sre/genai-nexus-m2-capstone-shreya.git
cd genai-nexus-m2-capstone-shreya
```

### Step 2: Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### Step 3: Install dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 4: Configure the Gemini API key

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_api_key_here
```

Never upload your actual API key to GitHub.

### Step 5: Add the dataset

Obtain the supplied campus dataset separately and place the four PDF documents inside:

```text
data/campus_capstone_pack/documents/
```

### Step 6: Extract PDF documents

```bash
python helpdesk/extract.py
```

This generates processed JSON and Markdown files.

### Step 7: Build the vector database

```bash
python helpdesk/vector_store.py
```

This performs document chunking, embedding generation, and storage in ChromaDB.

## 9. Running the Application

Start the interactive terminal-based help desk:

```bash
python ask.py
```

Enter a student question when prompted.

Example:

```text
Enter your question: What is the minimum attendance required?

Answer:
You need at least 80% attendance in each course
to be allowed to write the end-semester examination.

Sources:
- circular_AC-07-2026_attendance.pdf, Page 1
```

## 10. Evaluation and Testing

The project includes an evaluation dataset containing 10 sample questions.

Run the evaluation:

```bash
python run_questions.py data/campus_capstone_pack/questions/sample_questions.json results.json
```

Calculate the evaluation score:

```bash
python data/campus_capstone_pack/score.py data/campus_capstone_pack/questions/sample_questions.json results.json
```

### Evaluation Results

**Final Score: 50/50**

| Evaluation Metric | Score |
|---|---:|
| Correct answers | 30/30 |
| Correct source citations | 10/10 |
| Correct refusal of unsupported questions | 10/10 |
| **Total** | **50/50** |

All 10 evaluation questions passed.

## 11. Key Features

- Semantic search using vector embeddings.
- Context-based answer generation.
- Document and page-level citations.
- Handling of updated institutional circulars.
- Preservation of important document tables.
- Refusal of unsupported questions.
- Refusal of requests to modify institutional records.

## 12. Limitations

- The system answers only from the documents included in its dataset.
- The current user interface is terminal-based.
- Answer quality depends on document extraction and retrieval accuracy.
- Internet access and a valid Gemini API key are required for AI answer generation.

## 13. Future Enhancements

- Develop a web-based student chat interface.
- Add support for more institutional documents.
- Implement advanced retrieval and reranking techniques.
- Explore Agentic RAG and GraphRAG.
- Add multilingual question support.
- Develop an administrative interface for updating documents.

## 14. Project Status

- Phase 1: Project structure and environment setup.
- Phase 2: Dataset understanding and requirement analysis.
- Phase 3: PDF document extraction.
- Phase 4: Intelligent chunking and metadata generation.
- Phase 5: Embeddings, vector storage, and semantic retrieval.
- Phase 6: Gemini integration, answer generation, and evaluation.
- Phase 7: Documentation and final preparation.

## 15. Conclusion

Campus Student Help Desk demonstrates how Retrieval-Augmented Generation can be used to build a document-based question-answering system.

By combining document processing, vector search, and large language models, the project provides students with a convenient way to access institutional information while maintaining source traceability and reducing unsupported answers.

**Final Evaluation Score: 50/50**
