# LLM / Tool Usage Notes

## Tool Used

Claude, chatgpt .

### Prompt 1 —

## Example Prompts Used
technique of few shot techniques , personia , examples so that the llm will give the proper results 

You are a senior full-stack engineer.

Read the uploaded Arbix AI practical exercise specification carefully.

Now build a minimal, clean, working solution within a 90-minute time-box mindset.

Constraints:
- Do NOT over-engineer
- Focus on correctness, validation, logging, and clarity
- Keep code simple and production-like

Backend:
- Use FastAPI
- Implement POST /score endpoint
- Add proper validation using Pydantic
- Return request_id, score, reason_codes (exactly 3), timestamp
- Use simple rule-based scoring (no ML)
- Add structured logging for each request

Frontend:
- Minimal React app (Vite)
- Form with required fields
- Call backend API
- Display score + reason_codes
- Handle loading + errors

Testing:
- Add at least 2 tests (1 success, 1 failure)

Structure:
- /backend
- /frontend
- README.md
- LLM_NOTES.md

Important:
- Keep implementation simple and clean
- Avoid unnecessary features (no auth, no DB unless trivial)
- Prioritize working end-to-end flow

Generate code step-by-step, starting with backend.

---



### Prompt 2 — Project scaffolding
> "Read the uploaded Arbix AI practical exercise specification carefully. Now build a minimal, clean, working solution. Start with the backend using FastAPI, Pydantic validation, structured logging, and async functionality."

### Prompt 3 — Frontend generation
> "Create a React frontend with Vite. Keep only essential fields. Ensure the API call works correctly. Add basic error handling and loading state. Also maintain request and response logs in a log file and console."

### Prompt 4 — Test generation
> "Add at least 2 unit tests — 1 happy-path and 1 validation/error-path — using pytest-asyncio and httpx AsyncClient."


## What I Improved or Corrected After Reviewing Tool Output

**Scoring formula review:** After the initial code was generated, I reviewed the scoring weights and sub-score mappings to ensure they produce sensible results across edge cases:
- Verified that a perfect applicant (100 repayment, >10L income, 10+ acres) scores close to 100.
- Verified that a worst-case applicant (0 repayment, <2L income, <1 acre) scores around 18 — low but not zero, which is reasonable.
- Confirmed that exactly 3 reason codes are always returned regardless of input combination.

**Validation edge cases:** Checked that whitespace-only `crop_type` values (e.g., `"   "`) are correctly rejected by the `field_validator`, not just empty strings.

**Logging safety:** Confirmed the audit logger does not include any fields that could be considered sensitive (no personal identifiers, no raw request headers).

