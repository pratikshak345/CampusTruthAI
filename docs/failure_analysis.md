CampusTruth AI – Failure Analysis



Experiment



Changed chunk size from 1400 to 800 characters and overlap from 200 to 120 characters. Kept the Qwen 2.5 1.5B model unchanged.



Before and After



Metric



Baseline



Improved



Questions executed



25



25



Average response time



8.13 seconds



2.93 seconds



Unanswerable questions correctly refused



5/5



5/5



Chunk size



1400



800



Python memory after evaluation



26.61 MB



26.73 MB



Three Major Failure Cases



1\. University name identification



Expected: Anna University, Chennai.



Actual: Model could not identify the university.



Cause: Relevant title information was not retrieved.



Proposed fix: Add document metadata extraction and title prioritization.



2\. Artificial Intelligence Essentials



Expected: Artificial Intelligence Essentials.



Actual: Model incorrectly answered Algorithms.



Cause: Similar curriculum terms and weak table retrieval.



Proposed fix: Improve exact keyword matching and structured table extraction.



3\. Programme elective streams



Expected: Intelligent Computing, Data Analytics, Robotics, Data Storage and Security, Emerging Technology.



Actual: Model mixed elective categories with individual subjects.



Cause: Curriculum tables were split across chunks.



Proposed fix: Preserve table rows and headers during PDF processing.



Conclusion



Reducing chunk size improved average response time by approximately 64%. However, answer quality did not show a clear improvement. All five unanswerable questions were correctly refused. Further work is required on table extraction, retrieval relevance and answer verification.



Note: Answerable-question accuracy requires manual assessment. The automatic evaluation script does not calculate it.

