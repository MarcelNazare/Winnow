from pathlib import Path

from fastapi.testclient import TestClient

from winnow_engine.app import create_app
from winnow_engine.config import settings


def test_health_and_settings_endpoints(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", tmp_path)
    monkeypatch.setattr(settings, "models_dir", tmp_path / "models")

    app = create_app()
    client = TestClient(app)

    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    s = client.get("/api/settings")
    assert s.status_code == 200
    body = s.json()
    assert "settings" in body
    assert body["settings"]["whisper_model"]

    upd = client.put("/api/settings", json={"target_clip_count": 8})
    assert upd.status_code == 200
    assert upd.json()["settings"]["target_clip_count"] == 8
