# Plan — KAN-5 (AI-driven SDLC capstone enhancements for CRUD app)

## 1) Epic summary & scope

**Epic:** KAN-5 — AI-driven SDLC capstone enhancements for CRUD app  
**Goal:** Demonstrate AI-assistant–driven SDLC with human-in-the-loop (HITL) by delivering security, usability, quality gates, observability, and documentation improvements to a small CRUD application.

### In-scope (from Epic description + stories)
- Validation & standardized errors (KAN-6)
- Authentication (KAN-7)
- Authorization / RBAC (KAN-8)
- List search/filter/sort/pagination (KAN-9)
- Audit metadata (KAN-10)
- Soft delete & restore (KAN-11)
- Automated tests & CI quality gate (KAN-12) — **workflow changes explicitly deferred to KAN-12 implementation PR**
- Observability: structured logging + health/readiness (KAN-13)
- API documentation (OpenAPI/examples) + README + Confluence references (KAN-14)

### Out of scope (for this epic plan PR)
- Any production deployment setup beyond what is needed for local run/test
- Non-requested UI overhaul (only “UI if present” touchpoints needed for KAN-9 acceptance criteria)
- CI workflow additions in this planning PR

---

## 2) Story order, dependencies, and rationale

### Proposed delivery order
1. **KAN-6** Validation + standardized error responses  
   *Foundational:* All later auth/RBAC/list behaviors should reuse the same error envelope.
2. **KAN-7** Authentication  
   *Enables:* user identity needed for RBAC + audit fields.
3. **KAN-8** Role-based authorization (Admin/User)  
   *Enables:* proper access control for destructive/admin operations.
4. **KAN-10** Audit metadata (createdAt/updatedAt, createdBy/updatedBy)  
   *Depends on auth:* requires a current user identity.
5. **KAN-11** Soft delete + restore  
   *Depends on DB schema:* adds deleted flags and impacts listing behavior.
6. **KAN-9** Search/filter/sort/pagination  
   *Interacts with soft delete:* default lists should exclude deleted items.
7. **KAN-13** Observability (structured logging + health/readiness)  
   *Useful anytime:* best after error/auth foundations so logs are consistent.
8. **KAN-12** Automated tests + CI gate  
   *Start early:* set up harness early, then expand coverage as features land. (CI workflow in this story’s PR.)
9. **KAN-14** Documentation (OpenAPI/examples/README/Confluence)  
   *Finalize after API stabilizes:* keep incremental docs updates along the way.

### Key dependencies
- KAN-7 depends on KAN-6 (401 should use standard error envelope)
- KAN-8 depends on KAN-7 (needs authenticated user + roles)
- KAN-10 depends on KAN-7 (createdBy/updatedBy)
- KAN-11 depends on KAN-10 (shared migrations approach; common model updates)
- KAN-9 depends on KAN-6 and interacts with KAN-11
- KAN-12 depends on all for complete coverage, but harness can start immediately

---

## 3) Implementation approach (by story)

> Note: The repo appears to be a **Flask** app with **Flask-SQLAlchemy** and **Flask-Migrate** (see `requirements.txt`).

### KAN-6 — Validation + standardized error response
**Approach**
- Define a common error schema:
  - `errorCode` (string)
  - `message` (string)
  - `fieldErrors` (array of `{ field, message }`) optional
- Add a centralized error handler (Flask errorhandler) to convert validation/auth/authorization errors into the standard schema.
- Implement server-side validation for create/update requests.

**Deliverables**
- Global error handler
- Validation checks
- Unit tests for 400 + fieldErrors

**Estimate:** M

### KAN-7 — Authentication
**Open decision (HITL):** Session/cookie auth vs JWT.

**Approach (recommended for demo):** Minimal token-based auth (e.g., signed token) with:
- `POST /login`
- Protected endpoints require auth header/cookie

**Deliverables**
- Auth middleware/decorator
- Login endpoint
- Unit tests for 401 + login success

**Estimate:** M

### KAN-8 — Authorization (RBAC)
**Approach**
- Add roles: `ADMIN`, `USER`
- Enforce per endpoint/method
- Return 403 with standard error schema

