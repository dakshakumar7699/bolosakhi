"""API tests — run with:  cd backend && pytest -q"""
import os
import tempfile

os.environ["DATABASE_PATH"] = os.path.join(tempfile.mkdtemp(), "test.db")
os.environ["AI_PROVIDER"] = "demo"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.ai import safety  # noqa: E402
from app.services.report_parser import parse_line  # noqa: E402

SID = "test-session-123"


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_health_reports_demo_mode(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["ai"]["active"] == "demo"


def test_languages(client):
    codes = [l["code"] for l in client.get("/api/languages").json()]
    assert codes == ["kn", "en", "hi"]


@pytest.mark.parametrize("lang,msg,expect", [
    ("en", "Tell me about dengue", "Dengue"),
    ("kn", "ಜ್ವರ ಬಗ್ಗೆ ಹೇಳಿ", "ಜ್ವರ"),
    ("hi", "शुगर के बारे में बताइए", "डायबिटीज़"),
])
def test_chat_topics_are_language_aware(client, lang, msg, expect):
    r = client.post("/api/chat", json={"session_id": SID, "message": msg, "language": lang})
    assert r.status_code == 200, r.text
    assert expect in r.json()["reply"]["content"]


def test_emergency_detection(client):
    r = client.post("/api/chat", json={"session_id": SID, "message": "My father has chest pain", "language": "en"})
    body = r.json()
    assert body["is_emergency"] is True
    assert "112" in body["reply"]["content"]


def test_never_advises_stopping_medicine(client):
    r = client.post("/api/chat", json={"session_id": SID, "message": "Can I stop my BP tablet?", "language": "en"})
    assert "do not stop" in r.json()["reply"]["content"].lower()


def test_no_false_emergency_on_common_words():
    assert not safety.is_emergency("ಈ ವಿಷಯದ ಬಗ್ಗೆ ಹೇಳಿ")  # "about this topic"
    assert not safety.is_emergency("I want to stay fit")


def test_history_and_clear(client):
    hist = client.get("/api/chat/history", params={"session_id": SID}).json()
    assert len(hist) >= 2 and hist[0]["role"] == "user"
    assert client.delete("/api/chat/history", params={"session_id": SID}).status_code == 200
    assert client.get("/api/chat/history", params={"session_id": SID}).json() == []


def test_chat_validation(client):
    r = client.post("/api/chat", json={"session_id": "bad", "message": "", "language": "en"})
    assert r.status_code == 422


def test_report_parsing_and_flags(client):
    text = "Hemoglobin 10.2 g/dL 12.0 - 15.5\nPlatelet Count 1,20,000 /cumm 1,50,000-4,50,000\nHbA1c 5.2 % <5.7\nTSH 2.1 mIU/L"
    r = client.post("/api/report/explain", json={"language": "en", "text": text})
    assert r.status_code == 200, r.text
    status = {p["name"]: p["status"] for p in r.json()["parameters"]}
    assert status == {"Hemoglobin": "low", "Platelet Count": "low", "HbA1c": "normal", "TSH": "no_range"}


def test_report_manual_parameters(client):
    r = client.post("/api/report/explain", json={
        "language": "kn",
        "parameters": [{"name": "Creatinine", "value": 2.0, "unit": "mg/dL", "ref_low": 0.6, "ref_high": 1.2}],
    })
    assert r.json()["parameters"][0]["status"] == "high"


def test_parse_line_skips_headers():
    assert parse_line("Date: 12/03/2025") is None
    assert parse_line("Vitamin B12 150 pg/mL 200-900")["value"] == 150


def test_prescription_text(client):
    rx = "Tab Paracetamol 650mg 1-0-1 PC x 5 days\nTab Metformin 500\nTab Xyzabc 10mg OD\n@@#~~^^&&"
    r = client.post("/api/prescription/explain", data={"language": "en", "text": rx})
    assert r.status_code == 200, r.text
    body = r.json()
    terms = {f["term"] for f in body["findings"]}
    assert {"Paracetamol", "Metformin", "PC", "OD", "1-0-1"} <= terms
    assert any("Metformin" in w and "will not guess" in w for w in body["warnings"])  # no timing written
    assert any("Xyzabc" in w for w in body["warnings"])  # unknown medicine flagged
    assert body["unclear_lines"] == ["@@#~~^^&&"]


def test_prescription_rejects_bad_type(client):
    r = client.post("/api/prescription/explain", data={"language": "en"},
                    files={"file": ("x.exe", b"MZ", "application/octet-stream")})
    assert r.status_code == 415


def test_reminders_crud(client):
    r = client.post("/api/reminders", json={"session_id": SID, "kind": "medication", "title": "Metformin", "time_of_day": "08:00"})
    assert r.status_code == 201
    rid = r.json()["id"]
    assert client.post("/api/reminders", json={"session_id": SID, "kind": "followup", "title": "Doctor"}).status_code == 422
    assert client.patch(f"/api/reminders/{rid}", params={"session_id": SID}, json={"done": True}).json()["done"] is True
    assert client.delete(f"/api/reminders/{rid}", params={"session_id": SID}).status_code == 204


def test_rate_limit_returns_429(client, monkeypatch):
    from app.services import rate_limit

    monkeypatch.setattr(rate_limit, "limiter", rate_limit.RateLimiter(2, 60))
    body = {"session_id": "rate-limit-test-1", "message": "hello", "language": "en"}
    assert client.post("/api/chat", json=body).status_code == 200
    assert client.post("/api/chat", json=body).status_code == 200
    r = client.post("/api/chat", json=body)
    assert r.status_code == 429 and "Retry-After" in r.headers


def test_oversized_upload_rejected_early(client):
    big = b"%PDF-" + b"0" * (11 * 1024 * 1024)
    r = client.post("/api/report/upload", data={"language": "en"},
                    files={"file": ("big.pdf", big, "application/pdf")})
    assert r.status_code == 413


def test_spoofed_content_type_rejected(client):
    r = client.post("/api/prescription/explain", data={"language": "en"},
                    files={"file": ("rx.png", b"not really a png", "image/png")})
    assert r.status_code == 415


def test_cors_preflight_default_allows_any_origin(client):
    # Default CORS_ORIGINS="*" for local use; production narrows it via env (checked separately).
    r = client.options("/api/chat", headers={"Origin": "https://example.org", "Access-Control-Request-Method": "POST"})
    assert r.status_code == 200 and r.headers["access-control-allow-origin"] == "*"


def test_live_image_is_downscaled_under_api_limit():
    import base64
    import io

    from PIL import Image

    from app.services.ai.anthropic_provider import _MAX_IMAGE_B64, _fit_image

    noisy = Image.frombytes("RGB", (4000, 3000), os.urandom(4000 * 3000 * 3))
    buf = io.BytesIO()
    noisy.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode()
    assert len(b64) > _MAX_IMAGE_B64
    media, out = _fit_image("image/png", b64)
    assert media == "image/jpeg" and len(out) <= _MAX_IMAGE_B64


def test_education_and_navigation(client):
    topics = client.get("/api/education", params={"language": "hi"}).json()
    assert len(topics) >= 5 and topics[0]["title"] == "बुखार"
    nav = client.get("/api/navigation", params={"language": "kn"}).json()
    assert len(nav["doctor_questions"]) >= 5
