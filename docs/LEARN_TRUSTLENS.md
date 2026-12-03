# Learn TrustLens

This guide describes the implementation in this repository. TrustLens currently combines an explainable rules-based message detector with local URL-structure checks. **It does not contain a trained machine-learning model, a training dataset, or measured ML evaluation results.** The API says `model.status: not_configured` so the interface does not imply otherwise.

## 1. Product and user flow

TrustLens helps someone check a message before clicking a link, replying, sharing a code, or paying. A visitor pastes text into the public checker. The React component sends it to `POST /api/submissions/analyze`. Flask validates the text, runs message rules and URL checks, creates a cautious assessment and recommendation, and returns findings. The endpoint does not save the submitted text and never visits a URL. Signed-in users still have the existing community dashboard, which stores submitted reports and supports voting, search, trends, and live events.

## 2. Architecture

```mermaid
flowchart LR
  Person["Visitor"] --> React["React PublicAnalyzer"]
  React --> API["Flask submissions blueprint"]
  API --> Validate["Input validation"]
  Validate --> Rules["Rule detector"]
  Validate --> URL["Local URL parser"]
  Rules --> Assessment["Assessment and advice"]
  URL --> Assessment
  Assessment --> React
  Member["Signed-in member"] --> Dashboard["React Dashboard"]
  Dashboard --> Protected["JWT protected reports API"]
  Protected --> DB[("SQLAlchemy database")]
  Protected --> Cache["Redis or memory cache"]
  Protected --> Live["Socket.IO events"]
```

The public analysis path is synchronous because the current checks are lightweight. Community reports use the existing SQLAlchemy models. The project also retains authentication, rate limits, Redis dashboard caching with local fallback, Socket.IO, and operational health routes.

## 3. Folders and learning order

- `frontend/src/main.jsx`: application entry point, authentication state choice, and public checker selection.
- `frontend/src/components/PublicAnalyzer.jsx`: public input, API call, and result rendering.
- `frontend/src/services/api.js`: shared HTTP helper and JWT header handling.
- `backend/app/__init__.py`: Flask application factory, extension setup, blueprints, headers, and errors.
- `backend/app/controllers/submissions.py`: analysis and existing authenticated report routes.
- `backend/app/services/detector.py`: deterministic message rules and risk bands.
- `backend/app/services/url_analyzer.py`: local-only URL feature inspection.
- `backend/app/utils/validation.py`: sanitization and input parsing.
- `backend/app/models/`: SQLAlchemy user, submission, and vote models for community features.
- `backend/app/services/cache.py`: Redis and in-memory TTL cache adapter.
- `backend/tests/`: detector, URL and API tests.
- `docs/`: API, deployment, security, system design, interview and this learning guide.

Start with `PublicAnalyzer.jsx`, then follow its call into `api.js`, the `/analyze` handler, `detector.py`, and `url_analyzer.py`. After that, trace the signed-in path through `AuthContext.jsx`, `Dashboard.jsx`, the models, and tests.

## 4. Code walkthrough

### PublicAnalyzer

`analyze(event)` prevents the browser's default form submission, clears stale output, and sends `{content}` to the anonymous endpoint. On success it stores the actual response in component state; on failure it shows the server's error. The result UI derives its title from the returned assessment and renders only findings returned by the backend. It does not invent a confidence score or progress percentage.

### Flask analysis route

`analyze_anonymously()` obtains JSON, calls `sanitize_text` with a 5,000 character limit, then calls `analyze_content` and `analyze_urls`. The rule score and URL findings remain separate: the numerical `risk_score` is message-rule score only. URL findings can move the final category to `suspicious`, but are not silently added to that score. The response sets `stored` to false and explains the limitation of automated checks.

### Message detector

`analyze_content()` in `detector.py` checks a small set of high-signal phrases, contextual regular expressions, and `COMBINATION_RULES`. A combination rule contributes only when every listed signal is present; for example, UPI/payment request + reward language + approve/accept intent is stronger evidence than the word “UPI” alone. Reasons include a category and explanation. The optional `include_url_findings=False` mode is used by the anonymous route so message findings and URL findings remain separate. This is deterministic rules-based scoring, not ML. The score is a heuristic, not a calibrated probability.

The regression suite in `backend/tests/test_detector.py` has 11 fictional scam scenarios, four alternate scam phrasings, and 10 ordinary messages. It checks expected score bands and that message-only mode contains no URL findings. This verifies those examples only; it is not a representative real-world accuracy benchmark, and new wording may still be missed.

### URL analyzer

`analyze_urls()` extracts explicit HTTP(S) links and inspects their parsed structure. It never performs DNS resolution or an HTTP request, avoiding SSRF from user-controlled URLs. Findings such as an IP host, known shortener, punycode label, long address, many hostname labels, HTTP scheme, or embedded user information are warning signals, not proof of fraud. HTTPS is not proof that the site is safe.

### Community models and routes

`User`, `Submission`, and `Vote` define persisted community data. The protected submission route stores message text, detector output and metadata; votes have a database uniqueness constraint. This storage is separate from anonymous checking. `Dashboard.jsx` loads trending and trend endpoints and listens to Socket.IO events.

## 5. Technologies in learning order

1. JavaScript functions, React state, props, and controlled inputs.
2. HTTP methods, JSON, status codes, and async `fetch`.
3. Python functions, dictionaries, regular expressions, and Flask routes.
4. SQLAlchemy models, foreign keys, relationships, and transactions.
5. JWT authentication and route decorators.
6. Redis caching and Socket.IO event delivery.
7. Docker Compose, environment configuration, and GitHub Actions.

## 6. Exercises

1. Change one example message in `PublicAnalyzer.jsx`; verify that clicking it fills the field.
2. Add a detector test for a phrase in `test_detector.py` before changing a rule. Hint: test both the returned reason and score band.
3. Add a URL warning in `url_analyzer.py`. Hint: keep it local; do not fetch the hostname.
4. Add a field to the anonymous response and render it only when present. Hint: update `test_api.py` first.
5. Explain why a URL finding affects assessment but not `risk_score`. Consider how mixing measurements could mislead users.
6. Add a deletion endpoint for a user's stored community reports only after designing ownership checks and a database transaction.

## 7. Limitations to understand

- No reviewed/licensed dataset is included, so no model was trained and no performance metrics can honestly be reported.
- Rule scores are heuristic and are not probabilities.
- URL inspection checks visible text only and does not verify reputation, redirects, DNS, or page contents.
- Anonymous analysis is not persisted; existing community reporting remains authenticated and persists content.
- The SQLAlchemy app currently calls `create_all()` during startup; production deployments should use reviewed schema migrations rather than relying on it for schema evolution.

## 8. Roadmap for your study

Read the listed files in the order from section 3. Run the focused detector and URL tests, then read `test_api.py` to see how a full HTTP request is verified. Make one small change at a time, write a test for it, and trace the result from input to rendered output. Finish by explaining the trade-off between anonymous privacy and persistent community intelligence without claiming that either check proves legitimacy.

## 9. Run the code yourself

Use the exact Windows commands and service addresses in [RUN_TRUSTLENS.md](RUN_TRUSTLENS.md). That guide uses SQLite and requires neither Docker nor Redis for the basic checker. Follow [DEMO_TRUSTLENS.md](DEMO_TRUSTLENS.md) to compare three real API-backed cases.