**Deliverables**
- Authorization decorator
- Unit tests for 403 vs allowed

**Estimate:** S-M

### KAN-10 — Audit metadata
**Approach**
- Add `createdAt`, `updatedAt`, `createdBy`, `updatedBy` fields to models.
- Ensure server sets these automatically.
- Add DB migration.

**Deliverables**
- Model changes + migration
- Unit tests for audit behavior

**Estimate:** M

### KAN-11 — Soft delete/restore
**Approach**
- Add `deletedAt` (or `isDeleted`) fields.
- Default list excludes deleted items.
- Add restore endpoint.

**Deliverables**
- Model + migration
- Update queries
- Tests

**Estimate:** M

### KAN-9 — Search/filter/sort/pagination
**Approach**
- Update list endpoint to accept query params for:
  - search text
  - filters
  - sort
  - pagination (page/size)
- Include metadata in response.

**Deliverables**
- Endpoint updates
- Tests for pagination + sorting + search

**Estimate:** M

### KAN-13 — Observability
**Approach**
- Add structured logging (json-like) including request id, route, status, duration.
- Add `/health` endpoint (and `/ready` if DB check is needed).

**Deliverables**
- Health endpoint
- Request logging
- Basic test for `/health`

**Estimate:** S

### KAN-12 — Automated tests + CI gate
**Approach**
- Add `pytest` and a test structure.
- Add GitHub Actions workflow to run unit tests on PRs.

**Deliverables**
- Test framework + first tests
- CI workflow (PR gate)

**Estimate:** M

### KAN-14 — Documentation
**Approach**
- Add/update OpenAPI spec or equivalent documentation.
- Update README with local run/test steps.
- Update Confluence pages for FRD/Design/Testing pointers.

**Deliverables**
- README updates
- API docs

**Estimate:** S-M

---

## 4) Branching, PR strategy, and HITL gates

### Branching
- `main`: stable
- Feature branches per story: `feature/KAN-6`, `feature/KAN-7`, etc.
- Optional: `feature/KAN-12-ci` if CI needs separate PR

### PR strategy
- One PR per story (preferred for clear HITL reviews).
- Each PR must:
  - Reference Jira key in title and description
  - Include tests and docs updates as relevant

### Commit conventions
- `KAN-<id>: <imperative summary>` (example: `KAN-6: Standardize validation errors`)

### HITL gates
- **Plan**: human approves `docs/plan.md` (this PR)
- **Design**: human approves Confluence HLD/LLD/wireframes
- **Development**: human reviews each story PR before merge
- **Code review**: reviewer assistant adds PR comments, human approves resolution
- **Testing**: QA assistant provides gherkin + automation, human approves results
- **Deployment**: human validates local deployment steps

---

## 5) Risks & mitigations

- **Unknown current API shape** → Start with KAN-6 error schema first and update incrementally.
- **Auth mechanism decision** → Prefer simplest working approach (token) for demo; document in KAN-7.
- **DB migrations complexity** → Use Flask-Migrate consistently; keep migrations small and reversible.
- **Test flakiness** → Prefer unit/integration tests for API over UI e2e unless UI is required.

---

## 6) Test strategy

- Unit tests for:
  - validation errors (KAN-6)
  - auth 401 + login (KAN-7)
  - RBAC 403 (KAN-8)
  - pagination/search (KAN-9)
  - audit fields (KAN-10)
  - soft delete behavior (KAN-11)
  - health endpoint (KAN-13)

- CI (KAN-12) will run unit tests on every PR.

---

## 7) Definition of Done (DoD)

For each story PR:
- Acceptance criteria met
- Tests added/updated and passing
- Docs updated where needed
- PR reviewed and approved (HITL)

---

## 8) Suggested timeline (adjust after first repo walkthrough)

- Day 1: KAN-6 + harness start
- Day 2: KAN-7 + KAN-8
- Day 3: KAN-10 + KAN-11
- Day 4: KAN-9 + KAN-13
- Day 5: KAN-12 CI finalize + KAN-14 docs sweep
