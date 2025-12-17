from pathlib import Path

import io
import zipfile

from warp_assessment.packager import build_submission_zip_bytes


def test_build_submission_zip_bytes(tmp_path: Path):
    cv = tmp_path / "CV.pdf"
    cv.write_bytes(b"%PDF-1.4\n%fake\n")

    dict_txt = tmp_path / "dict.txt"
    dict_txt.write_text("password\n", encoding="utf-8")

    # Create a tiny source tree to include
    src_dir = tmp_path / "warp_assessment"
    src_dir.mkdir()
    (src_dir / "__init__.py").write_text("__version__='0'\n", encoding="utf-8")

    data = build_submission_zip_bytes(cv_pdf=cv, dict_txt=dict_txt, include_paths=[src_dir])

    zf = zipfile.ZipFile(io.BytesIO(data))
    names = set(zf.namelist())
    assert "CV.pdf" in names
    assert "dict.txt" in names
    assert "warp_assessment/__init__.py" in names
