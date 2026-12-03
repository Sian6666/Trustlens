# TrustLens Demonstration

This walkthrough uses fictional sample messages. The public analysis endpoint is real: the frontend sends the text to Flask and renders the returned assessment, reasons, URL findings, and safety advice. It does not display prewritten results.

## Run it

Follow [RUN_TRUSTLENS.md](RUN_TRUSTLENS.md), start the backend and frontend, and open `http://localhost:5173`.

## Bank KYC impersonation

Paste:

```text
ALERT: Your bank account will be blocked today. Complete KYC immediately at http://secure-bank.example/verify or your UPI access will be suspended.
```

Select **Check for scams**. Expect a high-risk or suspicious assessment based on rule hits for urgency, bank/account verification or suspension language, and the HTTP URL. The result lists only findings returned by Flask and advises against using the link or sending information. Exact score is the detector's heuristic, not a probability.

## Suspicious URL

Paste:

```text
Your parcel is waiting. Pay a delivery fee at http://bit.ly/parcel-check
```

Expect a shortened-link finding, a non-HTTPS warning, and message-rule findings for delivery/payment pressure where matched. No link is opened or resolved.

## No obvious warning signs

Paste:

```text
Hi, our study group is meeting at the library at 4 PM. See you there.
```

Expect “No obvious warning signs” when no configured rule or URL check matches. The displayed caveat explains that this does not prove the message is safe.

## Invalid input

Submit the form with an empty field. Browser validation should prevent the request. The backend also rejects empty and over-limit input with HTTP 400; those cases are covered by API tests.

## What the demo proves

The UI calls `/api/submissions/analyze` and displays actual API output. It demonstrates explainable rule checks and local URL structure inspection. It does not demonstrate ML, domain reputation, redirect resolution, link safety certification, or protection from every scam.
