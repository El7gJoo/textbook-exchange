# Sprint 4 Review

## Completed User Stories (Accepted by PO)
- **UI Badges, Alerts & Encoding Fixes (`TEAM-19`):** Improved visual clarity and contrast for status badges and alerts in `src/static/style.css` and fixed broken character encoding in `src/templates/register.html`.
- **Course Wish List (`TEAM-20`):** Added course wish list functionality (page, routes, database support, unit tests, and BDD scenarios) so students can track textbooks needed for upcoming courses.
- **Quality & Lint Compliance:** Resolved `flake8` line-length (`E501`) warnings across test and step files so lint checks pass cleanly alongside `pytest` and `behave` suites.

## Verification & Release Readiness
- Automated unit (`pytest`) and acceptance (`behave`) test suites pass on `main` with zero `flake8` errors.
- Repository state on `main` is clean and ready for final release tagging (`v1.0`) and capstone demo.
