# AI-assisted notes (for inclusion in final submission zip)

I used an AI coding assistant to accelerate scaffolding and implementation. I reviewed the generated code and adjusted it to match the assessment requirements and rate limits.

## Prompts / guidance used

- "Scaffold a Python console application for the Warp Development Password API assessment"
- "Implement deterministic dictionary generation for password permutations"
- "Implement sequential brute force with a 10 req/s limiter and 429 backoff"
- "Add packaging logic to assemble the submission zip (<5MB) and Base64 encode it for JSON upload"
- "Add a safe dry-run mode for upload to validate the payload without hitting the rate-limited endpoint"

## What I reviewed/changed manually

- Verified the dictionary math (expected 1296 candidates) and added unit tests.
- Chose sequential brute force as the default because the endpoint is rate-limited; left design notes for a `ThreadPoolExecutor` alternative.
- Ensured the submission zip only includes the required files and excludes local artifacts like `.venv/` and caches.
- Added `--dry-run` to avoid triggering the upload cooldown while validating the zip and payload.
- Performed a wording sweep so CLI output and documentation read consistently in first-person.

