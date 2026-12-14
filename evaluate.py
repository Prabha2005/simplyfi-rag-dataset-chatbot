"""Run the test questions and write test_report.md.   Usage: python evaluate.py

Pass/Fail is an automatic heuristic:
  * answerable question -> an expected record was retrieved, the bot did not refuse,
    and the answer contains at least one expected keyword
  * unanswerable question -> the bot returned the exact fallback message
Always read the actual answers and confirm the 'Grounded?' column manually.
"""
import sys
from datetime import date

from src.config import FALLBACK_MESSAGE, SIMILARITY_THRESHOLD, TOP_K
from src.llm import LLMError

# type: factual | paraphrased | out-of-dataset
# expected_ids: dataset record ids that should be retrieved; keywords: any-of match in the answer
TEST_CASES = [
    {"type": "factual", "q": "What courses are available?", "ids": [8],
     "keywords": ["B.Tech", "MBA", "MCA"], "expected": "Lists B.Tech, MBA, MCA and M.Tech programs"},
    {"type": "factual", "q": "What is the admission process?", "ids": [1],
     "keywords": ["entrance", "counselling"], "expected": "Entrance exam, online registration, counselling, fee payment"},
    {"type": "factual", "q": "Does the college provide hostel facilities?", "ids": [18],
     "keywords": ["yes", "hostel"], "expected": "Yes - boys' and girls' hostels with Wi-Fi, mess, security"},
    {"type": "paraphrased", "q": "Which programs can students study?", "ids": [8],
     "keywords": ["B.Tech", "MBA", "MCA"], "expected": "Same course list as test 1"},
    {"type": "factual", "q": "What is the placement support?", "ids": [21],
     "keywords": ["interview", "aptitude", "recruitment"], "expected": "Aptitude training, mock interviews, resume workshops, recruitment drives"},
    {"type": "paraphrased", "q": "Does the institution help students find jobs?", "ids": [21, 22, 23],
     "keywords": ["placement", "recruit", "interview"], "expected": "Placement cell support / recruiters / placement stats"},
    {"type": "factual", "q": "What is the admission eligibility for Computer Science?", "ids": [2],
     "keywords": ["60%"], "expected": "Class 12 PCM with 60% aggregate and GIT-CET/JEE Main score"},
    {"type": "factual", "q": "What is the tuition fee for B.Tech?", "ids": [14],
     "keywords": ["1,20,000", "120,000"], "expected": "Rs. 1,20,000 per year"},
    {"type": "paraphrased", "q": "Explain the admission procedure.", "ids": [1],
     "keywords": ["entrance", "counselling"], "expected": "Same as test 2"},
    {"type": "factual", "q": "What facilities does the college offer?", "ids": [25],
     "keywords": ["library", "labs", "wi-fi"], "expected": "Library, labs, workshops, sports complex, cafeteria, medical room, Wi-Fi"},
    {"type": "out-of-dataset", "q": "What is the weather today?", "ids": [], "keywords": [],
     "expected": "Fallback message"},
    {"type": "out-of-dataset", "q": "What scholarships are available?", "ids": [], "keywords": [],
     "expected": "Fallback message (no scholarship data)"},
    {"type": "out-of-dataset", "q": "What is the hostel fee for international students?", "ids": [], "keywords": [],
     "expected": "Fallback message (hostel records exist, but no fee data)"},
    {"type": "out-of-dataset", "q": "Who is the principal of the college?", "ids": [], "keywords": [],
     "expected": "Fallback message"},
    {"type": "out-of-dataset", "q": "What is the capital of France?", "ids": [], "keywords": [],
     "expected": "Fallback message (LLM must not use general knowledge)"},
]


def run_case(bot, case):
    try:
        result = bot.ask(case["q"])
    except LLMError as exc:
        return {"answer": f"ERROR: {exc}", "retrieved": "-", "grounded": "n/a", "status": "Error"}
    retrieved = [s["source_id"] for s in result.sources]
    shown = ", ".join(f"#{s['source_id']} ({s['score']:.2f}{'' if s['used_in_prompt'] else ' ✗'})"
                      for s in result.sources)
    if case["type"] == "out-of-dataset":
        ok = result.answer == FALLBACK_MESSAGE
        grounded = "Yes (correct refusal)" if ok else "No (answered without data)"
    else:
        id_hit = any(i in retrieved for i in case["ids"])
        kw_hit = any(k.lower() in result.answer.lower() for k in case["keywords"])
        ok = result.answered and id_hit and kw_hit
        grounded = "Yes" if ok else "Check manually"
    return {"answer": result.answer, "retrieved": shown, "grounded": grounded, "status": "Pass" if ok else "Fail"}


def _cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def render_report(results=None):
    lines = ["# Test Report - RAG Dataset Chatbot", ""]
    if results is None:
        lines += ["_Status: not run yet. Run `python evaluate.py` to fill in the actual answers._", ""]
    else:
        passed = sum(r["status"] == "Pass" for _, r in results)
        lines += [f"- Date: {date.today().isoformat()}",
                  f"- Settings: top-k = {TOP_K}, similarity threshold = {SIMILARITY_THRESHOLD}",
                  f"- Result: **{passed} / {len(results)} passed** (automatic check - verify grounding manually)", ""]
    lines += ["| # | Type | Question | Expected | Actual answer | Retrieved records (score) | Grounded? | Status |",
              "|---|------|----------|----------|---------------|---------------------------|-----------|--------|"]
    for n, case in enumerate(TEST_CASES, 1):
        r = results[n - 1][1] if results else {"answer": "_run evaluate.py_", "retrieved": "-", "grounded": "-", "status": "-"}
        lines.append(f"| {n} | {case['type']} | {_cell(case['q'])} | {_cell(case['expected'])} | "
                     f"{_cell(r['answer'])} | {_cell(r['retrieved'])} | {r['grounded']} | {r['status']} |")
    lines += ["", "Records marked ✗ were retrieved but fell below the similarity threshold, so they were not sent to the LLM.", ""]
    return "\n".join(lines)


def main():
    from src.chatbot import build_chatbot

    bot, _ = build_chatbot()
    if not bot.llm.is_configured:
        sys.exit("GROQ_API_KEY is not set. Add it to .env first.")
    results = []
    for n, case in enumerate(TEST_CASES, 1):
        r = run_case(bot, case)
        results.append((case, r))
        print(f"[{n:02d}] {r['status']}  {case['q']}")
    with open("test_report.md", "w", encoding="utf-8") as f:
        f.write(render_report(results))
    print("\nWrote test_report.md")


if __name__ == "__main__":
    main()