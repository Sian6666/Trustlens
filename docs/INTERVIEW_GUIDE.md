# TrustLens Interview Guide

## 30-second introduction

“TrustLens is a scam-checking application. Visitors can anonymously paste a suspicious message and get rule-based warning signs and local URL-structure checks without the content being stored or links being opened. Signed-in users can also submit community reports, vote, search reports, and view trends. I kept the message score, URL findings, and ML status distinct so the product does not imply a probability or model that it does not have.”

## One-minute architecture explanation

“The frontend is React and calls a Flask API through a shared fetch helper. The public analysis route validates a bounded input, runs deterministic message rules and a URL parser that never makes network requests, and returns an assessment, evidence, advice, and limitations. The public endpoint does not write to the database. The existing authenticated community workflow uses JWTs, SQLAlchemy models for users, submissions, and votes, rate limits, Redis-backed dashboard caching with a memory fallback, and Socket.IO updates. Tests cover core detector behavior and API flows.”

## Three-minute technical walkthrough

Trace `PublicAnalyzer.jsx` → `api.js` → `analyze_anonymously()` in `submissions.py` → `sanitize_text()` → `analyze_content()` and `analyze_urls()` → JSON response → result component. Then contrast it with the authenticated report path, which deliberately persists community submissions and emits events. Explain the trust boundary: user-provided URLs are parsed as strings only; the server never follows them. Explain the detector boundary: weighted rules are interpretable but can produce false positives and false negatives. No ML model or dataset exists in this codebase, so the output explicitly reports ML as not configured.

## Likely questions

**Is the detector machine learning?** No. It is explainable rules and regex. Calling it ML would be inaccurate. A future model needs a suitable licensed dataset, duplicate/leakage checks, a held-out test set, class metrics, calibration review, and comparison against this baseline.

**Why allow anonymous checks?** The product's core safety action should have low friction. The anonymous endpoint does not persist the submitted text. Community reports remain authenticated because they are shared and voted on.

**Can this tell someone a link is safe?** No. It checks visible URL structure for warning signs. No findings mean only that these checks found no obvious signal.

**Why not fetch links to inspect them?** A server-side fetch creates SSRF and redirect risks. The current implementation avoids that entire network boundary.

**Why use separate `risk_score` and URL findings?** The score comes only from message rules. URL heuristics are a separate evidence source; combining arbitrary weights would create a misleading precision. A URL finding can affect the broad assessment without pretending to be a calibrated score.

**How would you add an ML model responsibly?** First establish data provenance and permitted use, inspect labels and duplicates, split train/test before fitting vectorizers, compare word and character TF-IDF with Logistic Regression and Linear SVM on the same split, inspect false positives/negatives, measure latency, and only integrate if results offer a defensible benefit. Keep its prediction separate from rules and URL results.

**What would you improve next?** Add an explicit privacy choice and deletion flow for persisted community reports, replace startup `create_all()` schema management with reviewed migrations, and pursue a properly sourced dataset before model work.

## Engineering decisions

- Flask and React were retained because they already support the current monolith.
- The public analysis endpoint is synchronous because its local checks are fast and do not need a queue.
- No schema change was needed for anonymous checks, so existing databases remain structurally compatible.
- URL inspection is local only to avoid unsafe fetching.
- No fabricated ML scores or benchmark claims are included.

## Rule coverage and its test boundary

The detector uses multi-signal rules for bank account pressure, UPI reward/approval requests, OTP or credential disclosure, recruitment fees, remote support access, guaranteed investment returns, delivery personal-data requests, authority threats with financial coercion, prize advance fees, and account-code forwarding. The test suite includes 11 fictional scam examples, four alternate phrasings, and 10 benign messages. All are regression examples written by the project, not external validation data. Do not describe these results as real-world accuracy or universal detection. Anonymous API response keeps message-rule findings separate from URL-analysis findings.
