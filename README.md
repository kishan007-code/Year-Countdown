
# Year Progress

A daily automated vertical video showing the progress of the current year.

Every video includes:
- Current year and date
- Animated year-progress percentage
- Elapsed day counter
- Glowing rectangular progress bar
- Days Lost label
- A randomly selected time-related quotation and its author
- Synchronized loading sound

## Video Format

- Resolution: 1080 × 1920
- Aspect ratio: 9:16
- Frame rate: 30 FPS
- Duration: Approximately 7 seconds

## Project Structure

```text
year-progress/
├── main.py
├── quotes.py
├── quote_history.json
├── README.md
├── .gitignore
└── media/
    └── audio/
        └── clip.m4a
```

## Requirements

- Python
- Manim Community
- FFmpeg
- LaTeX installation for Manim text rendering

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd year-progress
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Install Manim:

```bash
pip install manim
```

## Generate a Video

Run:

```bash
manim -p main.py YearProgress
```

The video will be generated inside Manim's media output directory.

## Quotations

All quotations are maintained in `quotes.py`.

Each quotation contains:
- Unique ID
- Quotation text
- Author

The quotation manager prevents recently used quotations from appearing again within ten days.

## Daily Automation

The planned automated publishing system uses:

- GitHub Actions for scheduling
- Manim for video generation
- Meta Graph API for Instagram and Facebook Reels publishing

Planned publishing time: 6:00 AM Nepal time (Asia/Kathmandu).

## Security

Never commit:
- API access tokens
- Passwords
- `.env` files
- Private credentials

Use GitHub Secrets for automation credentials.

## Project Status

Video generation: Working

Daily automation: In development

