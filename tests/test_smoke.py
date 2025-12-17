from __future__ import annotations

from pathlib import Path

import zipfile

import warp_assessment.smoke as smoke


def test_inspect_submission_zip(tmp_path: Path):
    # Build a minimal zip that matches the required structure.
    zip_path = tmp_path / "submission.zip"
    with zipfile.ZipFile(zip_path, mode="w") as zf:
        zf.writestr("CV.pdf", b"%PDF-1.4\n%fake\n")
        zf.writestr("dict.txt", "password\n")
        zf.writestr("warp_assessment/__init__.py", "__version__='0'\n")
        zf.writestr("tests/test_dummy.py", "assert True\n")
        zf.writestr("README.md", "readme\n")
        zf.writestr("ai-notes.md", "notes\n")

    res = smoke.inspect_submission_zip(zip_path)
    assert res.ok


def test_run_smoke_patches_network(tmp_path: Path, monkeypatch):
    # Create a fake CV (required by packager).
    cv = tmp_path / "CV.pdf"
    cv.write_bytes(b"%PDF-1.4\n%fake\n")

    # Patch `crack_from_dict` and `submit_zip_base64_json` so no network calls happen.
    class FakeAuth:
        password = "password"
        upload_url = "https://example.invalid/upload/"

    def fake_crack_from_dict(*, dict_path: Path, username: str, rate_limit_per_sec: float, progress_every: int = 50, progress=None):
        return FakeAuth()

    def fake_submit(*, upload_url: str, zip_path: Path, name: str, surname: str, email: str, timeout_s: float = 30.0, dry_run: bool = False):
        class R:
            status_code = 0
            response_text = "{\"dry_run\": true}"

        return R()

    # Patch where smoke.py imports them from at runtime.
    import warp_assessment.crack as crack_mod
    import warp_assessment.submit as submit_mod

    monkeypatch.setattr(crack_mod, "crack_from_dict", fake_crack_from_dict)
    monkeypatch.setattr(submit_mod, "submit_zip_base64_json", fake_submit)

    out_zip = tmp_path / "submission.zip"
    run_res, res = smoke.run_smoke(
        cv=cv,
        name="Name",
        surname="Surname",
        email="email@domain.com",
        dict_path=tmp_path / "dict.txt",
        out_zip=out_zip,
    )

    assert run_res.password == "password"
    assert res.ok
