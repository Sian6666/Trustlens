from app.services.url_analyzer import analyze_urls


def test_shortener_is_flagged_without_fetching():
    findings = analyze_urls("Visit http://bit.ly/example")
    assert any(item["label"] == "Shortened link" for item in findings)
    assert any(item["label"] == "Link does not use HTTPS" for item in findings)


def test_ip_host_and_userinfo_are_flagged():
    findings = analyze_urls("https://user:pass@192.168.1.4/login")
    labels = {item["label"] for item in findings}
    assert "Login details embedded in link" in labels
    assert "Link uses an IP address" in labels


def test_plain_text_urlless_message_has_no_url_findings():
    assert analyze_urls("Hello, see you tomorrow") == []


def test_punycode_is_flagged():
    findings = analyze_urls("https://xn--pple-43d.com/login")
    assert any(item["label"] == "Internationalised domain encoding" for item in findings)


def test_bare_domain_is_detected():
    findings = analyze_urls("Check this address: secure-bank.example/login")
    assert any(item["label"] == "Link does not use HTTPS" for item in findings)
