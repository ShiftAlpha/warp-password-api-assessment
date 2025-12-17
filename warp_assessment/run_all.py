from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from .crack import crack_from_dict
from .dictgen import generate_dictionary_file
from .packager import write_submission_zip
from .submit import submit_zip_base64_json


@dataclass(frozen=True)
class RunAllResult:
    password: str
    upload_url: str
    zip_path: Path
    submit_status: int
    submit_response: str
    dry_run: bool


def run_all(
    *,
    cv: Path,
    name: str,
    surname: str,
    email: str,
    dict_path: Path = Path("dict.txt"),
    out_zip: Path = Path("submission.zip"),
    username: str = "John",
    rate_limit_per_sec: float = 10.0,
    dry_run: bool = False,
) -> RunAllResult:
    generate_dictionary_file(dict_path)

    auth = crack_from_dict(dict_path=dict_path, username=username, rate_limit_per_sec=rate_limit_per_sec)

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

    submit_res = submit_zip_base64_json(
        upload_url=auth.upload_url,
        zip_path=pkg.zip_path,
        name=name,
        surname=surname,
        email=email,
        dry_run=dry_run,
    )

    return RunAllResult(
        password=auth.password,
        upload_url=auth.upload_url,
        zip_path=pkg.zip_path,
        submit_status=submit_res.status_code,
        submit_response=submit_res.response_text,
        dry_run=dry_run,
    )
