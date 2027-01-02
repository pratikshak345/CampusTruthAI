CampusTruthAI – 3-Minute Demo Script



Duration: Approximately 3 minutes



0:00–0:25 | Introduction



Hello, I am Pratiksha Kamble.



I developed CampusTruthAI, a locally running AI-powered question-answering system. Its purpose is to help users retrieve information from lengthy university documents without manually searching through every page.



0:25–0:55 | Problem and Solution



University curriculum documents contain a lot of information, including subjects, credits, programme outcomes, and course structures.



Finding specific information manually can be time-consuming.



CampusTruthAI addresses this problem by processing a university PDF, retrieving relevant passages, and generating answers using a local language model.



0:55–1:40 | Live Application Demo



This is the CampusTruthAI application, running locally through Streamlit.



I have loaded Anna University's 2025 B.Tech Artificial Intelligence and Data Science curriculum, which contains 57 pages.



I will ask a question: "Which subjects are included in Semester VI?"



The system searches the document, retrieves relevant passages, and generates an answer.



It also provides supporting page references so users can verify the information in the original document.



I can also ask questions about course credits, programme outcomes, and curriculum details.



1:40–2:10 | Technology and On-Device AI



The application uses Python, PyMuPDF, BM25-based retrieval, Streamlit, and Qwen2.5 1.5B through Ollama.



The language model runs locally instead of relying on a paid cloud API.



This approach can help reduce external data sharing, improve control over document privacy, and avoid per-request cloud model charges.



2:10–2:40 | Evaluation and Improvement



I created a dataset of 25 questions, including answerable and unanswerable questions.



I measured response time, Python process memory usage, and refusal behaviour.



After changing the document chunking configuration, average response time decreased from 8.13 seconds to 3.99 seconds in my recorded experiment.



I also manually reviewed the unanswerable questions and documented important failures and possible fixes.



2:40–3:00 | University Scoring and Conclusion



In addition, I created a comparative scoring system for 25 private universities in India using six weighted criteria, including AI programmes, research, industry partnerships, placements, and infrastructure.



This project helped me gain practical experience in local LLMs, RAG, evaluation, and data analysis.



Thank you for watching my demonstration.

