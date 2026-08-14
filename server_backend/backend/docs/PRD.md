# Morph‑Guard Admin Dashboard — Product Requirements Document (PRD)

## Product Name

Morph‑Guard Admin Dashboard

## Purpose

Provide a central authority dashboard where an Admin can:

- Create & manage reviewers
- Assign cases to reviewers
- Track reviewer workload & performance
- Monitor case lifecycle
- Control access (enable/disable)

This dashboard is an operational command panel and must be backend-driven.

## User Roles

- Admin (sole user of this dashboard)
  - Full system authority
  - Controls reviewers and cases
  - No media access (security rule)

## Core Modules (Mapped to UI)

1) Team Members (Reviewer Management)
- Card-per-reviewer UI
- Reviewer attributes (backend-driven):
  - `name`
  - `email`
  - `location` (optional)
  - `skills` (tags)
  - `rating` (optional / future)
  - `total_cases_assigned` (derived)
  - `active_cases` (derived)
  - `hours_workload` (derived)
  - `status`: `Active` / `Disabled`
- Admin actions:
  - View profile
  - Enable / Disable reviewer
  - Assign cases
  - Filter by skill
  - Search reviewer

2) Case Assignment Panel
- View unassigned cases
- Assign selected case to selected reviewer
- Prevent assignment to disabled reviewers
- Update case status automatically on assign

3) Case Overview (Read-only)
- Case ID
- Status
- Assigned reviewer
- Created timestamp
- Last updated timestamp

## Security & Rules

- Admin only (JWT + role guard)
- No hardcoded reviewers
- No auto‑assignment logic
- All data must come from backend APIs and reflect DB state only

## Backend Requirements (Authoritative Source)

Database tables (recommended relational DB like Postgres):

- `User` (Admin & Reviewer)
  - `id`
  - `name`
  - `email` (unique)
  - `password_hash`
  - `role` (ADMIN | REVIEWER)
  - `skills` (array/json)
  - `is_active` (boolean)
  - `created_at`

- `Case`
  - `id`
  - `case_id` (string)
  - `status` (e.g., NEW, ASSIGNED, IN_PROGRESS, CLOSED)
  - `assigned_reviewer_id` (nullable)
  - `created_at`
  - `updated_at`

Mandatory APIs (Admin-protected):

- Reviewer Management
  - `POST /admin/reviewers` — create reviewer (generate & hash password; return credentials in demo mode)
  - `GET /admin/reviewers` — list reviewers (include derived workload counts)
  - `PATCH /admin/reviewers/{id}/toggle` — enable/disable reviewer

- Case Management
  - `GET /admin/cases` — list cases (support `?unassigned=true`)
  - `POST /admin/cases/{case_id}/assign` — assign case to reviewer

API rules:
- Validate admin role for all admin routes
- Persist changes to DB
- Return updated state in responses

## Frontend Requirements (Next.js)

- Card-based grid layout (client components only)
- Defensive rendering (handle empty lists & API errors)
- No dummy arrays or placeholder profiles
- Cards must show: Name, Email, Skills (tags), Status (Active/Disabled), Total assigned cases
- Actions: View Profile, Disable/Enable
- Search bar and Skill filter
- Fetch data via `GET /admin/reviewers` and `GET /admin/cases`

## Acceptance Criteria

- Admin can create reviewer and new reviewer appears as a card
- Disable/Enable reflects instantly in UI and backend
- Assignment persists after refresh
- Reviewer login shows only assigned cases
- No `Invalid Date` displays; dates rendered properly
- No dummy data in UI


---

Generated on 2026-02-12
