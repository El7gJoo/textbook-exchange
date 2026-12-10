# Sprint 4 Retrospective

## What Went Well
- **User-Driven Prioritization:** Directly translating Sprint 3 student feedback (eedback.md) into TEAM-16, TEAM-20, and TEAM-21 produced immediate, measurable value in the final product.
- **Consistent Engineering Discipline:** Every story followed the feature-branch + Pull Request + CI (pytest, ehave, lake8) workflow with zero regressions across 64 unit tests and 26 BDD scenarios.
- **Full-Stack Delivery:** Successfully delivered both core backlog items and the TEAM-21 Seller Ratings stretch goal on schedule.

## What Could Be Improved
- **Cross-Platform File Encoding:** PowerShell default UTF-8 with BOM caused a parser hiccup in ehave feature files before standardizing on UTF-8 without BOM.
- **Earlier Edge-Case Fixtures:** Designing shared database fixtures upfront reduces teardown lock issues on Windows SQLite temp files.

## Key Takeaways for Future Iterations
- Enforce UTF-8 (no BOM) and LF line endings via .editorconfig / .gitattributes from Sprint 1.
- Keep user feedback loops short so backlog reprioritization stays grounded in real student usage.
