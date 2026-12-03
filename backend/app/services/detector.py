import math
import re
from urllib.parse import urlparse

KEYWORD_RULES = {
    "claim now": (18, "reward bait"),
    "limited time": (12, "pressure"),
    "gift card": (20, "payment diversion"),
    "processing fee": (18, "advance fee"),
    "lottery": (20, "reward bait"),
    "winner": (14, "reward bait"),
    "double your money": (24, "unrealistic return"),
    "risk free": (16, "unrealistic return"),
    "act now": (12, "pressure"),
    "click here": (8, "link lure"),
}

PATTERN_RULES = [
    (re.compile(r"https?://(?:bit\.ly|tinyurl\.com|t\.co|goo\.gl|cutt\.ly|is\.gd|buff\.ly)/\S+", re.I), 24, "shortened link", "link obfuscation"),
    (re.compile(r"\b(?:send|share|forward|tell|provide|give)\b.{0,50}\b(?:otp|one[- ]time (?:password|code)|verification code|\d{4,8}[- ]digit code|pin|password)\b|\b(?:otp|one[- ]time (?:password|code)|verification code|pin|password)\b.{0,50}\b(?:send|share|forward|tell|provide|give)\b", re.I), 44, "request to disclose authentication code or credential", "credential theft"),
    (re.compile(r"\b(?:bank|upi|transfer|payment)\b.{0,60}\b(?:send|pay|transfer|approve|accept)\b.{0,40}\b(?:now|immediately|urgent|today|money|request)\b", re.I), 22, "urgent financial action request", "payment diversion"),
    (re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.I), 4, "email address present", "contact artifact"),
    (re.compile(r"\b(?:guaranteed|risk[- ]free|double your money|\d+% daily returns?|100% profit)\b", re.I), 22, "unrealistic financial promise", "investment fraud"),
    (re.compile(r"\b(?:remote job|part[- ]time|salary|recruiter|shortlisted|position)\b.{0,120}\b(?:fee|deposit|registration|pay today)\b|\b(?:fee|deposit|registration)\b.{0,120}\b(?:job|recruit|position|shortlisted)\b", re.I), 42, "upfront employment fee request", "job fraud"),
    (re.compile(r"\b(?:customs|parcel|delivery|shipment)\b.{0,90}\b(?:fee|pay|blocked|failed|address|identity details)\b", re.I), 20, "delivery pressure or personal-data request", "delivery fraud"),
]

COMBINATION_RULES = [
    ((r"\b(?:bank|sbi|account|upi)\b", r"\b(?:blocked|restricted|suspended|incomplete kyc|kyc)\b", r"\b(?:call|provide|share|verify|restore|immediately|today)\b"), 42, "bank impersonation with account pressure", "bank impersonation"),
    ((r"\b(?:bank|account)\b", r"\b(?:verify|verification|secure)\b", r"https?://"), 36, "account verification routed through a message link", "credential phishing"),
    ((r"\b(?:upi|collect request|payment request)\b", r"\b(?:cashback|reward|prize|selected|refund)\b", r"\b(?:approve|accept|authorize|pay)\b"), 42, "reward used to induce payment approval", "UPI payment fraud"),
    ((r"\b(?:install|download)\b.{0,50}\b(?:remote|screen[- ]sharing|assistance|support)\b|\b(?:remote|screen[- ]sharing)\b.{0,50}\b(?:app|application|install|share your screen)\b", r"\b(?:support|executive|transaction|bank|upi|account)\b"), 42, "support pretext requests remote access", "remote access scam"),
    ((r"\b(?:invest|investment|members|profit)\b", r"\b(?:guaranteed|risk[- ]free|\d+% daily returns?|zero risk)\b", r"\b(?:send|transfer|pay|deposit|activate)\b"), 38, "investment solicitation with guaranteed returns", "investment fraud"),
    ((r"\b(?:cybercrime|police|investigation department|digital arrest|identity documents)\b", r"\b(?:transfer|security deposit|legal action|arrest|illegal transaction)\b", r"\b(?:urgent|immediately|today|must)\b"), 42, "authority threat combined with financial coercion", "authority impersonation"),
    ((r"\b(?:won|winner|lottery|prize|selected)\b", r"\b(?:processing|tax|claim)\b", r"\b(?:pay|fee|charges|expires today)\b"), 42, "prize claim requires advance payment", "advance-fee fraud"),
    ((r"\b(?:job|position|shortlisted|salary|recruitment|resume)\b", r"\b(?:registration|refundable)\b", r"\b(?:pay|fee|vacancies|today)\b"), 42, "job offer combines a fee request with urgency or scarcity", "job fraud"),
    ((r"\b(?:parcel|delivery|shipment)\b", r"\b(?:address|mobile number|identity details|id documents)\b", r"\b(?:reply|send|provide|immediately|avoid cancellation)\b"), 32, "delivery message requests personal information under pressure", "personal-data harvesting"),
    ((r"\b(?:verification code|six[- ]digit code|otp|one[- ]time code)\b", r"\b(?:forward|send|share|tell)\b", r"\b(?:recover my account|my account|secure your account|transaction)\b"), 38, "social pretext asks recipient to transfer an authentication code", "account takeover"),
]

