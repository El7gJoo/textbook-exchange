# Used Textbook Exchange

A campus marketplace web application for Egyptian Chinese University (ECU) students to list, search, filter, reserve, and rate used textbooks.

- **Course:** SET 312 — Agile Software Engineering (Dr. Cherry Aly)
- **Live Deployment:** https://yourbook.pythonanywhere.com
- **Repository:** https://github.com/El7gJoo/textbook-exchange
- **Tech Stack:** Python, Flask, SQLite, HTML/CSS, pytest, behave, flake8, GitHub Actions

## Key Features (Sprints 1–4)

- **Student Authentication & Roles:** Registration, login, logout, and role-based moderation (student / moderator).
- **Textbook Listings Management:** Create, edit, and delete listings with course code, condition, price, cover photo, and campus meeting points.
- **Search & Filtering:** Search by course code or partial title, and filter available books by condition or price range.
- **Reservation Workflow:** Reserve available books, view active reservations, cancel reservations (TEAM-16), auto-expire unconfirmed holds after 48 hours, and mark books as sold.
- **Course Wish List (TEAM-20):** Save upcoming course codes and preferred book titles, view matching available listings, and remove fulfilled items.
- **Post-Handover Seller Ratings (TEAM-21):** Rate sellers (1–5 stars + optional review) on sold books with live average ratings and duplicate/self-rating protection.
- **UI Polish & Status Badges (TEAM-19):** High-contrast cover status badges (Available, Reserved, Sold) and responsive feedback alerts.
## Agile & Project Documentation

All Sprint ceremonies and retrospectives are documented under [docs/project/](docs/project/):
- Sprint Reviews: sprint-1-review.md to sprint-4-review.md
- Retrospectives: retro-1.md to retro-4.md
- User Feedback: feedback.md

## Setup & Running

1. Create & activate venv: python -m venv .venv && .\.venv\Scripts\Activate.ps1
2. Install dependencies: pip install -r requirements.txt
3. Run app: python src/app.py

## Testing & Linting

- flake8 src tests features --max-line-length=100
- pytest (64 passing tests)
- behave (16 features, 26 scenarios, 102 steps)
