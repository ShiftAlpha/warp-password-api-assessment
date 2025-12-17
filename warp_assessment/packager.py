from __future__ import annotations

import base64
import io
import zipfile
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PackageResult:
    zip_path: Path
    zip_size_bytes: int


def build_submission_zip_bytes(
    *,
    cv_pdf: Path,
    dict_txt: Path,
    include_paths: list[Path],
) -> bytes:
    """Create the submission zip as bytes.

    The assessment requires:
    - the CV in PDF
    - the program source code
    - dict.txt

    This function intentionally only includes the required files (no .venv, caches, etc.).
    """

    if not cv_pdf.exists():
        raise FileNotFoundError(f"CV PDF not found: {cv_pdf}")
    if cv_pdf.suffix.lower() != ".pdf":
        raise ValueError("CV must be a PDF file")
    if not dict_txt.exists():
        raise FileNotFoundError(f"Dictionary not found: {dict_txt}")

    def _is_cache_path(p: Path) -> bool:
        return "__pycache__" in p.parts or p.name.endswith(".pyc")

    mem = io.BytesIO()
    with zipfile.ZipFile(mem, mode="w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(cv_pdf, arcname="CV.pdf")
        z.write(dict_txt, arcname="dict.txt")

        for p in include_paths:
            if not p.exists():
                raise FileNotFoundError(f"Include path not found: {p}")

            if p.is_dir():
                root_name = p.name
                for fp in p.rglob("*"):
                    if not fp.is_file() or _is_cache_path(fp):
                        continue
                    rel = fp.relative_to(p).as_posix()
                    z.write(fp, arcname=f"{root_name}/{rel}")
            elif p.is_file():
                z.write(p, arcname=p.name)

    return mem.getvalue()


def write_submission_zip(
    *,
    out_zip: Path,
    cv_pdf: Path,
    dict_txt: Path,
    include_paths: list[Path],
    max_size_bytes: int = 5 * 1024 * 1024,
) -> PackageResult:
    out_zip.parent.mkdir(parents=True, exist_ok=True)

    data = build_submission_zip_bytes(cv_pdf=cv_pdf, dict_txt=dict_txt, include_paths=include_paths)
    size = len(data)

    if size > max_size_bytes:
        raise ValueError(f"Zip is too large: {size} bytes (max {max_size_bytes} bytes)")

    out_zip.write_bytes(data)
    return PackageResult(zip_path=out_zip, zip_size_bytes=size)


def zip_bytes_to_base64(zip_bytes: bytes) -> str:
    """Base64-encode zip bytes into an ASCII string suitable for JSON."""
    return base64.b64encode(zip_bytes).decode("ascii")
