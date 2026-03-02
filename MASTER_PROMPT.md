MASTER PROMPT — ADMIN DASHBOARD (REFERENCE‑BASED)

You are building an Admin Dashboard for a Cyber Forensics Case Management System.

Use the provided UI reference (card‑based team members dashboard) as the visual and interaction model.

GOAL
- Build a fully functional Admin Dashboard where:
  - Reviewers are displayed as cards
  - Reviewers are created by Admin
  - Reviewers can be enabled/disabled
  - Admin assigns cases to reviewers
  - UI and Backend are fully connected
  - No dummy data exists

FRONTEND (Next.js)
- Create Admin → Team Members page
- Display reviewers in a responsive card grid layout
- Each card must show:
  - Name
  - Email
  - Skills (tags)
  - Active / Disabled status
  - Total assigned cases
- Actions per card:
  - View Profile
  - Disable / Enable
- Add search bar (name/email) and skill filter (multi-select)
- Fetch reviewers from `GET /admin/reviewers` (no static arrays)
- Client components only; defensive rendering

CASE ASSIGNMENT FLOW
- Admin selects an unassigned case
- Admin selects a reviewer from cards
- Click "Assign" to call `POST /admin/cases/{case_id}/assign` with `{ "reviewer_id": "<id>" }`
- Update UI immediately from API response
- Rules: only ACTIVE reviewers selectable; status updated to ASSIGNED

BACKEND (FastAPI)
- Endpoints to implement:
  - `POST /admin/reviewers` — create reviewer, generate password, hash password, persist, return credentials in demo mode
  - `GET /admin/reviewers` — list reviewers with derived fields (`total_cases_assigned`, `active_cases_count`), support search and skill filter
  - `PATCH /admin/reviewers/{id}/toggle` — toggle `is_active`, return updated reviewer
  - `GET /admin/cases` — list cases, support `?unassigned=true`
  - `POST /admin/cases/{case_id}/assign` — validate reviewer active, set `assigned_reviewer_id`, update `status` to `ASSIGNED`, persist, return updated case

AUTH RULES
- All admin routes require `Authorization: Bearer <JWT>`
- Validate JWT and confirm `role === ADMIN`
- Reject unauthorized requests with appropriate HTTP status codes

DATA LAYER
- Use a relational DB (Postgres recommended) and ORM (SQLModel / SQLAlchemy)
- `User` model: `id`, `name`, `email (unique)`, `password_hash`, `role`, `skills` (json/array), `is_active`, `created_at`
- `Case` model: `id`, `case_id` (string), `status`, `assigned_reviewer_id` (nullable), `created_at`, `updated_at`

TESTING (Mandatory)
- Integration tests:
  - Create reviewer → `GET /admin/reviewers` shows new reviewer
  - Toggle reviewer → verify status changes and UI selection disabled
  - Assign case → persists after refresh and reviewer-only views
  - Reviewer login → reviewer sees only their assigned cases
- UI tests (Playwright optional): assert card grid, disable action, assign flow

DEVELOPMENT NOTES
- No auto-assignment logic
- No hardcoded reviewers
- All UI state must come from API responses
- Dates must be ISO strings from backend; render with `toLocaleString()` in frontend
- Demo credentials may be returned only in demo mode

FINAL RESULT (Acceptance)
- Dashboard visually matches card-based reference
- Admin can create/manage reviewers and assign cases
- Reviewers are real accounts (persisted)
- No dummy data
- Admin-only guarding with JWT + role checks


---

Paste this as a single prompt into VS Code / Copilot when you want to implement the feature set.