TRUSTED_DOMAINS = {
    "amazon.com",
    "apple.com",
    "google.com",
    "microsoft.com",
    "paypal.com",
}

URL_PATTERN = re.compile(r"https?://[^\s<>()]+", re.I)


def analyze_content(content, include_url_findings=True):
    text = content.lower()
    score = 0
    phrases = []
    reasons = []
    categories = {}

    for phrase, (weight, category) in KEYWORD_RULES.items():
        if phrase in text:
            score += weight
            phrases.append(phrase)
            add_reason(reasons, categories, "keyword", phrase, weight, category)

    for pattern, weight, label, category in PATTERN_RULES:
        if not include_url_findings and category == "link obfuscation":
            continue
        if pattern.search(content):
            score += weight
            phrases.append(label)
            add_reason(reasons, categories, "pattern", label, weight, category)

    for required_patterns, weight, label, category in COMBINATION_RULES:
        if all(re.search(pattern, text, re.I) for pattern in required_patterns):
            score += weight
            phrases.append(label)
            add_reason(reasons, categories, "combination", label, weight, category)

    if include_url_findings:
        url_findings = analyze_urls(content)
        for finding in url_findings:
            score += finding["weight"]
            phrases.append(finding["label"])
            add_reason(reasons, categories, "url", finding["label"], finding["weight"], finding["category"])

    if len(content) < 40 and any(term in text for term in ("otp", "link", "urgent", "pay")) and re.search(r"\b(?:send|share|pay|click|call|act)\b", text):
        score += 8
        add_reason(reasons, categories, "heuristic", "short message combines pressure with an action request", 8, "pressure")

    if count_exclamation_pressure(content) >= 2:
        score += 6
        add_reason(reasons, categories, "heuristic", "repeated urgency punctuation", 6, "pressure")

    score = min(100, score)
    return {
        "risk_score": score,
        "risk_level": risk_level(score),
        "suspicious_phrases": sorted(set(phrases)),
        "detector_reasons": sorted(reasons, key=lambda item: item["weight"], reverse=True),
    }


def add_reason(reasons, categories, reason_type, label, weight, category):
    categories[category] = categories.get(category, 0) + weight
    reasons.append(
        {
            "type": reason_type,
            "label": label,
            "weight": weight,
            "category": category,
            "explanation": explain_reason(reason_type, label, category),
        }
    )


def analyze_urls(content):
    findings = []
    for raw_url in URL_PATTERN.findall(content):
        parsed = urlparse(raw_url)
        host = parsed.netloc.lower().split(":")[0]
        if not host:
            continue
        if host.count("-") >= 2 or any(char.isdigit() for char in host.split(".")[0]):
            findings.append({"label": "suspicious domain shape", "weight": 8, "category": "link obfuscation"})
        if not is_trusted_domain(host) and any(brand in host for brand in ("bank", "pay", "secure", "verify")):
            findings.append({"label": "brand-like untrusted domain", "weight": 16, "category": "impersonation"})
        if parsed.scheme != "https":
            findings.append({"label": "non-HTTPS link", "weight": 8, "category": "link safety"})
    return findings


def is_trusted_domain(host):
    return any(host == domain or host.endswith(f".{domain}") for domain in TRUSTED_DOMAINS)


def count_exclamation_pressure(content):
    return len(re.findall(r"!|now|immediately|urgent", content, re.I))


def explain_reason(reason_type, label, category):
    return f"{label} increased risk because it is commonly associated with {category}."


def risk_level(score):
    if score >= 70:
        return "high"
    if score >= 40:
        return "medium"
    return "low"


def calibrated_confidence(score, reason_count):
    signal = score / 100 + math.log1p(reason_count) / 5
    return round(min(0.98, max(0.35, signal)), 2)
