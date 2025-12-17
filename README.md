# Warp Development – Password API Assessment (Console App)

I wrote this Python console application to complete the Warp Development Password API assessment:

1. I generate a dictionary file `dict.txt` containing all permutations of the word **password** where each character may be:
   - lowercase
   - uppercase
   - and for `a`, `s`, `o` additionally: `@`, `5`, `0`
2. I use the dictionary to brute force the password for the Basic Auth endpoint:
   - `https://recruitment.warpdevelopment.co.za/v2/api/authenticate`
   - username is `John`
   - rate limit: 10 requests / second (handles 429 backoff)
3. I create a submission zip that includes:
   - the CV PDF (`./assets/CV.pdf`)
   - the program source code
   - `dict.txt`
4. I Base64-encode the zip bytes and submit them as JSON to the temporary upload URL returned by the authenticate endpoint.

## Prerequisites

- Python 3.10+ recommended

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Put CV in place

Place the CV PDF at:

- `assets/CV.pdf`

## Usage

### 1) Generate dictionary

```powershell
python -m warp_assessment generate-dict --out dict.txt
```

### 2) Crack password + get temporary upload URL

```powershell
python -m warp_assessment crack --dict dict.txt --username John
```

This uses a **sequential** attack by default. That’s the most reliable approach here because the endpoint is rate-limited to **10 requests/second**.

A lightly concurrent alternative can be added later using a `ThreadPoolExecutor` (see the design notes in `warp_assessment/http_client.py`). The sequential approach is intentionally the default.

### 3) Create submission zip

```powershell
python -m warp_assessment package --dict dict.txt --cv assets/CV.pdf --out submission.zip
```

This zip intentionally includes only what the assessment asks for:

- the CV PDF (`CV.pdf` inside the zip)
- `dict.txt`
- source code (`warp_assessment/` and `tests/`)
- supporting project files (`pyproject.toml`, `requirements.txt`, `README.md`, `ai-notes.md`)

It does **not** include `.venv/`, caches, or other local-only files.

### 4) Submit

Provide personal details and the temporary upload URL printed by `crack`.

The upload endpoint enforces a cooldown: after a successful submission, it allows **1 request per 5 minutes**. If I submit again too soon, the server returns **429** with a wait duration, and each extra attempt adds an additional **15 minute penalty**.

```powershell
python -m warp_assessment submit --url "https://recruitment.warpdevelopment.co.za/v2/api/upload/.../" --zip submission.zip --name "Name" --surname "Surname" --email "email@domain.com" --yes
```

To validate locally without sending anything to the server, run:

```powershell
python -m warp_assessment submit --url "https://recruitment.warpdevelopment.co.za/v2/api/upload/.../" --zip submission.zip --name "Name" --surname "Surname" --email "email@domain.com" --dry-run
```

### All-in-one (generate → crack → package → submit)

```powershell
python -m warp_assessment run-all --cv assets/CV.pdf --name "Name" --surname "Surname" --email "email@domain.com" --yes
```

To do everything except the final upload, run:

```powershell
python -m warp_assessment run-all --cv assets/CV.pdf --name "Name" --surname "Surname" --email "email@domain.com" --dry-run
```

## Notes

- The upload endpoint is rate-limited heavily (1 request per 5 minutes after successful submission). This tool warns before submitting unless `--yes` is passed.
- The dictionary is generated deterministically.

## Project layout

- `warp_assessment/` – Python package
- `assets/` – contains `CV.pdf`
- `dict.txt` – generated dictionary (in working dir unless specified)
- `submission.zip` – generated zip
- `tests/` – unit tests
