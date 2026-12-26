# Collaboration Guide — `fcs-scl-game`

> **Current Status:** Repository initialized. **No game design or implementation has started.** Awaiting the Game Director's official specification.

## 1. Non-Negotiable Constraint: RM0 Budget

All future development must stay **RM0** (zero monetary cost).

- Only free, open-source tools, libraries, and engines may be used.
- Only free-tier hosting/deployment options (e.g., GitHub Pages / GitHub Actions within free public-repo quotas) may be used.
- Any assets, audio, fonts, or external services must be free to use with compatible licensing and must not require paid subscriptions, API keys with billing, or credit cards.
- If a requested feature would incur cost, Engineering will pause and propose an RM0 alternative to the Project Owner and Game Director.

---

## 2. Shared Source of Truth

The GitHub repository **`ilhamraduanbis-source/fcs-scl-game`** is the single shared source of truth for:

- Official specifications and approved design documents
- Engineering notes and architecture decisions (once approved)
- Source code, assets, and tests
- Tasks, issues, pull requests, and review feedback
- Release history and deployment configuration

If a decision is discussed outside GitHub, it should be recorded in the repository (in a document, issue, or PR comment) before implementation relies on it.

---

## 3. Roles & Responsibilities

| Role | Who | Responsibilities |
| :--- | :--- | :--- |
| **Project Owner & Creative Director** | Muhammad Ilham bin Raduan | Final decision authority; sets overall vision and priorities; relays/approves official specifications; approves scope changes, PRs, milestones, and releases; enforces the RM0 constraint. |
| **Game Director** | ChatGPT | Authors the official game specification; defines gameplay intent, rules, content direction, and acceptance criteria; reviews builds/demos against creative and design intent; issues change requests or sign-off notes via the Project Owner / GitHub. |
| **Engineering Partner** | Antigravity | Implements approved specifications; manages GitHub repository workflows, commits, PRs, and CI/CD; flags technical constraints, ambiguities, and RM0 risks early; runs automated and browser-based verification; sets up and maintains RM0 deployment; documents engineering outcomes transparently. |

### Role Boundaries
- The Engineering Partner **does not** independently design or alter game mechanics, scope, or creative direction.
- Any gaps or contradictions in a specification are raised back to the Game Director (through the Project Owner or GitHub Issues) for resolution before building.

---

## 4. Communication & Delivery Workflow

Because the Project Owner bridges direction between the Game Director and the Engineering Partner, all handoffs follow a clear written loop anchored in GitHub:

1. **Official Specification (Game Director → Project Owner → GitHub)**
   - The Game Director prepares the official specification.
   - Once approved by the Project Owner, it is added to the repository (e.g., via a markdown doc or GitHub Issue) as the baseline reference.

2. **Feasibility & Clarification Review (Engineering Partner)**
   - Engineering reads the specification, confirms acceptance criteria, verifies RM0 compliance, and flags any open questions, edge cases, or technical trade-offs before writing game code.

3. **Task Planning & Branching**
   - Approved work is tracked via GitHub Issues (and PRs).
   - Feature and fix work happens on dedicated branches (e.g., `feat/<short-name>`, `fix/<short-name>`, `docs/<short-name>`), keeping `main` in a clean, working state.
   - *Note:* Direct pushes to `main` are reserved for explicitly approved initialization or housekeeping tasks.

4. **Implementation & Verification (Engineering Partner)**
   - Engineering implements only the approved scope.
   - Every change is verified locally (builds, automated tests, and browser/visual checks where applicable).
   - Verification results and any remaining limitations are documented in the PR description or commit summary.

5. **Review & Sign-Off (Project Owner & Game Director)**
   - Pull requests reference the corresponding specification or issue.
   - The Project Owner and Game Director review against creative intent, acceptance criteria, and the RM0 rule.
   - Feedback is addressed on the same branch until approved.

6. **Merge & RM0 Deployment**
   - Approved PRs are merged into `main`.
   - Milestones/releases are tagged and deployed via an approved RM0 target (e.g., GitHub Pages) once deployment is configured.

---

## 5. Working Conventions

- **Small, readable changes:** Prefer focused commits and PRs with clear descriptions over large undocumented drops.
- **Evidence over assumptions:** Report exact test results, known bugs, and limitations.
- **Preserve history:** Do not force-push shared branches or overwrite history without explicit Project Owner approval.
- **Licensing & attribution:** Track the source and license of any third-party library or asset added later.
- **Security & privacy:** Never commit secrets, tokens, or personal credentials to this public repository.

---

## 6. Repository Initialization Log

| Date (UTC) | Event | Status |
| :--- | :--- | :--- |
| 2026-12-26 | Repository inspected, read/write access verified, collaboration workflow established in `COLLABORATION.md`. | Awaiting Game Director's official specification |
