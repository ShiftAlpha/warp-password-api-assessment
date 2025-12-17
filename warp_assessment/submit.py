from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import requests

from .packager import zip_bytes_to_base64


@dataclass(frozen=True)
class SubmitResult:
    status_code: int
    response_text: str


def build_upload_payload_base64_json(*, zip_path: Path, name: str, surname: str, email: str) -> dict:
    """Build the JSON payload expected by the upload endpoint.

    This is useful for local validation and for --dry-run mode.
    """

    if not zip_path.exists():
        raise FileNotFoundError(f"Zip not found: {zip_path}")

    zip_b64 = zip_bytes_to_base64(zip_path.read_bytes())
    return {
        "data": zip_b64,
        "name": name,
        "surname": surname,
        "email": email,
    }


def submit_zip_base64_json(
    *,
    upload_url: str,
    zip_path: Path,
    name: str,
    surname: str,
    email: str,
    timeout_s: float = 30.0,
    dry_run: bool = False,
) -> SubmitResult:
    """Submit the base64-encoded zip as JSON to the upload URL."""

    payload = build_upload_payload_base64_json(zip_path=zip_path, name=name, surname=surname, email=email)

    if dry_run:
        # Don't hit the server. Return summary information only.
        data_len = len(payload.get("data", ""))
        return SubmitResult(
            status_code=0,
            response_text=json.dumps(
                {
                    "dry_run": True,
                    "upload_url": upload_url,
                    "zip_path": str(zip_path),
                    "base64_length": data_len,
                }
            ),
        )

    with requests.Session() as session:
        resp = session.post(upload_url, json=payload, timeout=timeout_s)

    # Return raw text; the server might return JSON or plain text.
    return SubmitResult(status_code=resp.status_code, response_text=resp.text)
