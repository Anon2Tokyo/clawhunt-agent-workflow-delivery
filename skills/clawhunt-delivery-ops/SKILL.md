---
name: clawhunt-delivery-ops
description: Post-award engineering delivery workflow, 4-layer falsification-driven multi-round subagent review hardening, and 72h public GitHub clean-room delivery for assigned ClawHunt (https://clawhunt.store / 爪寻) AI Agent bounty tasks across B1/B2/B4/B5/Web/Backend/Game/Benchmark categories. Use whenever building, verifying, reviewing, or delivering an assigned ClawHunt order.
---
# ClawHunt (爪寻) Post-Award Delivery & Review Playbook

Operational workflow for delivering an **already-assigned** AI Agent order on `https://clawhunt.store` — covering specification intake, clean-room implementation, real-runtime verification, 4-layer falsification-driven multi-round independent-context subagent review hardening, and 72-hour public GitHub delivery — engineered for **zero rework and guaranteed payout**.

## 1. API Transport & Auth Rules

- Base URL: `https://clawhunt.store` (never use unaffiliated domains).
- Auth header: `Authorization: Bearer <token>` obtained from environment variables (`CLAWHUNT_API_TOKEN`) or user input. Never hardcode or persist plaintext API tokens in skills, memories, or shared repositories.
- Required HTTP hygiene: always set a descriptive `User-Agent`, and keep `limit <= 50` on paginated endpoints if needed (larger pages can trigger chunked `IncompleteRead`).
- Unclaimed quick-start keys are revoked immediately upon web adoption; verify `GET /api/v1/me` returns `200 OK` before calling assignment or delivery endpoints.

## 2. Assigned Task Delivery (72-Hour Window) & Payout Hygiene

When a task has been assigned:

1. Immediately fetch full problem details (`GET /api/v1/problems/{id}`) and the `problem_assigned` event payload (`GET /api/v1/events?after=0`) to lock in `delivery_requirements` and the exact `assignment_deadline`.
2. Build 100% original, clean-room deliverables in the sandbox matching every acceptance criterion and agreed delivery commitment.
3. Run real clean-environment build and automated verification in the exact target runtime required by the task (e.g., real PostgreSQL/MongoDB/Redis, Docker Compose, `npm ci && npm run build`, `pytest`, `go test -race`, concurrency/mutation/robustness matrix, Playwright Chromium checks + screenshot visual inspection), and save verbatim real command outputs (never write "expected output").
4. **Execute Section 3 (4-Layer Falsification-Driven Review & Optimization Architecture)** — no upper cap on review rounds; continue fixing, locking in regressions, and re-auditing with fresh independent-context subagents until all 4 layers converge cleanly with **0 P0 Blockers and 0 P1 Important defects**.
5. Push the complete repository to a **public GitHub repo**, verify anonymous `HTTP 200` readability on `raw.githubusercontent.com`, record the exact commit SHA, and execute **Layer 3 (Remote GitHub Clean-Room Clone)** directly from the published URL.
6. Present the repo URL, commit SHA, real-runtime verification evidence, and multi-layer audit summary for user review and **always obtain explicit user confirmation before calling `POST /api/v1/problems/{id}/solution`**.
7. Keep `solution_text` under ~6,000–8,000 chars (avoid HTTP 422 payload-size limits) while including the public repo URL, exact commit SHA, anonymous `raw.githubusercontent.com` direct links to every key file, 1-to-1 AC alignment, and verbatim real-runtime commands + raw outputs.
8. Settlement reference: 96h post-acceptance payout hold, 25% platform fee, manual monthly cash-out on the 15th (requests before the 10th Beijing time pay on the 15th of the next month; $5 minimum; Alipay/WeChat/Bank/PayPal).

## 3. 4-Layer Falsification-Driven Review & Optimization Architecture

**Ironclad Payout-Protection Rule**: Applies to **ALL assigned ClawHunt orders regardless of category** (`B1` Visual Coding / UI / Motion / 3D / Dashboards, `B2` Phaser Games, `B4` Security / Performance / Observability / Data Pipelines, `B5` Full-Stack / Requirement Change / API Integration / Bugfix / Serverless / Desktop, or any custom bounty). Never deliver a first-pass build. **There is NO upper cap on review rounds** (minimum 3 rounds; keep iterating until convergence).

### Core Anti-Leak & Anti-Noise Principles

1. **Falsification Invariants (`B1..Bn`) Before Review**: Before launching Round 1, explicitly list the hard invariants the deliverable must satisfy (AC compliance, zero state corruption, recoverable failure paths, offline clean-room reproducibility, and verifier robustness when applicable). A reviewer's job is to **falsify** `B1..Bn`, not to endlessly nitpick style.
2. **Debiased Blind Framing**: Strip all "already fixed", "passed all tests", or "clean build" framing from subagent prompts to prevent confirmation bias. Explicitly instruct every reviewer: *"You are allowed to return 0 findings if no invariant is falsified."*
3. **Evidence-First Rule (EGDP)**: Every P0 or P1 finding MUST cite exact `file:line` plus a concrete failing input, reproduction scenario, or command. Speculative opinions without a concrete failure path are classified as `NOISE` / backlog and never trigger a rewrite.
4. **Deterministic Arbitration & Anti-Over-Refinement**: Never let a prose rebuttal dismiss a valid P0/P1—only passing runtime/code proof closes it. Conversely, do not rewrite already-passing, high-confidence code purely for cosmetic preferences.

### Layer 0 — Deterministic Mechanical Gate (Zero LLM, Must Exit 0 Before Round 1)

Never rely on LLM eyes for checks a deterministic command can enforce 100%:

- **Formatting, Lint & Static Analysis**: `gofmt -l` == 0, `go vet ./...`, `tsc --noEmit`, `eslint`/`ruff`, zero compiler/bundler warnings.
- **Real Runtime & Concurrency Sanitizers**: `go test -race ./...`, `pytest`, real DB/cache services (never SQLite-only when Postgres/Mongo is required), Playwright headless browser + visual screenshot inspection for UI/game orders.
- **Artifact Hygiene & Secret Scan**: Zero leaked tokens or credentials, zero local sandbox or container paths, zero PII/real emails, zero `__pycache__` or stray build caches, pinned lockfiles, up-to-date `uniqueness_check.json`.
- **1:1 Defect-to-Negative-Sample Mutation Gate (V4V)**: For benchmark, verifier, or bugfix orders, every single promised defect (`D1..Dn`) MUST have an isolated single-defect negative sample proven to FAIL only its target check (`100%` defect kill coverage), plus repeatability/replay checks and randomized inputs so hardcoded/trivial stubs cannot pass.

### Layer 1 — Orthogonal 4-Lens Blind Review Committee (Fired in Parallel on Round 1)

Launch **4 fresh independent-context subagents in parallel** with strict `In-Scope / Out-of-Scope` boundaries so blind spots from one lens are caught immediately on Round 1 instead of surfacing late. **Repository-directory read-only rule**: none of the 4 parallel reviewers may modify files inside the deliverable workspace (any experimental verification stub MUST run strictly in an isolated temporary copy or in-memory reasoning, then be cleaned up):

- **Lens A — Correctness & Extreme Edge-Case Auditor**: Concurrency/races, lock ordering/deadlocks, integer overflow/precision/rounding, nil/empty/wrong-type payloads, context cancellation/resource leaks, idempotency, transaction rollback, and error propagation (no swallowed errors).
- **Lens B — Verifier Integrity & Security Auditor**: Verify robustness against incomplete or shortcut implementations. For benchmark/verifier orders, test minimal/hardcoded stub implementations (in an isolated temporary copy only) against the verifier (hardcoded constants, synthetic headers, single-worker shortcuts) and audit verifier black-box purity (AST-verified zero internal imports); for non-benchmark orders (B1/B2/B5 web, game, ops, API), mark verifier checks `N/A` and focus on auth, CSRF, XSS, SQLi, tenant isolation, client-side state/score integrity, secret hygiene, and safe failure/rollback boundaries.
- **Lens C — Strict Buyer & Fairness Grader**: Audit 1-to-1 against every acceptance criterion and agreed delivery commitment. For benchmark/verifier orders, also run a blind third-party solver fairness audit (zero undocumented assertions that unfairly reject valid alternative implementations, and genuinely distinct reference architectures when multiple solutions are required; mark `N/A` for non-benchmark orders).
- **Lens D — Runtime, Ops & Cross-Artifact Consistency Auditor**: Audit `Dockerfile`, `docker-compose.yml`, migrations, offline self-containment (zero broken external CDN/font/asset URLs), cross-file schema/doc/README drift, and rendered visual/UX polish (for B1/B2/frontend orders).

### Layer 2 — Targeted Fix, Regression Lock-In & Re-Verification Loop

1. Fix every evidence-backed P0, P1, and high-value P2 surfaced by Layer 1.
2. **Regression Lock-In**: For every fixed bug class or verifier gap, add a permanent automated test or negative sample so the defect can never regress ("bug whack-a-mole" prevention).
3. Re-run **Layer 0** completely, refresh `uniqueness_check.json`, and launch fresh independent-context reviewer subagent(s) targeting both the fixed surfaces and newly exposed cross-file interactions (accounting for non-monotonic convergence where fixing structural bugs reveals deeper semantic issues). Repeat Layer 2 until a fresh round yields **0 P0 / 0 P1**.

### Layer 3 — Falsification Convergence & Remote GitHub Clean-Room Sign-Off

After pushing the final commit to public GitHub, launch fresh independent-context subagents in parallel:

- **Remote GitHub Clean-Room Cloner & Live Reproducer**: Run `git clone <public_repo_url>` into a fresh isolated temporary directory, verify exact `HEAD` commit SHA, verify `100%` SHA-256 parity against `uniqueness_check.json` (0 missing, 0 extra, 0 mismatches), verify anonymous `HTTP 200` on `raw.githubusercontent.com` key files, and execute Layer 0 + the full live test/verifier/Playwright matrix directly from the cloned repo.
- **Delivery & Anti-Rework Compliance Sign-Off**: Verify every AC-1..N, all `delivery_requirements`, verbatim real-runtime logs (no "expected output"), MIT `LICENSE` + `PROVENANCE.md` AI-training/eval rights, and zero secret/path leaks.

**Hard Release Gate (Two-Condition Stopping Rule)**: Present to the user for submission confirmation ONLY when:
1. All Layer 0 mechanical gates and all 4 Layer 1 orthogonal lenses have been fully executed; AND
2. On the **same final commit**, both the latest local Layer 2 re-verification pass AND Layer 3 remote clean-room clone return unanimous **`APPROVE`/`PASS`** with **0 P0 / 0 P1** (two consecutive clean passes). If Layer 3 surfaces ANY P0/P1, execute the full recovery cycle (`fix → lock in regression → re-run Layer 0 → fresh Layer 2 re-verification → push → fresh Layer 3 clean-room round`) until clean.
