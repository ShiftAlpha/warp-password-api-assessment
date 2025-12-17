from __future__ import annotations

import argparse
import json
from pathlib import Path

from .dictgen import generate_dictionary_file
from .crack import crack_from_dict
from .packager import write_submission_zip
from .run_all import run_all
from .smoke import run_smoke, smoke_result_to_json
from .submit import submit_zip_base64_json


def _cmd_smoke(args: argparse.Namespace) -> int:
    run_res, smoke = run_smoke(
        cv=Path(args.cv),
        name=args.name,
        surname=args.surname,
        email=args.email,
        dict_path=Path(args.dict),
        out_zip=Path(args.out),
        username=args.username,
        rate_limit_per_sec=args.rate_limit,
    )

    print("I ran a smoke check.")
    print(f"Password: {run_res.password}")
    print(f"Temporary upload URL: {run_res.upload_url}")
    print(smoke_result_to_json(smoke))
    return 0 if smoke.ok else 1


def _cmd_generate_dict(args: argparse.Namespace) -> int:
    out_path = Path(args.out)
    count = generate_dictionary_file(out_path)
    print(f"I generated {count} candidates in {out_path}")
    return 0


def _cmd_crack(args: argparse.Namespace) -> int:
    dict_path = Path(args.dict)
    result = crack_from_dict(
        dict_path=dict_path,
        username=args.username,
        rate_limit_per_sec=args.rate_limit,
    )

    print("I found the password.")
    print(f"Password: {result.password}")
    print(f"Temporary upload URL: {result.upload_url}")
    return 0


def _cmd_package(args: argparse.Namespace) -> int:
    out_zip = Path(args.out)
    cv = Path(args.cv)
    dict_path = Path(args.dict)

    res = write_submission_zip(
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

    print(f"I created {res.zip_path} ({res.zip_size_bytes} bytes)")
    return 0


def _cmd_submit(args: argparse.Namespace) -> int:
    # If I'm not doing a dry-run, require an explicit confirmation because the endpoint is heavily rate limited.
    if not args.dry_run and not args.yes:
        print("NOTE: The upload endpoint is strongly rate limited (1 submission per 5 minutes after success).")
        print("I can submit now by re-running with --yes (or validate locally with --dry-run).")
        return 2

    res = submit_zip_base64_json(
        upload_url=args.url,
        zip_path=Path(args.zip),
        name=args.name,
        surname=args.surname,
        email=args.email,
        dry_run=args.dry_run,
    )

    if args.dry_run:
        print("Dry run complete. I did not send any request.")
        print(res.response_text)
        return 0

    print(f"Upload response status: {res.status_code}")
    print(res.response_text)
    return 0 if 200 <= res.status_code < 300 else 1


def _cmd_run_all(args: argparse.Namespace) -> int:
    if not args.dry_run and not args.yes:
        print("NOTE: This command submits to the upload endpoint (which is strongly rate limited).")
        print("I can submit now by re-running with --yes (or validate locally with --dry-run).")
        return 2

    result = run_all(
        cv=Path(args.cv),
        name=args.name,
        surname=args.surname,
        email=args.email,
        dict_path=Path(args.dict),
        out_zip=Path(args.out),
        username=args.username,
        rate_limit_per_sec=args.rate_limit,
        dry_run=args.dry_run,
    )

    print("Done.")
    print(f"Password: {result.password}")
    print(f"Temporary upload URL: {result.upload_url}")
    print(f"Zip: {result.zip_path}")
    if args.dry_run:
        print("Dry run complete. I did not send any request.")
        print(result.submit_response)
        return 0

    print(f"Upload response status: {result.submit_status}")
    print(result.submit_response)
    return 0 if 200 <= result.submit_status < 300 else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="warp_assessment", description="Warp Development assessment tool")
    sub = p.add_subparsers(dest="cmd", required=True)

    g = sub.add_parser("generate-dict", help="Generate dict.txt")
    g.add_argument("--out", default="dict.txt", help="Output dictionary path")
    g.set_defaults(func=_cmd_generate_dict)

    # Placeholders; implemented next
    c = sub.add_parser("crack", help="Brute force the password via /authenticate")
    c.add_argument("--dict", default="dict.txt", help="Path to dict.txt")
    c.add_argument("--username", default="John", help="Username for Basic Auth (default: John)")
    c.add_argument(
        "--rate-limit",
        type=float,
        default=10.0,
        help="Max requests per second (default: 10.0)",
    )
    c.set_defaults(func=_cmd_crack)
    pk = sub.add_parser("package", help="Create submission zip")
    pk.add_argument("--dict", default="dict.txt", help="Path to dict.txt")
    pk.add_argument("--cv", default="assets/CV.pdf", help="Path to the CV PDF")
    pk.add_argument("--out", default="submission.zip", help="Output zip path")
    pk.set_defaults(func=_cmd_package)

    s = sub.add_parser("submit", help="Submit zip to the temporary upload URL")
    s.add_argument("--url", required=True, help="Temporary upload URL returned by crack")
    s.add_argument("--zip", default="submission.zip", help="Path to submission.zip")
    s.add_argument("--name", required=True, help="Name")
    s.add_argument("--surname", required=True, help="Surname")
    s.add_argument("--email", required=True, help="Email")
    s.add_argument(
        "--yes",
        action="store_true",
        help="Confirm submission (upload endpoint is rate limited)",
    )
    s.add_argument(
        "--dry-run",
        action="store_true",
        help="Build the payload and print a summary without sending a request",
    )
    s.set_defaults(func=_cmd_submit)

    ra = sub.add_parser("run-all", help="Generate -> crack -> package -> submit")
    ra.add_argument("--dict", default="dict.txt", help="Path to dict.txt")
    ra.add_argument("--cv", default="assets/CV.pdf", help="Path to the CV PDF")
    ra.add_argument("--out", default="submission.zip", help="Output zip path")
    ra.add_argument("--username", default="John", help="Username for Basic Auth (default: John)")
    ra.add_argument(
        "--rate-limit",
        type=float,
        default=10.0,
        help="Max requests per second (default: 10.0)",
    )
    ra.add_argument("--name", required=True, help="Name")
    ra.add_argument("--surname", required=True, help="Surname")
    ra.add_argument("--email", required=True, help="Email")
    ra.add_argument(
        "--yes",
        action="store_true",
        help="Confirm submission (upload endpoint is rate limited)",
    )
    ra.add_argument(
        "--dry-run",
        action="store_true",
        help="Run everything but do not submit; prints a payload summary instead",
    )
    ra.set_defaults(func=_cmd_run_all)

    sm = sub.add_parser(
        "smoke",
        help="Run an end-to-end dry-run and validate the produced zip contains required files",
    )
    sm.add_argument("--dict", default="dict.txt", help="Path to dict.txt")
    sm.add_argument("--cv", default="assets/CV.pdf", help="Path to the CV PDF")
    sm.add_argument("--out", default="submission.zip", help="Output zip path")
    sm.add_argument("--username", default="John", help="Username for Basic Auth (default: John)")
    sm.add_argument(
        "--rate-limit",
        type=float,
        default=10.0,
        help="Max requests per second (default: 10.0)",
    )
    sm.add_argument("--name", required=True, help="Name")
    sm.add_argument("--surname", required=True, help="Surname")
    sm.add_argument("--email", required=True, help="Email")
    sm.set_defaults(func=_cmd_smoke)

    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not hasattr(args, "func"):
        # Keep output machine-readable for now
        print(json.dumps({"error": "command not implemented yet", "cmd": args.cmd}))
        return 2

    return int(args.func(args))
