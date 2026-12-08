# Used Textbook Exchange

A campus marketplace web application for Egyptian Chinese University (ECU) students to list, search, and reserve used textbooks.

- **Course:** SET 312 — Agile Software Engineering (Dr. Cherry Aly)
- **Tech Stack:** Python, Flask, SQLite, pytest, behave, flake8

## Setup & Installation

1. Clone the repository:
   ```bash
   git clone [https://github.com/El7gJoo/textbook-exchange.git](https://github.com/El7gJoo/textbook-exchange.git)
   cd textbook-exchange
   ```

2. Create and activate a virtual environment:
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Running the Application

```bash
python src/app.py
```

## Running Tests & Linter

```bash
flake8 src tests --max-line-length=100
pytest
behave
```
