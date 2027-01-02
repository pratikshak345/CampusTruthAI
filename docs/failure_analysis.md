CampusTruth AI – Failure Analysis



1\. Experiment



The experiment evaluated a local Retrieval-Augmented Generation (RAG) question-answering system using the Qwen 2.5 1.5B model through Ollama.



The improvement experiment changed:



Chunk size: 1400 → 800 characters



Chunk overlap: 200 → 120 characters



LLM: Qwen 2.5 1.5B (unchanged)



The objective was to improve retrieval efficiency and response time while maintaining answer quality.



2\. Evaluation Results



Metric



Baseline



Latest Improved Run



Questions executed



25



25



Average response time



8.13 sec



3.99 sec



Unanswerable questions



5



5



Correct refusals



5/5\*



5/5\*



Chunk size



1400



800



Python memory after evaluation



26.61 MB



26.37 MB



\*The latest run automatically detected 4/5 correct refusals. The fifth refusal (Q25, student enrolment) was confirmed through manual review. The baseline refusal result is from the earlier evaluation run.



The latest evaluation recorded:



Python process memory before evaluation: 20.89 MB



Python process memory after evaluation: 26.37 MB



Answerable questions requiring manual review: 20



The latest average response time improved by approximately 51% compared with the baseline.



Note: Memory measurements are Python process memory readings, not total system RAM or Ollama model memory. Results can vary between runs.



3\. Major Failure Cases



Failure 1: University Name Identification



Expected: Anna University, Chennai.



Actual: The model stated that the university was not explicitly named in the retrieved evidence.



Verification: The university name is clearly printed on page 1 of the original PDF.



Cause: Document title and metadata were not prioritized during retrieval.



Proposed improvement: Extract document title and university metadata during PDF processing and prioritize page 1 for institution-related questions.



Failure 2: Artificial Intelligence Essentials



Expected: Artificial Intelligence Essentials.



Actual: The model incorrectly answered Algorithms.



Verification: Page 4 lists Artificial Intelligence Essentials and Algorithms as separate Semester IV subjects.



Cause: Weak retrieval and confusion between similar curriculum table entries.



Proposed improvement: Improve exact keyword matching and preserve structured course-table rows.



Failure 3: Programme Elective Streams



Expected: Intelligent Computing, Data Analytics, Robotics, Data Storage and Security, and Emerging Technology.



Actual: The model mixed elective categories with individual subjects from other semesters.



Cause: Curriculum tables were split across chunks, separating headings from their related entries.



Proposed improvement: Preserve table headers and rows during PDF extraction and use structured retrieval for elective-stream questions.



Additional Observed Errors



Python for Data Science credits: The model answered 3 credits. Page 3 confirms the correct value is 4 credits; TCP is 5.



Python for Data Science course details: One answer incorrectly attributed the course to external organizations rather than using the curriculum's course information.



Makerspace activities: The answer was partially correct but omitted some listed activities.



4\. What Improved



Average response time decreased from 8.13 to 3.99 seconds.



The local model continued to operate without a paid API.



The system provided source-page references for answers.



All five unanswerable questions were confirmed as correctly refused after manual review.



5\. Limitations



The automatic evaluation script checks refusal detection but does not automatically determine semantic correctness for answerable questions.



Therefore, the 20 answerable questions require manual review.



Table extraction and retrieval relevance still need improvement.



Small local language models may misunderstand table columns, course names, and document metadata.



Python process memory does not represent the complete memory footprint of the local LLM.



6\. Conclusion



Reducing chunk size and overlap improved response time in the latest evaluation compared with the baseline. However, answer quality still requires improvement, especially for university identification, course tables, elective streams, and credit-related questions.



The experiment demonstrates that a small open-source LLM can support private, document-based question answering locally. Further improvements should focus on structured PDF extraction, metadata-aware retrieval, table preservation, and manual or automated semantic answer verification.

