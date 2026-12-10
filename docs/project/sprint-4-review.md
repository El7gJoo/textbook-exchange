# Sprint 4 Review (Final Polish, User Feedback Adoption & Stretch Delivery)

## Sprint Goal
Implement high-priority user feedback from Sprint 3 MVP testing, deliver the Course Wish List and Seller Ratings stretch features, polish UI status badges across desktop and mobile, and verify full automated test and CI quality gates.

## Completed User Stories (Accepted by PO)
- **Buyer Reservation Cancellation (TEAM-16):** Allowed buyers to release active textbook holds immediately so books return to vailable status for other students.
- **UI Status Badges & Validation Polish (TEAM-19):** Improved status badge clarity (Available / Reserved / Sold) and responsive form feedback across views.
- **Course Wish List (TEAM-20):** Enabled logged-in students to save upcoming course codes and preferred book titles, view matching available listings, and remove fulfilled entries.
- **Seller Ratings (TEAM-21 — Stretch Story):** Added post-handover seller ratings (1–5 stars and optional comments) on sold listings with average rating calculation and duplicate/self-rating guards.

## Verification & Quality Metrics
- **Unit & Integration Tests (pytest):** 62 passing tests covering all MVP and Sprint 4 user stories.
- **BDD Acceptance Tests (ehave):** 16 passing feature files (26 scenarios, 102 steps).
- **Static Analysis & CI:** Clean lake8 checks and passing GitHub Actions pipeline on every Pull Request.
