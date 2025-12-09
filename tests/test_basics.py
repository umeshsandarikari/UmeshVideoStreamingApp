import io
import os
import pytest
from app import create_app
from config import Config

@pytest.fixture
def client(tmp_path, monkeypatch):
    # set test upload folder
    test_upload = tmp_path / "uploads"
    test_upload.mkdir()
    monkeypatch.setenv("UPLOAD_FOLDER", str(test_upload))
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as c:
        yield c

def test_index(client):
    res = client.get("/")
    assert res.status_code == 200

def test_upload_page(client):
    res = client.get("/upload")
    assert res.status_code == 200
