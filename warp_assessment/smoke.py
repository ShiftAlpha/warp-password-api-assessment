from __future__ import annotations

import json
import zipfile
from dataclasses import dataclass
from pathlib import Path

from .run_all import RunAllResult


@dataclass(frozen=True)
class SmokeResult:
    zip_path: Path
    zip_size_bytes: int
    has_cv: bool
    has_dict: bool
    has_package: bool
    has_tests: bool
    has_readme: bool
    has_ai_notes: bool

    @property
    def ok(self) -> bool:
        return all(
            [
                self.has_cv,
                self.has_dict,
                self.has_package,
                self.has_tests,
                self.has_readme,
                self.has_ai_notes,
            ]
        )


def inspect_submission_zip(zip_path: Path) -> SmokeResult:
    if not zip_path.exists():
        raise FileNotFoundError(f"Zip not found: {zip_path}")

    size = zip_path.stat().st_size

    with zipfile.ZipFile(zip_path) as zf:
        names = set(zf.namelist())

    return SmokeResult(
        zip_path=zip_path,
        zip_size_bytes=size,
        has_cv="CV.pdf" in names,
        has_dict="dict.txt" in names,
        has_package=any(n.startswith("warp_assessment/") for n in names),
        has_tests=any(n.startswith("tests/") for n in names),
        has_readme="README.md" in names,
        has_ai_notes="ai-notes.md" in names,
    )


def run_smoke(
    *,
    cv: Path,
    name: str,
    surname: str,
    email: str,
    username: str = "John",
    rate_limit_per_sec: float = 10.0,
    dict_path: Path = Path("dict.txt"),
    out_zip: Path = Path("submission.zip"),
) -> tuple[RunAllResult, SmokeResult]:
    """Run a local end-to-end check without hitting the upload endpoint.

    This uses `run_all(..., dry_run=True)` which still performs the auth brute force.
    It then validates that the produced zip contains the required submission files.
    """

    def _progress(msg: str) -> None:
        print(msg, flush=True)

    print("Starting smoke check (auth brute force + package + zip validation)...", flush=True)
    print(f"Using CV: {cv}", flush=True)

    from .crack import crack_from_dict
    from .dictgen import generate_dictionary_file
    from .packager import write_submission_zip
    from .submit import submit_zip_base64_json

    print("Generating dictionary...", flush=True)
    generate_dictionary_file(dict_path)

    print("Cracking password (this may take a bit depending on network)...", flush=True)
    auth = crack_from_dict(
        dict_path=dict_path,
        username=username,
        rate_limit_per_sec=rate_limit_per_sec,
        progress_every=50,
        progress=_progress,
    )

    print("Packaging submission zip...", flush=True)
    pkg = write_submission_zip(
        out_zip=out_zip,
        cv_pdf=cv,
        dict_txt=dict_path,
        include_paths=[
            Path("warp_assessment"),
            Path("tests"),
            Path("pyproject.toml"),
            Path("requirements.txt"),
            Path("README.md"),
            Path("ai-notes.md"),
        ],
    )

    print("Building upload payload (dry-run; no request sent)...", flush=True)
    submit_res = submit_zip_base64_json(
        upload_url=auth.upload_url,
        zip_path=pkg.zip_path,
        name=name,
        surname=surname,
        email=email,
        dry_run=True,
    )

    run_res = RunAllResult(
        password=auth.password,
        upload_url=auth.upload_url,
        zip_path=pkg.zip_path,
        submit_status=submit_res.status_code,
        submit_response=submit_res.response_text,
        dry_run=True,
    )

    print("Inspecting zip contents...", flush=True)
    smoke = inspect_submission_zip(run_res.zip_path)
    return run_res, smoke


def smoke_result_to_json(smoke: SmokeResult) -> str:
    return json.dumps(
        {
            "ok": smoke.ok,
            "zip_path": str(smoke.zip_path),
            "zip_size_bytes": smoke.zip_size_bytes,
            "has_cv": smoke.has_cv,
            "has_dict": smoke.has_dict,
            "has_package": smoke.has_package,
            "has_tests": smoke.has_tests,
            "has_readme": smoke.has_readme,
            "has_ai_notes": smoke.has_ai_notes,
        },
        indent=2,
    )
