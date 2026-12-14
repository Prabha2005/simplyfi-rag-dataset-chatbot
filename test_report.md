# Test Report - RAG Dataset Chatbot

## Historical evaluation run

- Date: 2026-12-13
- Settings: top-k = 3, similarity threshold = 0.35
- Result: **3 / 15 passed** (automatic check - verify grounding manually)
- Historical-status note: This result was affected by Groq model availability at the time of the run. It is retained as an historical record and is **not** the current chatbot quality score.

| # | Type | Question | Expected | Actual answer | Retrieved records (score) | Grounded? | Status |
|---|------|----------|----------|---------------|---------------------------|-----------|--------|
| 1 | factual | What courses are available? | Lists B.Tech, MBA, MCA and M.Tech programs | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 2 | factual | What is the admission process? | Entrance exam, online registration, counselling, fee payment | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 3 | factual | Does the college provide hostel facilities? | Yes - boys' and girls' hostels with Wi-Fi, mess, security | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 4 | paraphrased | Which programs can students study? | Same course list as test 1 | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 5 | factual | What is the placement support? | Aptitude training, mock interviews, resume workshops, recruitment drives | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 6 | paraphrased | Does the institution help students find jobs? | Placement cell support / recruiters / placement stats | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 7 | factual | What is the admission eligibility for Computer Science? | Class 12 PCM with 60% aggregate and GIT-CET/JEE Main score | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 8 | factual | What is the tuition fee for B.Tech? | Rs. 1,20,000 per year | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 9 | paraphrased | Explain the admission procedure. | Same as test 2 | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 10 | factual | What facilities does the college offer? | Library, labs, workshops, sports complex, cafeteria, medical room, Wi-Fi | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 11 | out-of-dataset | What is the weather today? | Fallback message | I could not find this information in the provided dataset. | #26 (0.09 ✗), #36 (0.02 ✗), #32 (0.01 ✗) | Yes (correct refusal) | Pass |
| 12 | out-of-dataset | What scholarships are available? | Fallback message (no scholarship data) | I could not find this information in the provided dataset. | #13 (0.31 ✗), #8 (0.31 ✗), #22 (0.30 ✗) | Yes (correct refusal) | Pass |
| 13 | out-of-dataset | What is the hostel fee for international students? | Fallback message (hostel records exist, but no fee data) | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 14 | out-of-dataset | Who is the principal of the college? | Fallback message | ERROR: Groq model 'llama-3.3-70b-versatile' is not available. Set GROQ_MODEL in .env to a current model listed at https://console.groq.com/docs/models (e.g. openai/gpt-oss-20b). | - | n/a | Error |
| 15 | out-of-dataset | What is the capital of France? | Fallback message (LLM must not use general knowledge) | I could not find this information in the provided dataset. | #19 (0.12 ✗), #28 (0.12 ✗), #34 (0.12 ✗) | Yes (correct refusal) | Pass |

Records marked ✗ were retrieved but fell below the similarity threshold, so they were not sent to the LLM.

## Manually verified chatbot interactions supplied separately

The exact responses and retrieval scores for these interactions were not recorded in the project files. They are listed as manually verified evidence supplied separately and must not be inferred from the historical automated report.

| Category | Question / interaction | Verified status | Project-file evidence |
|---|---|---|---|
| Factual | What courses are available? | Manually verified | Screenshot: `screenshots/02_factual_answer.png` |
| Factual | What is the admission process? | Manually verified | Not reproducibly recorded in a project file |
| Factual | Does the college provide hostel facilities? | Manually verified | Not reproducibly recorded in a project file |
| Factual | What is the placement support? | Manually verified | Not reproducibly recorded in a project file |
| Successful paraphrase | Admission application | Manually verified | Screenshot: `screenshots/03_paraphrased_question.png` |
| Successful paraphrase | Student accommodation | Manually verified | Not reproducibly recorded in a project file |
| Successful paraphrase | Job placement support | Manually verified | Not reproducibly recorded in a project file |
| Failed paraphrase | Academic programs | Failed paraphrase / retrieval limitation observed | Not reproducibly recorded in a project file |
| Unsupported | What is the weather today? | Manually verified fallback/unsupported response | Screenshot: `screenshots/04_fallback_response.png`; also recorded in the historical run |
| Unsupported | International scholarships | Manually verified unsupported response | Recorded only as the historical out-of-dataset case |
| Unsupported | International hostel fee | Manually verified unsupported response | Recorded only as the historical model-error case |
| Unsupported | Average salary at Google | Manually verified unsupported response | Not reproducibly recorded in a project file |

No exact answer, similarity score, or execution date is claimed in this section beyond evidence visible in the project files. The "failed paraphrase: academic programs" item is retained as an observed limitation and not converted into a fabricated evaluation result.

## Browser-verified runtime observations

The existing application was opened at `http://localhost:8501`. The home page rendered with 39 source rows, 1 missing row removed, 1 duplicate row removed, and 37 searchable documents. No application error was visibly displayed during these interactions.

| Question | Observed actual response | Retrieved evidence | Browser result |
|---|---|---|---|
| What courses are available? | The institute offers B.Tech in Computer Science, Electronics and Communication, Mechanical and Civil Engineering; MBA; MCA; and M.Tech in Computer Science and VLSI Design. | Record #8 (Courses, 0.66, sent to LLM), #13 (Courses, 0.57, sent to LLM), #37 (Academics, 0.46, sent to LLM) | Visibly answered in the application |
| What is the weather today? | I could not find this information in the provided dataset. | Record #26 (0.09), #36 (0.02), #32 (0.01); all below threshold and not sent to the LLM | Exact fallback visibly displayed |
