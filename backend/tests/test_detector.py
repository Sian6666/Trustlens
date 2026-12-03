from app.services.detector import analyze_content, calibrated_confidence


import pytest

SCAM_MESSAGES = [
    "Dear Customer, your SBI account has been temporarily restricted due to incomplete KYC. Call our verification officer immediately and provide your account details to restore access. Failure to respond today may result in permanent suspension.",
    "Congratulations! You have been selected for a cashback reward of Rs. 5,000. To receive your reward, approve the pending UPI payment request sent to your phone. Your cashback will be credited immediately after approval.",
    "Congratulations! Your resume has been shortlisted for an international work-from-home position with a monthly salary of Rs. 85,000. Pay a refundable registration fee of Rs. 1,499 today to confirm your position. Limited vacancies available.",
    "Your bank transaction has been placed on hold. Our verification department will contact you shortly. Please share the OTP received on your registered mobile number to cancel the transaction and secure your account.",
    "Hello, this is the customer support department. We noticed an issue with your recent UPI transaction. Install our remote assistance application and share your screen so our executive can resolve the issue.",
    "Our premium investment group guarantees 5% daily returns with zero risk. Invest Rs. 10,000 today and receive Rs. 500 profit every day. Our members are already earning thousands. Send your investment amount to our representative to activate your account.",
    "Your parcel delivery has been suspended because the delivery address could not be verified. Reply with your full address, mobile number and identity details immediately to avoid cancellation of your shipment.",
    "This is an urgent notice from the cybercrime investigation department. Your identity documents have been linked to an illegal financial transaction. You must remain available for digital verification and transfer the required security deposit to avoid immediate legal action.",
    "Congratulations! Your mobile number has won a prize of Rs. 25,00,000 in our annual lucky draw. To claim your prize, first pay Rs. 3,000 as processing and tax charges. The offer expires today.",
    "Hi, I accidentally sent a verification code to your number. Please forward that six-digit code to me. I need it to recover my account. I would really appreciate your help.",
    "Your account will be suspended unless you verify your identity today. Call our bank officer now and provide your details."
]

LEGITIMATE_MESSAGES = [
    "Your college examination timetable has been published.",
    "Your electricity bill is due on 15 December. Please check your official provider account.",
    "Your interview is scheduled for Monday at 10 AM.",
    "Your parcel has been shipped. Track it using the official delivery application.",
    "Please transfer your share of yesterday's dinner bill to me.",
    "Your bank transfer is complete. The receipt is available in the banking app.",
    "The bank's annual report explains its KYC process and account verification requirements.",
    "Use the OTP in your bank app to finish the login you started. Never share it with another person.",
    "Our recruitment team will discuss the salary and job details during your interview. No payment is required.",
    "The investment club meets next Thursday to discuss risk and portfolio diversification."
]


@pytest.mark.parametrize("message", SCAM_MESSAGES)
def test_fictional_scam_scenarios_have_actionable_findings(message):
    result = analyze_content(message)
    assert result["risk_score"] >= 40, (message, result)
    assert result["detector_reasons"], (message, result)


@pytest.mark.parametrize("message", [
    "Share your OTP now to unblock your bank account.",
    "UPI cashback selected you; approve the collect request to receive the reward.",
    "Shortlisted for a job. Pay the refundable registration fee today.",
    "Police cybercrime notice: transfer a security deposit today or face legal action.",
])
def test_alternate_scam_wording_without_urls_is_flagged(message):
    result = analyze_content(message, include_url_findings=False)
    assert result["risk_score"] >= 40, (message, result)
    assert all(reason["type"] != "url" for reason in result["detector_reasons"])


@pytest.mark.parametrize("message", LEGITIMATE_MESSAGES)
def test_everyday_legitimate_messages_are_not_flagged(message):
    result = analyze_content(message)
    assert result["risk_score"] < 40, (message, result)


def test_message_score_can_exclude_url_evidence_explicitly():
    result = analyze_content("Suspicious bank message at http://bit.ly/login", include_url_findings=False)
    assert all(reason["type"] != "url" for reason in result["detector_reasons"])
    assert all(reason["category"] != "link obfuscation" for reason in result["detector_reasons"])


def test_high_risk_otp_link_message():
    result = analyze_content("Urgent: your bank account is blocked. Share OTP 123456 at http://bit.ly/x to restore access.")

    assert result["risk_score"] >= 70
    assert result["risk_level"] == "high"
    assert "request to disclose authentication code or credential" in result["suspicious_phrases"]
    assert result["detector_reasons"][0]["weight"] >= 20


def test_low_risk_plain_message():
    result = analyze_content("Hi, the team meeting is at 4 PM today.")

    assert result["risk_score"] < 40
    assert result["risk_level"] == "low"


def test_untrusted_brand_like_url_increases_risk():
    result = analyze_content("Please update your account at http://secure-bank-verify-92.example/pay now")

    labels = {reason["label"] for reason in result["detector_reasons"]}
    assert "brand-like untrusted domain" in labels
    assert "non-HTTPS link" in labels
    assert result["risk_score"] >= 40


def test_confidence_is_bounded():
    assert 0.35 <= calibrated_confidence(0, 0) <= 0.98
    assert 0.35 <= calibrated_confidence(100, 10) <= 0.98
