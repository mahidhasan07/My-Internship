# Phase 6: RAG backend and answer rules (Member 5)

The backend is one function. The Streamlit view (Phase 7) calls it and only displays the result.

```python
from Controller import answer_question

reply = answer_question("What documents do I need for a personal loan?", history=[])
```

`history` is optional: a list of `{"role": "user" | "assistant", "content": str}` used to understand
short follow-up questions ("and the tenure?").

## What comes back

| Field | Type | Meaning |
|---|---|---|
| `status` | str | `answered`, `passages` (no language model: document text shown), `no_information`, `location`, `refused`, `clarify`, `invalid_input` or `error` |
| `answer` | str | Markdown to show the user (always present, never empty) |
| `sources` | list | `{"title", "section", "url", "page", "score"}` for the documents that support the answer |
| `route` | str | `guide`, `documents`, `location`, `safety` or `small_talk` |
| `category` | str or None | `deposit`, `loan` or `service` (guessed from the question) |
| `notice` | str, optional | caution to show under the answer (unverified figures, rates change, technical error) |
| `locations` | dict, optional | the raw branch/ATM search result (location route) |
| `latency_ms` | float | time taken |
| `suggestions` | list of str | follow-up or "Did you mean ...?" questions, shown as buttons |
| `forms` | list, guides | official PDF forms to download: `{"id", "title", "title_bn", "file", "url", "path"}` |
| `images` | list, guides | pictures to show: `{"file", "caption", "wide"}` |
| `links` | list, guides | official pages: `{"label", "url"}` |
| `corrected` | str, optional | the question after spelling correction ("acount" → "account") |
| `guide_id` | str, guides | which guide answered |

## Flow

```
question
  │
  ├─ 1. Safety rules (Controller/safety.py) ── empty / too long ────────────► invalid_input
  │                                          ├─ PIN, OTP, card number ───────► refused (warning)
  │                                          ├─ balance, transfer, approve loan ► refused (scope)
  │                                          ├─ "hi", "thanks" ──────────────► answered (greeting)
  │                                          ├─ "loan" (too broad) ──────────► clarify (examples)
  │                                          └─ Islami banking (no data) ─────► no_information
  │
  │     (a broad word such as "account" also gets topic buttons: "Did you mean ...?")
  │
  ├─ 1b. Spelling correction with words from the documents and guides (Model/keyword_search.py)
  │
  ├─ 2. Router (Controller/router.py) ── "ATM in Sylhet", "branch near ..." ──► SQLite location search
  │                                                                             (Model/location_db.py)
  │                                                                             → list built from records,
  │                                                                               no language model
  ├─ 2b. Guides (Controller/guide_matcher.py, data/knowledge/guides.json): 41 step-by-step tasks
  │        "How do I change my mobile number?", "open account online", Bangla questions ...
  │        score ≥ 0.60 (≥ 0.85 for fact questions like "how many", "limit") ─► answered, route guide:
  │        numbered steps (Bangla steps for Bangla questions), PDF forms, pictures, related questions
  │
  ├─ 3. Hybrid retrieval (Model/retriever.py): ChromaDB vector search (cosine ≥ 0.30)
  │        + BM25 keyword search (Bangla text, exact names such as DESCO, BEFTN), re-ranked
  │        nothing relevant ─────────────► no_information + "Did you mean ...?" buttons from the guides
  │        knowledge base missing ───────────────────────────────────────────► error
  │
  ├─ 4. Prompt (Controller/prompt_builder.py): system rules + numbered passages [1]..[n] (≤ 6,000 chars)
  ├─ 5. Language model, temperature 0 (Model/llm.py): Qwen2.5:7B through Ollama on the PC, or an
  │     OpenAI-compatible API online (LLM_API_KEY)
  │        no model available ─► passages: the two best passages (only if rank score ≥ 0.5)
  │
  └─ 6. Answer checks (Controller/chatbot_controller.py)
           empty, or "I don't have that information" only ─► no_information (fallback)
           cited [n] → sources; figures not found in the passages → notice
           question or answer about rates, fees, charges → "confirm with the branch" notice
```

## The answer rules (system prompt)

1. Use only the numbered passages; no outside knowledge.
2. If no passage answers the question, say exactly "I don't have that information in the Sonali Bank documents I can use."
3. Never invent or estimate amounts, rates, fees, limits, dates, eligibility or documents; copy figures exactly.
4. Cite passages as [1], [2].
5. Translate Bangla passages into English when the question is in English.
6. No PINs, OTPs, passwords or card numbers; no account data; no loan approvals or promises.
7. Answer in the question's language (English or Bangla), about 150 words at most, numbered steps for how-to.
8. Remind the user that rates and charges change.
9. Keep conditions and exceptions exactly; never turn "some" into "all".
10. Do not draw conclusions the passages do not state.

## Tests

`tests/test_chatbot_controller.py` replaces retrieval, the model and the location search with fakes and checks
each path above, including: grounded answer with the right source, prompt content, no-result fallback without
calling the model, model "no information" reply, empty model output, model down, knowledge base missing,
invented figure flagged, figure from context not flagged, rate notice, unsafe questions never reaching retrieval,
location answers built from records, location not found and database missing, the context size limit, and the
reply contract on every path. `scripts/evaluate.py` runs the 21-question set end to end with the real model.
