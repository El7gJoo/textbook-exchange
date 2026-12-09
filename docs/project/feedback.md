# User Feedback Summary (Sprint 3 MVP Testing)

During Sprint 3, we shared the live MVP (`https://yourbook.pythonanywhere.com`) with 4 university students (buyers and sellers) to validate the core workflow (List → Search → Reserve → Handover).

## Participants & Key Observations

### 1. User 1 (Buyer – Computer Engineering, Year 2)
* **Feedback:** "When I reserve a book by mistake or change my schedule, there is no clear button to cancel my reservation so another student can book it before the 48-hour hold expires."
* **Action Taken:** Added **Buyer Reservation Cancellation** (`TEAM-16`) so buyers can release active holds immediately.

### 2. User 2 (Seller – Software Engineering, Year 3)
* **Feedback:** "After a buyer reserves my book, I want to see clearer visual status badges (Available / Reserved / Sold) and be able to rate the buyer/seller experience after handover."
* **Action Taken:** Improved listing status visibility and prioritized **Seller Ratings** as a Sprint 4 stretch story.

### 3. User 3 (Buyer – Freshman Student)
* **Feedback:** "Searching by course code works great, but it would be helpful to save books I need for next semester or get notified when a specific course textbook is listed."
* **Action Taken:** Added **Course Wish List** to the Sprint 4 backlog.

### 4. User 4 (Moderator / Admin Reviewer)
* **Feedback:** "Admin inventory controls need quick filtering to spot duplicate or policy-violating listings faster."
* **Action Taken:** Enhanced admin moderation controls and validation messages.

## Backlog Reprioritization for Sprint 4
Based on this feedback, the Product Owner reprioritized the backlog for Sprint 4 to focus on:
1. Finalizing and polishing the **Reservation Cancellation** flow (`TEAM-16`).
2. Implementing **Seller Ratings** (Stretch Story) to build trust between students.
3. Improving UI feedback messages and status indicators across mobile and desktop views.
