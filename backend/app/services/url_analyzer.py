import ipaddress
import re
from urllib.parse import urlsplit


SHORTENERS = {"bit.ly", "t.co", "tinyurl.com", "is.gd", "cutt.ly", "goo.gl"}
URL_PATTERN = re.compile(
    r"(?:https?://[^\s<>\"']+|(?<![@\w])(?:www\.)?(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,}(?:/[^\s<>\"']*)?)",
    re.IGNORECASE,
)


def analyze_urls(text):
    """Inspect URL text locally. This function never resolves or requests a host."""
    findings = []
    for raw_url in URL_PATTERN.findall(text):
        candidate = raw_url.rstrip(".,;!?)]")
        if not candidate.lower().startswith(("http://", "https://")):
            candidate = f"http://{candidate}"
        try:
            parsed = urlsplit(candidate)
            host = (parsed.hostname or "").rstrip(".").lower()
            if parsed.scheme not in {"http", "https"} or not host:
                findings.append(_finding("Malformed or unsupported link", "This link does not use a supported web address format."))
                continue
            if parsed.username or parsed.password:
                findings.append(_finding("Login details embedded in link", "The address contains user information before its hostname, which can disguise where it leads."))
            try:
                ipaddress.ip_address(host.strip("[]"))
                findings.append(_finding("Link uses an IP address", "The destination is written as a numeric address instead of a recognisable domain."))
            except ValueError:
                pass
            if host in SHORTENERS:
                findings.append(_finding("Shortened link", "The final destination is hidden until the link is opened."))
            if host.startswith("xn--") or ".xn--" in host:
                findings.append(_finding("Internationalised domain encoding", "The domain uses punycode encoding, which can make lookalike names harder to recognise."))
            if len(candidate) > 120:
                findings.append(_finding("Unusually long link", "Long addresses can hide their meaningful destination among extra characters."))
            labels = host.split(".")
            if len(labels) >= 5:
                findings.append(_finding("Many domain levels", "This address has several subdomain levels. Check the registered domain carefully."))
            if parsed.scheme == "http":
                findings.append(_finding("Link does not use HTTPS", "The connection is not encrypted in transit. HTTPS alone would not prove a site is trustworthy."))
        except ValueError:
            findings.append(_finding("Malformed link", "The address could not be parsed safely."))
    return findings


def _finding(label, explanation):
    return {"label": label, "explanation": explanation, "source": "url_analysis"}
