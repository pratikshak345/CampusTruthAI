# CampusTruthAI – Local AI-Powered University Document Assistant

CampusTruthAI is a locally hosted Retrieval-Augmented Generation (RAG) application that answers questions from university curriculum documents using an open-source language model.

It retrieves relevant document passages, generates evidence-based answers, and displays source-page references. It also includes a 25-question evaluation and a comparative scoring study of 25 private universities in India for AI-enabled campus readiness.

## Features

- Ask natural-language questions about university curriculum documents.
- Extract PDF text and page information locally.
- Retrieve relevant passages using BM25.
- Generate answers using Qwen 2.5 1.5B through Ollama.
- Display source-page references.
- Refuse questions when document evidence is unavailable.
- Evaluate the application with 25 test questions.
- Compare baseline and improved chunking configurations.
- Score and rank 25 private universities using a documented methodology.
- View the application through a Streamlit interface.

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| Interface | Streamlit |
| LLM | Qwen 2.5 1.5B |
| Local model runtime | Ollama |
| PDF extraction | PyMuPDF |
| Retrieval | BM25 |
| Evaluation | Python, CSV, psutil |
| Excel reporting | openpyxl |

## System Architecture

1. **PDF Input:** Load the university curriculum document.
2. **Text Extraction:** Extract text and page information using PyMuPDF.
3. **Chunking:** Divide the extracted content into smaller overlapping passages.
4. **Retrieval:** Retrieve relevant passages using BM25.
5. **Answer Generation:** Send retrieved evidence to the local Qwen model through Ollama.
6. **Source Display:** Display answers with relevant PDF page references.

## Dataset

The document used for the RAG application is a publicly available 57-page Anna University B.Tech. Artificial Intelligence and Data Science curriculum.

- Institution: Anna University, Chennai
- Programme: B.Tech. Artificial Intelligence and Data Science
- Regulations: 2025
- Source: https://skec.edu.in/assets/doc/Curriculum_Syllabus/AI_And_DS.pdf

Local document path:

`data/documents/anna_university_ai_ds.pdf`

## Requirements

- Windows, Linux, or macOS
- Python 3.10 or later
- Ollama
- Qwen 2.5 1.5B model
- At least 8 GB RAM recommended

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/pratikshak345/CampusTruthAI.git
cd CampusTruthAI
```

### 2. Create a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Install Ollama and download the model

Download Ollama:

https://ollama.com/download

Pull the model:

```bash
ollama pull qwen2.5:1.5b
```

Ensure the Ollama service is running.

### 5. Run the application

```bash
python -m streamlit run app/ui.py
```

Open the local URL displayed in the terminal, usually:

http://localhost:8501

## Evaluation

The application was evaluated using 25 questions:

- 10 easy questions
- 10 challenging questions
- 5 unanswerable questions

Two chunking configurations were compared while keeping the language model unchanged.

| Metric | Baseline | Improved |
|---|---:|---:|
| Chunk size | 1400 | 800 |
| Chunk overlap | 200 | 120 |
| Average response time | 8.13 sec | 3.99 sec |
| Questions evaluated | 25 | 25 |
| Python process memory after evaluation | 26.61 MB | 26.37 MB |

The measured average response time decreased by approximately 51%.

For unanswerable questions, four of five refusals were automatically identified. Manual review confirmed the fifth refusal as correct, giving 5/5 manually verified refusals.

The 20 answerable questions require manual semantic correctness assessment. Therefore, an overall answer accuracy percentage is not claimed.

Memory figures refer to the Python evaluation process, not total Ollama or system memory.

Detailed evaluation files are available in `results/`.

## University Scoring Study

The project also includes a comparative study of 25 private universities in India to assess their potential fit for AI-enabled campus initiatives.

The scoring framework uses six weighted categories:

| Category | Weight |
|---|---:|
| NIRF reputation | 25 |
| AI/DS programmes | 25 |
| AI research and innovation | 20 |
| Industry partnerships | 15 |
| Placement outcomes | 10 |
| Technology infrastructure | 5 |
| **Total** | **100** |

Scores are comparative research estimates based on collected public evidence, not official university rankings.

The top five universities according to the project's scoring model are:

| Rank | University | Score |
|---:|---|---:|
| 1 | Manipal Academy of Higher Education | 91.5 |
| 2 | SRM Institute of Science and Technology | 91.3 |
| 3 | BITS Pilani | 90.7 |
| 4 | KIIT | 90.3 |
| 5 | Vellore Institute of Technology | 90.3 |

The complete scores and evidence notes are provided in `results/university_scoring.csv` and `docs/University_scoring.xlsx`.

See `docs/scoring_methodology.md` for the scoring framework.

## Failure Analysis

The evaluation identified challenges involving:

- University identification from document headers.
- Similar course names and course details.
- Retrieval of programme elective lists.
- Course credit extraction from curriculum tables.

The experiment and proposed corrective actions are documented in `docs/failure_analysis.md`.

## Project Structure

```text
CampusTruthAI/
├── app/
│   ├── ui.py
│   ├── qa_engine.py
│   ├── retriever.py
│   ├── chunker.py
│   ├── pdf_processor.py
│   ├── evaluate.py
│   └── verify_pages.py
├── data/
│   ├── documents/
│   │   └── anna_university_ai_ds.pdf
│   └── processed/
│       ├── pages.json
│       └── chunks.json
├── evaluation/
│   └── questions.json
├── results/
│   ├── baseline_results.csv
│   ├── improved_results.csv
│   ├── final_evaluation.csv
│   ├── evaluation_summary.csv
│   └── university_scoring.csv
├── docs/
│   ├── failure_analysis.md
│   ├── scoring_methodology.md
│   └── University_scoring.xlsx
├── requirements.txt
├── build_workbook.py
└── README.md
```

## Limitations

- Small language models may misunderstand complex tables and similar course names.
- Retrieval quality depends on PDF extraction and chunking.
- Answerable-question accuracy requires manual semantic evaluation.
- Local inference performance depends on available hardware.
- The RAG application currently focuses on the supplied curriculum document.
- University scores depend on the availability and quality of public evidence.

## Future Improvements

- Improve table-aware PDF extraction.
- Add metadata-based retrieval.
- Improve semantic search and reranking.
- Expand evaluation with semantic answer checking.
- Support multiple university documents.
- Improve hallucination detection and source verification.

## Privacy and On-Device AI

CampusTruthAI uses a locally hosted language model instead of a paid external LLM API.

Benefits include:

- Greater control over document privacy.
- No per-question cloud LLM API charges.
- Local document processing and inference.
- Ability to run without an external LLM service after downloading the model and dependencies.

## Author

Pratiksha Kamble

GitHub: https://github.com/pratikshak345

Project: CampusTruthAI
