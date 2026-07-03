SAMPLES = __file__.rsplit("/", 1)[0] + "/samples"


def read_sample(name):
    with open(f"{SAMPLES}/{name}") as f:
        return f.read()


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_upload_python(client):
    with open(f"{SAMPLES}/original.py", "rb") as f:
        resp = client.post("/upload", files={"file": ("original.py", f, "text/plain")})
    assert resp.status_code == 200
    body = resp.json()
    assert body["language"] == "python"
    assert body["submission_id"]


def test_upload_rejects_unknown_language(client):
    resp = client.post("/upload", files={"file": ("weird.txt", b"???", "text/plain")})
    assert resp.status_code == 400


def test_detect_renamed_copy(client):
    # use_jplag/use_embedding disabled: this test is about the always-on
    # token+ast path, not Phase-2 infra. The /detect default (True) and the
    # JPlag/embedding integrations themselves are covered in
    # test_phase2_detectors.py.
    resp = client.post(
        "/detect",
        json={
            "a": {"code": read_sample("original.py"), "language": "python"},
            "b": {"code": read_sample("renamed_copy.py"), "language": "python"},
            "use_jplag": False,
            "use_embedding": False,
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["fusion"]["risk"] == "high plagiarism"
    assert body["comparison_id"]


def test_detect_missing_submission_returns_404(client):
    resp = client.post(
        "/detect",
        json={"a": {"submission_id": "does-not-exist"}, "b": {"code": "print(1)", "language": "python"}},
    )
    assert resp.status_code == 404


def test_detect_invalid_syntax_returns_400(client):
    resp = client.post(
        "/detect",
        json={
            "a": {"code": "def f(:\n  pass", "language": "python"},
            "b": {"code": "print(1)", "language": "python"},
        },
    )
    assert resp.status_code == 400


def test_validate_via_upload(client):
    with open(f"{SAMPLES}/original.py", "rb") as f:
        upload_resp = client.post("/upload", files={"file": ("original.py", f, "text/plain")})
    submission_id = upload_resp.json()["submission_id"]

    resp = client.post("/validate", json={"source": {"submission_id": submission_id}})
    assert resp.status_code == 200
    body = resp.json()
    assert body["all_passed"] is True
    assert body["runs"][0]["stdout"].strip() == "409114"


def test_rewrite_preserves_behavior(client):
    resp = client.post(
        "/rewrite",
        json={"source": {"code": read_sample("original.py"), "language": "python"}, "use_llm": False},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["rewrite_id"]
    assert "variable_rename" in body["attempts"][0]["rule_transforms_applied"]
    assert body["attempts"][0]["outputs_match"] is True
