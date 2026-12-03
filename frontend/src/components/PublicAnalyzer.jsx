import React, { useState } from "react";
import { ArrowRight, ShieldAlert, ShieldCheck } from "lucide-react";
import { api } from "../services/api.js";

const examples = [
  "Your bank account is blocked. Share your OTP now to restore access.",
  "Your parcel is waiting. Pay a small delivery fee at http://bit.ly/parcel",
];

export function PublicAnalyzer({ onSignIn }) {
  const [content, setContent] = useState("");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function analyze(event) {
    event.preventDefault();
    setLoading(true);
    setError("");
    setResult(null);
    try {
      setResult(await api("/submissions/analyze", { method: "POST", body: { content } }));
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  const risk = result?.assessment;
  return (
    <section className="public-home">
      <div className="public-intro">
        <span className="eyebrow">Personal digital safety</span>
        <h1>Check before you click, reply or pay.</h1>
        <p>Paste a suspicious message or link. TrustLens checks for common scam warning signs and explains what to do next.</p>
      </div>
      <form className="panel public-analyzer" onSubmit={analyze}>
        <label htmlFor="message-to-check">Suspicious message or link</label>
        <textarea id="message-to-check" maxLength={5000} value={content} onChange={(event) => setContent(event.target.value)} placeholder="Paste the message here. Do not include passwords or one-time codes." required />
        <div className="public-form-footer">
          <span>{content.length}/5000 · Checked without saving</span>
          <button className="primary-button" disabled={loading || !content.trim()}>{loading ? "Checking..." : "Check for scams"}<ArrowRight size={16} /></button>
        </div>
        <div className="example-list"><span>Try an example</span>{examples.map((example) => <button type="button" key={example} onClick={() => setContent(example)}>{example}</button>)}</div>
        {error && <p className="error-text" role="alert">{error}</p>}
        {result && <article className={`public-result ${risk}`} aria-live="polite">
          <div className="result-title">{risk === "high" ? <ShieldAlert /> : <ShieldCheck />}<div><span className="eyebrow">Assessment</span><h2>{risk === "high" ? "High risk" : risk === "suspicious" ? "Suspicious" : "No obvious warning signs"}</h2></div></div>
          <p>{result.recommended_action}</p>
          {result.rule_findings.length > 0 && <div className="finding-group"><strong>Message warning signs</strong>{result.rule_findings.map((item, index) => <div key={`${item.label}-${index}`}><b>{item.label}</b><span>{item.explanation}</span></div>)}</div>}
          {result.url_findings.length > 0 && <div className="finding-group"><strong>Link checks</strong>{result.url_findings.map((item, index) => <div key={`${item.label}-${index}`}><b>{item.label}</b><span>{item.explanation}</span></div>)}</div>}
          <small>{result.disclaimer}</small>
        </article>}
      </form>
      <div className="privacy-note"><ShieldCheck size={18} /><p><strong>Your check stays private.</strong> This quick analysis is processed for the response and is not added to the community report history.</p></div>
      <div className="how-it-works"><div><span>01</span><strong>Paste</strong><p>Share the message text or URL you are unsure about.</p></div><div><span>02</span><strong>Review</strong><p>See the specific warning signs detected by local checks.</p></div><div><span>03</span><strong>Verify</strong><p>Use an official contact channel before taking action.</p></div></div>
      <button className="community-link" onClick={onSignIn}>Sign in for community reports and live trends</button>
    </section>
  );
}
