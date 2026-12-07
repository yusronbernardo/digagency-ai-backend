from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"


def test_analyze_text_demo_mode():
    res = client.post(
        "/api/v1/analyze/text",
        json={
            "title": "Q4 Sales Note",
            "content": "Total sales grew 25% in Q4 driven by repeat B2B orders.",
            "instruction": "Summarize key insight.",
            "provider": "demo",
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["job_type"] == "text"
    assert data["provider"] == "demo"
    assert data["source_name"] == "Q4 Sales Note"


def test_analyze_csv_demo_mode():
    csv_data = "product,qty,revenue\nWebsite,5,17500000\nAI CS,3,7500000\n"
    res = client.post(
        "/api/v1/analyze/csv",
        files={"file": ("sales.csv", csv_data.encode("utf-8"), "text/csv")},
        data={"instruction": "Find top product", "provider": "demo"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["job_type"] == "csv"
    assert "2 rows" in data["input_preview"]
