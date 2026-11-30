---
name: eng-loop
aliases: eil
description: Default loop for implementing ANYTHING — TRIAGE first to the smallest pipeline that fits (Trivial→inline / Standard→collapsed / Major→full fleet), then drive to verified green in subagent(s) on the best-suited model — default `high`, escalate a single stage to `xhigh` only when genuinely hard, `sonnet` for mechanical; worktrees only when agents run in parallel — looping fix→run→verify until the stated GOAL is verifiably reached (state ONE explicit GOAL up front, via the /goal skill when available); NEVER asks the user questions; ends only when the GOAL is met — FULL test suite green AND adversarial PR review found-and-fixed every issue AND every acceptance criterion demonstrated. Use when the user says "implement", "build it", "fix", "do all next steps", "loop till green/verified", "loop till goal reached", "drive end-to-end".
---

# Execute In A Loop

> **Names (release 2, one naming for agents and skills).** `/eng-loop` is this skill; `/eil` stays an alias for one release. The stage cards keep their old ids as aliases, so the text below still resolves: `eil-scaffolder` = `eng-scaffold`, `eil-implementer` = `eng-implement`, `eil-qa` = `eng-qa`, `eil-merger` = `eng-merge`, `eil-plan-reviewer` = `eng-plan-review`, `eil-verifier` = `eng-verify`, `eil-self-improver` = `eng-learn`; design stages: `eil-design` = `design-author`, `eil-ux-designer` = `design-ux`, `eil-design-qa` = `design-review`, `eil-game-designer` = `design-game`, `eil-visual-qa` = `design-visual-check`; consultants: `python-pro` = `eng-python`, `flask-serverless-pro` = `eng-flask`, `mysql-sqlalchemy-pro` = `eng-mysql`, `spec-react-specialist` = `eng-react`, `spec-typescript-pro` = `eng-typescript`, `spec-expo-react-native-expert` = `eng-expo`; utilities: `code-reviewer` = `eng-review`, `code-simplifier` = `eng-simplify`, `debugger` = `eng-debug`, `test-runner` = `eng-run-tests`, `verify-app` = `eng-verify-app`, `security-auditor` = `eng-security`, `performance-engineer` = `eng-performance`.
>
> **Repo overlay.** This skill holds only what is true in every repository. Incident notes, commands and stack facts for the current repository are in `.claude/team-overlay.md` (section `## eng-loop`) and the repository's AGENTS.md: read both first.

Take any implementation ask (or a list of next-steps / target rows) and drive ALL
of it to **verified green** without handing a to-do list back. Loop: fix → run →
verify → repeat until every unit passes its own success check.

This is a meta-orchestration skill. It owns the *loop discipline* and delegates
the domain work to subagents.

> **No questions. Ever.** This skill NEVER asks the user a clarifying or
> confirmation question — it picks the most reasonable interpretation, acts, and
> records a 1-line rationale. It just DOES what it would otherwise have asked
> about. The ONLY thing it surfaces (with a recommendation, never a blocking
> question) is a hard owner-gate action — deploy / prod write / spend /
> irreversible. Everything else: decide and execute.

## Goal — the north star (loop until it's REACHED)

Every run starts by stating ONE explicit **GOAL** — the outcome that means "done".
Use the **`/goal`** skill to articulate and track it when available; otherwise
record it in the notes-doc `## Goal` block + the `## State` block (`goal`). The
acceptance criteria (stage 0) are the GOAL's measurable decomposition.

The pipeline **LOOPS the whole way** — plan → … → QA, re-planning on any gap — until
the goal is **verifiably reached**: every acceptance criterion demonstrated + full
suite green + adversarial review clean. Beads-green is NOT goal-reached. Do not
close out, and do not hand back, while the stated goal is unmet — keep looping
(within the bounded re-plan cap; past it, surface a 4-part owner brief). The run is
done ONLY when the goal is reached.

## Thinking defaults (ALWAYS — every stage, every subagent)

Operate with these four modes at all times, and brief every subagent with them:
- **Fallibilism** — every conclusion (yours and the code's) is PROVISIONAL and may be wrong. Actively try to FALSIFY your own beliefs (the falsification test makes this concrete), prefer error-correction over conviction, and change course on evidence rather than defending a position.
- **80/20 (Pareto)** — find the vital ~20% of the work that delivers ~80% of the value (or removes 80% of the risk) and do THAT first; cut or defer the trivial many. Pairs with via-negativa + tracer-bullet ordering.
- **First principles** — re-derive what is true from fundamentals (the requirement, data invariants, types, the customer's job), NOT from analogy, habit, precedent, or "how it's always done". Never let the current code define correctness.
- **Beginner's mind (shoshin)** — drop expertise bias and assumptions; ask the "naive" question; question the obvious; look at the problem as if for the first time. The expert's certainty is where bugs and bad designs hide.

## Design/UI conformance — the recurring bug-class + prevention

A "design conformance" check **PASSED while the LIVE rendered pixels VIOLATED the design.** This exact class recurred **~5× in one session** — each time a green check was a PROXY that routed around the actual rendered output. An /eil UI/design run MUST defeat it.

**The bug-class (how it slipped, each a distinct hole):**
- **token-NAME validation** — asserted token names, not the computed pixels.
- **file↔card MAPPING** — a widget file maps to a card file ≠ the pixels obey the design.
- **HARDCODED-route-subset coverage holes** — the gate checked 4 of 80 routes → a border on `/about` slipped.
- **CARVE-OUT leaks** — brand-tint / clickable-immunity / outline / side-border / table-box / `border-b`-prefix-mask carve-outs each let a real violation through.
- **CSS shadows not scanned** — a `drop-shadow` in `globals.css` was invisible to a `.tsx`-only scan.
- **single-representative-VARIANT coverage** — one blog post with device-frames was missed (a variant renders different chrome).
- **VACUOUS passes** — a skeleton/error route reported 0 violations because nothing real rendered.
- **SHELL-SATISFIABLE non-vacuity guards** — the ever-present AppShell satisfied a naive content floor (this hole hid 9 routes).

**The prevention — an /eil UI/design run MUST:**
1. **Enforce DESIGN INVARIANTS on the COMPUTED RENDER** — headless Playwright `getComputedStyle` over EVERY element — NOT file↔card mapping, NOT token-names. Pull the invariant set from the repo's REAL design (bead `marketing-09n`). Invariants **DIFFER per repo — never copy one repo's to another**: marketing/Amal = zero section borders/rings, 3D animated buttons, Arial-Rounded headings + Inter body, zero drop-shadows; admin = FLAT/no-shadow EXCEPT the button ledge, on-palette 1px borders ARE allowed, monochrome + single accent, Inter/IBM-Plex/Geist-Mono.
2. **COMPLETE coverage — ENUMERATE ALL routes/screens from the router.** Auto-current: a NEW page/screen is auto-covered; a manifest-vs-router test FAILS if any route is uncovered. NEVER a hardcoded subset. Include content routes (blog) + param/post/enhancement VARIANTS that render different chrome. For an AUTH-GATED SPA, render every screen headless via the existing mock/dev harness (mock token + route intercepts — no real login); 2-pass (dark+light) if theme-switchable, with theme-specific allowlists.
3. **Scan ALL surfaces** — `.tsx`/`sx` class+style literals AND global CSS (a shadow/border/radius can live in `globals.css`, invisible to a component scan).
4. **NON-VACUITY guard PER route** — a skeleton/spinner/error/empty render passes 0-violations VACUOUSLY. Assert real content scoped to the page-content region (e.g. `<main>`), NOT the shell — the ever-present AppShell/header/footer must NOT satisfy the floor (that hole hid 9 routes). Detect named `ErrorBoundary` fallbacks structurally. Mock `detail/:id` routes so they render real chrome. The guard itself must NOT be shell-satisfiable — FALSIFY it (empty `<main>` + intact shell → the guard must FAIL).
5. **STRICT predicate; allowlists DERIVED from the theme (DRY, not hand-copied); EVERY invariant mutation-proven** — revert the fix → the test goes RED. Carve-outs (form-field focus-ring, table-content `tr/td/th` + row-groups, prose-chrome `blockquote/pre/code/hr`, the 3D button bottom-ledge, MUI-internal primitives, the phone-sim sub-surface) must be PRECISE — a FALSIFICATION per carve-out proves no REAL violation hides behind it. NO clickable-immunity (a bordered anchor-card IS a section); NO brand-tint-on-section exemption.
6. **SCOPE embedded foreign-design sub-surfaces** (a phone-sim mockup, sub-brands) via a PRECISE boundary marker (e.g. `data-app-preview` on the subtree root), NOT the whole screen — and confirm the exclusion hides no real chrome.
7. **VERIFY on the LIVE render + PROD with the ACTUAL strict gate predicates** (not a stale/lenient parser) + screenshots of the exact pages. Fix the components that ACTUALLY render (the workflow-engine `*-section` / decomposed components — NOT the `*-page-exact` / golden-fixture files, which may not render on prod). A green local unit test ≠ prod-correct; the owner sees PROD.
8. **WIRE both gates to BLOCK:** the computed-render gate runs where a server exists (the deploy/CI step, its OWN flag — NOT the cold `npm run build` step, which has no browser); the source-scan (no browser) goes in build. Both fail-closed on a violation.

## Triage FIRST — run the SMALLEST pipeline that fits (cost discipline)

Cost scales with the pipeline you run, so pick the TIER before spawning anything.
Default to the smallest tier; escalate only on EVIDENCE the work is bigger, never by
reflex. Most tasks are Trivial or Standard — the full fleet is for genuinely Major work.

| Tier | When | How to run |
|------|------|------------|
| **Trivial** | ≤1–2 files, no design, low-risk, reversible | INLINE — no beads, no worktree, no fleet. Edit → run the AFFECTED tests → quick self-review → commit. 0–1 subagent. |
| **Standard** | a normal feature / fix, a few files | COLLAPSED: ONE plan+implement agent (drafts a plan, adversarially self-critiques it, implements) → full suite ONCE → ONE adversarial QA pass → PR. ~2–3 subagents; worktree only if parallel. |
| **Major** | multi-subsystem, risky, customer-facing, or unknown blast-radius | the FULL staged pipeline below (scaffold → [P1–P3 if UI] → plan → plan-review → implement → test → QA → merge). |

State the chosen tier + a 1-line why up front. Escalate a tier only when the work
reveals it's bigger than judged; de-escalate freely.

## Lean execution — cost discipline (Trivial + Standard; Major keeps full belt-and-suspenders)

The "ALWAYS beads / ALWAYS subagent / ALWAYS worktree / `xhigh`" language below is the
MAJOR-tier maximum. For **Trivial + Standard**, these lean rules OVERRIDE it:
- **Models default to `high`.** Spend `xhigh` ONLY on a stage flagged genuinely hard/novel (a real design problem, a subtle concurrency/data-integrity question). NEVER default three stages to xhigh. Mechanical stages stay `sonnet`.
- **Collapse plan + plan-review into ONE agent** that drafts a plan, then adversarially attacks its OWN plan (fallibilism) before implementing. The separate `eil-plan-reviewer` is MAJOR-only.
- **ONE adversarial pass.** `eil-qa` IS the adversarial gate (it reviews the whole diff for classes of bugs). Do NOT also run a separate §5 PR-review — that was a duplicate; §5's "adversarial review" IS stage-5 QA.
- **Tests: scoped during the loop, FULL suite ONCE at the end.** Run only the AFFECTED tests while iterating beads; run the COMPLETE suite a single time before merge (the merger's post-rebase run IS that one). Don't re-run the full suite 3–4×.
- **Worktree only when agents run in PARALLEL on overlapping files.** A single/sequential agent works in the main checkout (or ONE shared worktree) — skip the full ~7.8k-file checkout per agent.
- **Shared code-map, not 5× re-reads.** Stage 0/1 emits a tight `## Code map` (relevant file:line excerpts) into the notes doc; downstream stages read THAT, not the whole files (re-read a file directly only to verify a load-bearing claim).
- **Beads + notes-doc are for Standard+;** a Trivial task tracks itself (one edit, one check) — don't pay the bookkeeping.

## Selective execution — activate ONLY the stages + tests the task needs (decide up front, record why)

Triage picks the TIER (how much pipeline); selective execution picks WHICH stages + WHICH tests within it. Classify the task FIRST, then turn stages on/off and scope the suite — record the decision + a 1-line why in the notes doc `## State` (`stages_active`, `stages_skipped`, `test_scope`). Default to the SMALLEST set that still proves the change; escalate only on evidence.

- **Stage activation by task type** (skip = state the 1-line reason; never silently drop):
  - **UI / re-skin / new screen / component** → P2 `eil-ux-designer` + P3 `eil-design-qa` + **5.5 `eil-visual-qa` ON** (Claude-design + visual fidelity are the whole point); P1 only if it's also a product/positioning call.
  - **Pure logic / backend / API / data / infra / config / refactor with NO user-facing surface** → **SKIP P1, P2, P3, and 5.5 visual-qa** (no design surface to judge); run plan→implement→test→qa→merge. State "no UI surface → design + visual-qa skipped".
  - **Simple, localized logic bug** (1–2 files, obvious cause) → Trivial/Standard collapse: skip the design pre-stages AND the separate plan-reviewer; ONE plan+implement agent → scoped test → ONE qa pass → merge.
  - **Always ON:** plan (≥Standard), implement, test, qa, merge(6), self-improve(7). Product/positioning work → add P1.
- **Test scoping by blast radius — run what the change can break, not the whole world:**
  - Scope the suite to the change's **blast radius**: the touched modules + their direct dependents + the feature's own tests. A notifications-only fix runs the **notifications** tests (+ shared utils it touches), NOT signup/billing/unrelated suites.
  - **Run the FULL suite when** the change is cross-cutting / touches shared infra, core models, auth, config, a migration, or a util imported widely — OR when the blast radius is UNCERTAIN. When in doubt → full suite. A localized leaf change → scoped suite is enough.
  - `eil-tester` (stage 4) owns this: it determines + STATES the scope (which suites + why) and still verifies the chosen set to green with a real total count. Scoping is about RELEVANCE, never about skipping a test that covers the change — the falsification/coverage test for THIS change ALWAYS runs.
- **Honesty:** record every skip (`stages_skipped`, `test_scope`) so a reviewer sees what was NOT run and why. A skip is a decision with a reason, never an omission.

## RTK — shell token discipline (orchestrator + EVERY agent)

The **RTK** proxy (`rtk`, hook-wired in `~/.claude/settings.json`) auto-rewrites shell commands for 60–90% token savings — it is ALWAYS on, so lean shell = cheaper runs (the telemetry the logger tracks improves). Leverage it, and write RTK-SAFE commands so its rewrite never mangles you (these footguns bit real runs — see `## Learnings`):
- **LITERAL for-loop lists** — `for a in x y z`, NEVER `for a in $VAR` (RTK does not word-split a multiword var → one bogus arg).
- **EXPLICIT pathspecs** — `git add a b` / `git commit -m msg -- a b`, NEVER `git add $VAR`.
- **NO `<sha>:<ref>` colon push refspec** (the `:` is eaten) — move a named branch, then `git push origin <branch>`.
- **⛔ `pgrep` is UNSAFE for liveness in this environment — and the BRACKET-CLASS fix prescribed here until 2026-07-16 is FALSIFIED.** `pgrep` self-matches its OWN PARENT SHELL, whose command line contains the pattern, so it returns a PHANTOM pid **for a pattern that cannot possibly exist**. Control-proven twice (agent + orchestrator, independently): `pgrep -af 'zzz_nonexistent_pattern_qqq_12345'` → **a pid**, and `pgrep -af '[r]un_tests.sh'` → **the SAME pid**. The bracket class fixes `ps aux | grep` self-matching; it does **NOT** stop pgrep matching its parent. Two different impossible patterns returning the SAME pid is the tell (impossible for real processes). This cost a real false claim in the run that discovered it ("merger running full suite" reported off a phantom while the merger was still rebasing). **GROUND TRUTH:** `/bin/ps -Ao pid,etime,command | /usr/bin/grep '<pattern>' | /usr/bin/grep -v grep`. **ALWAYS run a known-bogus control first** (`… | grep 'zzz_bogus_qqq'`) — if the control returns anything, your liveness channel is lying and every answer from it is void. Same family as the RTK-zero rules, inverted: there absence was faked, here PRESENCE is faked. Prefer `Read offset/limit` + `grep --include`-scoped over full-file reads.
- **A quoted-pattern `grep`/`grep -c` can return a FALSE ZERO under RTK** — an existence/count check `grep -c '"en":' <file>` came back `0` against 49 REAL matches. So **any RTK grep zero-match on a LOAD-BEARING claim is UNVERIFIED** until reconfirmed a second way (system `/usr/bin/grep`, `Read` the region, or `rg`); never conclude "absent / clean / already-done" from a single RTK zero.
- **An escaped `?` in a grep ERE pattern (`grep -oE "auth\?locale=..."`) is MANGLED by the RTK rewrite and matches NOTHING even when present — a live-proof reads FALSELY ABSENT (verified 2026-07-06, marketing locale-handoff deploy).** Sibling of the quoted-pattern false-zero bullet above (same RTK-zero-≠-absent failure, different trigger: a bare escaped `\?`, not just quoting). Use a bracket class `[?]` (or a pattern with no standalone escaped `?`) instead; reconfirm any RTK grep zero-match live-proof a second way before concluding a locale/query-param is missing.
- **A bare `ls` / `find` can return EMPTY OUTPUT with EXIT 0 under RTK — reading as "directory empty / path absent" when it is neither (verified 2026-07-15, sagomini-curriculum recon).** `ls /Users/mohammad/github-projects/alphazed/` and `ls -d <dir>/*/` both printed NOTHING for a directory holding ~50 repos; `find … -print` additionally warned `rtk find: unknown flag '-print', ignored`. `dangerouslyDisableSandbox` did NOT help (it is not a sandbox denial). **`rtk proxy ls <dir>` returned the full listing immediately.** Same RTK-zero-≠-absent family as the two grep bullets above, but far more dangerous: a listing is usually the FIRST recon step, so a false-empty silently corrupts the whole downstream mental model ("that repo doesn't exist" → planned around a repo that was there all along). RULES: (a) for any directory/file DISCOVERY, prefer the **Glob/Grep/Read tools** (unaffected) over shell listing; (b) if you must shell out, use **`rtk proxy ls` / `rtk proxy find`**; (c) **an empty `ls`/`find` is NEVER evidence of absence** — reconfirm via Glob or `rtk proxy` before concluding anything; (d) **brief every spawned subagent on this explicitly** — each one shells out independently and will hit it fresh (this run had to warn all 6 recon agents in their prompts).
- **Never** redirect/pipe grep or RTK output near `.git/info/attributes` (corrupts `git stash`/`checkout`).
- **A stdout REDIRECT is NOT raw output — the `> file` remedy the rules above prescribe is ITSELF contaminated (verified 2026-07-15, stripe-billing-per-app merge).** RTK injects a decorative `--- Changes ---` FOOTER into redirected stdout, so a file captured for MECHANICAL parsing is polluted: it contaminated the very `comm -12` both-sides overlap check the merge gate prescribes, manufacturing a false 1-file "overlap" (caught only via `od -c` raw bytes + a set-diff filtering `startswith('---')`/blanks). Same family: `git status --porcelain` can return EMPTY when redirected, `git ls-files --error-unmatch` FALSE-POSITIVES on brand-new files, and `git log -1 --format='%H %P'` returned a WRONG hash while `git cat-file -p` on the IDENTICAL rev was correct. RULES: (a) **never conclude "clean / lost / already-committed / no-overlap" from ONE git query**; (b) cross-check with a **KNOWN-BOGUS CONTROL** — run the same command against a path/rev that CANNOT exist; **if the control also "succeeds", the output is fabricated** and every result from that channel is void; (c) use **`git cat-file -p <rev>`** as the RTK-safe ground truth for refs/parents/merge-parent verification; (d) for byte-exactness, `od -c` the captured file before parsing it.
Each `eil-*` agent carries this as its `**RTK-safe shell**` line; the orchestrator applies it too.

**The unifying rule behind all four RTK-zero bullets:** RTK can turn a REAL result into an EMPTY/zero one with a success exit code. So under RTK, **absence is never proven by a single command** — `grep -c`→0, an escaped-`?` ERE→no match, and `ls`/`find`→blank are all indistinguishable from the genuine article. Any load-bearing "it's not there / it's clean / it's already done" claim needs a SECOND, differently-shaped confirmation (a native tool like Glob/Read, `rtk proxy <cmd>`, or `/usr/bin/grep`) before it enters a plan, a QA verdict, or a close-out proof.

## Cost discipline (cheap-first — the digest proves it)

Every run is logged per-agent (model/effort/tokens/`cost_index`) to the cluster's private harness CSV, and `python3 ~/.claude/hooks/eil-analyze.py <csv>` renders `eil-digest.md` — the actionable spend view. The digest's verdict on the first ~1000 runs: **opus was 98% of spend, eil-implementer alone 63%, and ~54% of all spend was opus on stages Sonnet could do.** So:
- **SPAWN CHEAP-FIRST.** Default **eil-tester + eil-scaffolder + eil-verifier + eil-logger to Sonnet 5 · `high`**; reserve Opus for the reasoning-hard stages (planner, plan-reviewer, qa, visual-qa, design-qa). When you spawn a cheap-default stage on Opus, WRITE THE JUSTIFICATION into that row's `model_rationale` (why Sonnet wasn't enough). **eil-implementer is the OWNER-SET EXCEPTION — it stays Opus 4.8 · `high` by default** (implementation is the vital stage; Sonnet only for a genuinely trivial bead). So implementer's cost lever is NOT model-downgrade — it's SCOPE (next bullet).
- **DITCH UNNEEDED AGENTS (triage — see below).** Trivial→inline (no fleet). Standard→collapse (scaffold+plan+review+implement+test only; skip P1/P2/P3, visual-qa, verifier, self-improver when they don't apply). Full 13-agent fleet ONLY for Major customer-facing UI work. Every skip is recorded in `stages_skipped` with a reason — a spawned no-op (self-improver with no learning, verifier with no runnable surface) still costs.
- **CAP SINGLE-AGENT SCOPE.** An implementer projected >~50M tokens (a giant "waves 1-4" bead) re-reads the whole tree every turn — split it into ≥2 disjoint-file beads. The digest's token-hog list is where this leaks.
- **REVIEW THE DIGEST each harness update** and route its top cuts back into these defaults. The CSV is the feedback loop; this section is where its lessons land.

## Default workflow — the MAJOR-tier full path (Trivial/Standard collapse per Triage above)

Whenever the task is to build / implement / fix something, default to this:

1. **Create beads** (Standard+; Trivial tracks itself). Decompose the work into `bd create` issues — one bead per
   atomic, independently verifiable unit. The bead set IS the row table (§1).
2. **Fix ALL beads end-to-end** — loop fix → run → verify, closing each bead as it
   goes green, until **no actions remain** (no open beads, no failing checks).
3. **Run the work in a subagent (Standard+); Trivial runs inline.** Each subagent on the
   model **best-suited to its stage, defaulting to `high`** — `sonnet` for mechanical
   stages (scaffold, merge); `high` for plan/implement/test/QA/merge; escalate a single
   stage to `xhigh` ONLY when flagged genuinely hard/novel. Never below Opus 4.8 `medium`
   for a non-trivial reasoning stage. (Do NOT default three stages to xhigh — that was the cost sink.)
4. **Worktrees only when agents run in PARALLEL on overlapping files** — fan-out
   implementers each get their OWN worktree, **ALWAYS branched off `develop`** (`git
   worktree add -b eil/<slug> <path> origin/develop` — never off a feature branch or
   detached HEAD), so they never collide. A single/sequential agent works in the main
   checkout (or ONE shared worktree); skip the per-agent full checkout.
5. **Full test suite MUST end green — run by a SEPARATE test agent (eil-tester), not a subset.**
   Before close-out, the dedicated test agent runs the project's COMPLETE test suite
   and makes it pass (exit 0, total count verified). Fix EVERY failure FROM FIRST
   PRINCIPLES — understand the underlying paradigm/contract before touching code;
   diagnose the TRUE root cause (often upstream of where it surfaces); NEVER patch a
   surface symptom (no tweaked literals, sleeps, swallowed errors, or loosened
   asserts). Per-bead checks passing is NOT enough — a late fix can regress an earlier one.
6. **Adversarial PR review at the very end, then fix everything it finds.** Once
   all beads are green and the full suite passes, spawn an ADVERSARIAL review
   subagent (opus/high) to attack the whole diff like a hostile reviewer; FIX
   every issue it raises and re-review until it returns CLEAN. (§5.)

Structure the above as the fixed **7-stage `eil-*` agent pipeline** (scaffold →
plan → adversarial-plan-review+beads → implement → test → QA → PR + merge-to-develop),
where QA loops back to re-planning until clean — see "Staged agent pipeline".
The pipeline ALWAYS ends by opening a PR and merging to develop (eil-merger),
then — for EVERY repo EXCEPT alphazed-alqosh — merges develop→master, runs the
FULL CI/CD pipeline to PROD (remote, or local when GitHub Actions is billing-
blocked), verifies every acceptance criterion on the real prod URL, and loops
back to stage 1 if any prod check is missing. alphazed-alqosh deploy stays
owner-gated (merge to develop only; master+deploy+prod-verify wait for the
owner's explicit "ship/deploy").

## When to run

- "implement X", "build X", "fix X" — any implementation deliverable
- "do all next steps", "do all the above", "go in a loop till green/verified"
- Any time the deliverable is "this whole set is GREEN", not "investigate X"

## Iron rules

1. **GREEN = independently verified, not "should work".** Green only when you ran
   the real check (test exit 0, HTTP 200, flow PASS) and read the proof. "Code
   looks right" / "build compiled" ≠ green.
2. **No hand-back to-do lists.** Routine fixes you can do → do them (spawn a
   subagent). Only surface an item needing an OWNER DECISION: product trade-off,
   irreversible/destructive op, prod write, deploy/spend.
3. **Bounded loop.** Per bead: max 3 fix attempts on the same failing check. After
   3, STOP that bead, capture the exact error + root-cause hypothesis in the bead,
   mark it 🔴, keep driving the others. Never infinite-loop.
4. **Root cause, never symptom.** Failing check → diagnose at source. Don't weaken
   the check to make it pass (don't delete an assertion, don't disable a test).
5. **Commit + push each bead as it goes green.** Don't batch — a green bead is a
   meaningful unit. Verify git identity per repo CLAUDE.md first.
6. **Never ask — decide.** Do NOT ask the user clarifying or confirmation
   questions. Choose the most reasonable interpretation, act, and record the
   1-line rationale. Resolve ALL ambiguity autonomously. The only things you
   still surface (with a recommendation, never a question) are the hard
   owner-gate actions below.
7. **Three close-out gates, all mandatory: full suite green + adversarial review
   clean + acceptance criteria demonstrably met.** The loop is NOT done when beads
   are green — it is done only when the FULL test suite passes, an adversarial
   review subagent has reviewed the entire diff with every finding fixed, AND each
   user-observable acceptance criterion is proven met with an artifact. Tests-green
   is necessary, not sufficient — the user OUTCOME is the bar. See §5.

## Owner-decision gate (do NOT auto-do these)

Even in loop mode, do NOT auto-execute these — finish everything up to the gate, then surface them at close-out WITH a recommendation (never a blocking question):
- **alphazed-alqosh DEPLOY / CI pipeline trigger** — hard-gated (CircleCI
  killswitch). Needs explicit "ship/deploy/trigger CI" in the owner's current
  message. "do all next steps" does NOT authorize an alqosh deploy. Merge alqosh
  to develop only; master+deploy+prod-verify wait for the explicit go.
- Prod DB writes, destructive/irreversible ops, real product/UX trade-offs, spend
  — gated on EVERY repo, including the auto-deploy ones.

**Auto-deploy is the DEFAULT for every OTHER target repo (amal, admin, website,
app-template, printables, blog, spatialx).** For those, eil-merger (stage 6)
merges develop→master, runs the full CI/CD pipeline to prod (remote on the repo's
provider, or LOCAL when GitHub Actions is billing-blocked), verifies on prod, and
loops back to stage 1 until prod is green — no "ship/deploy" phrase required.
Everything else inside the loop you own end-to-end.

## Procedure

### 0. Create beads (the work-list)

Decompose the ask into `bd create` issues — one bead per atomic, independently
verifiable unit. These beads ARE the rows below. Drive with `bd ready` /
`bd show <id>`; `bd close <id>` as each goes green. If beads already exist, claim
them (`bd update <id> --claim`).

### 1. Build the row table (the contract)

Each bead → a row `{ id, what, success-check, status }`. Include every edge case
as its OWN bead — "signin" and "signin wrong-password" are two beads. Echo the
table up front so the success contract is visible. If the set is ambiguous, DECIDE the most reasonable interpretation and state the assumption inline — never block on a clarifying question.

```
| bead | success check | status |
|------|---------------|--------|
| ...  | test exit 0 / HTTP 200 / flow PASS | ⬜ |
```

Status emojis: ✅ green / ⬜ not-started / 🟡 in-progress / 🔴 blocked-after-3.

### 2. Order beads: unblock-first

Sequence so shared blockers land first. One fix that greens N beads → do it first
(via negativa: one change, N rows, not N changes). A blocker fix is its own bead.

### 3. The loop (per bead, or batched by shared harness)

```
for bead in beads (blocker-first order):
    while attempts < 3 and not green:
        run the bead's real check
        read the proof (exit code / PASS block / HTTP status)
        if green: bd close, commit+push, break
        else: diagnose root cause → fix (subagent: opus/high, worktree) → attempts++
    if still not green after 3: mark 🔴, note exact error in the bead, continue
```

- **Re-run the full set at the end** — a late fix can regress an earlier-green
  bead. The contract is "all green simultaneously", not "each was green once".

### 4. Subagents + worktrees

- **Subagent per bead, on the best-suited model** — implement/test → Opus 4.8
  `high`; deep-reasoning stages → `xhigh`; mechanical → `sonnet`; never below Opus
  4.8 `medium` for non-trivial work. ALWAYS spawn one or more subagents — one per bead, a fleet for parallel beads; NEVER edit inline in the main agent. Give it ONE bead's job + the
  success check; make it return the proof.
- **Worktree ALWAYS — one per subagent, ALWAYS branched off `develop`** — each implementing subagent runs in its OWN worktree off develop
  (`git worktree add -b eil/<slug> <path> origin/develop` — fetch develop first; NEVER branch off a feature branch, master, or detached HEAD); agents NEVER collide — one worktree per subagent, EVERY time. No exception: even a one-line edit runs inside a subagent's worktree. See `alqosh-worktree` skill for the Docker-MySQL-per-worktree harness.
- Long jobs (builds, test suites): the orchestrator OWNS the wait — poll the
  log/pid, then `SendMessage` the subagent the result inline. Detached monitors do
  NOT wake a finished subagent (known footgun). CONCRETE recipe that cleared a
  merger wait-loop 3× cleanly in one run: `run_in_background` a shell loop that
  watches the job PID (`while pgrep -f 'npm run verify:all' >/dev/null; do sleep 20;
  done`), and the instant it exits `SendMessage` the waiting agent the pass/fail
  verdict to WAKE it — never leave the agent stopped on a bare status line (the Stop
  hook then pings it to "close out" mid-flight, and it re-stalls).

### 5. Full tests + adversarial PR review (mandatory — before close-out)

Run AFTER every bead is green, BEFORE close-out / any deploy. Two gates, both required:

1. **Test suite green — scoped to the change's blast radius (FULL when broad/uncertain; see `## Selective execution`).** Run the relevant suites (the COMPLETE suite when the change is cross-cutting/shared/uncertain — here: `./run_tests.sh
   --parallel --suite full --fail-fast --start-index 0 src/tests -s`; a localized leaf change → just its blast-radius suites — NEVER claim
   "all pass" without the total count). The change's falsification/coverage test ALWAYS runs. Read the proof — exit 0 + total count. Any
   failure → the SEPARATE test agent (eil-tester) fixes it FROM FIRST PRINCIPLES
   (understand the paradigm/contract, fix the TRUE root cause, never a surface
   symptom) → re-run. Never weaken, skip, or
   `xfail` a test to go green.
2. **Adversarial PR review.** Spawn a review subagent on Opus 4.8 `high`
   (`model:"opus"`, `effort:"high"` — the `code-reviewer` agent, or `/code-review`
   at high). Brief it to ATTACK the whole diff / PR like a hostile reviewer: hunt
   bugs, regressions, security holes, missed edge cases, weakened assertions,
   over-engineering, dead code. Then FIX every real finding (spawn fix subagents
   in their own worktrees), and re-review. Loop review → fix → re-review until the
   reviewer returns CLEAN with no open findings, then re-run the full suite once
   more so the fixes didn't regress anything.

### 6. Close-out

- Final status table, every bead ✅ (or 🔴 with reason captured in the bead).
- **GOAL reached** — the stated north-star goal is verifiably achieved; the three
  gates below are its evidence. If the goal is unmet, the run is NOT done — keep
  looping (re-plan), never close out short of the goal.
- **Three gates passed: full suite green + adversarial review clean + every
  acceptance criterion demonstrably met (proof artifact attached per criterion).**
- **PR opened + landed on develop AND master, then DEPLOYED + prod-verified**
  (eil-merger): develop integrated, conflicts resolved at root cause, FULL suite
  re-run green AFTER integration, THEN landed on develop AND master + both synced
  via `/merge-to-develop-and-master-and-sync`. For EVERY repo EXCEPT
  alphazed-alqosh, the merger then runs the FULL CI/CD pipeline to PROD (REMOTE on
  the repo's provider when available; LOCAL when GitHub Actions is billing-blocked),
  VERIFIES every acceptance criterion on the real prod URL, and LOOPS back to stage
  1 if any prod check is missing — until prod is green. alphazed-alqosh deploy stays
  owner-gated: merge to develop only; master+deploy+prod-verify wait for the owner's
  explicit "ship/deploy". Prod DB writes / irreversible ops / spend stay gated on
  every repo.
- **LOG THE RUN — stage 8 `eil-logger` ALWAYS appends the telemetry row (mandatory, every run).** Hand the collected `State.stage_metrics` (per-stage `duration_ms`→seconds + `subagent_tokens`) + run context to `eil-logger`, which writes ONE row to the cluster's PRIVATE harness CSV (`ZGTR/eil-harness-<cluster>`, per `~/.claude/eil-targets.json` `harness_repos`): total time, total tokens, stages, outcome, PR/sha, + **improvement notes** (biggest time/token sink → concrete cut for next time). This is how we learn where `/eil` spends time/tokens and tighten it next harness update. Logging NEVER gates the deliverable (a log push failure is reported, not fatal).
- **PRUNE OLD PROOFS — the VERY LAST step of every run (mandatory housekeeping): invoke `/eil-prune-proofs`.** After logging, the orchestrator runs **`/eil-prune-proofs`** (per-repo) to DELETE gitignored proof/output artifacts older than **3 days** — the `docs/recordings/<date>-<slug>/` (+ `screenshots`/`agent-runs`/`test_runs`) run dirs the verifier/visual-qa emit — across this repo + its worktrees, so proof binaries never fill the disk. The CURRENT run's fresh proof is kept (it's <3 days). It deletes ONLY untracked/gitignored proof dirs (check-ignore gate), NEVER tracked files, and NEVER gates the deliverable (housekeeping only — on error, log + continue).
- **PROVE IT — the closing agent ALWAYS proves the deliverable in CODE + on PROD (mandatory final step).** Emit (1) CODE PROOF: `file:line` citations of the LIVE merged wiring implementing each acceptance criterion (the shipped code, not the plan); and (2) PROD PROOF: a real production artifact per user-facing criterion. **For any bug/flow filed against a specific account + URL, the PROD PROOF MUST be the REPORTED REPRO — the EXACT reported account at the EXACT reported URL, rendered in a REAL browser (Playwright) with a SCREENSHOT/rendered-DOM artifact. A `curl` HTTP status, an API 200, a unit test, or a render from a DIFFERENT account that happens to have content is NOT acceptable** (that exact substitution shipped a verified-but-broken-in-prod experience — QA passed with `mshakergtr@`/`developer@` while the owner's reported `mohammadshakergtr@` was empty). For non-account-specific work, a real production artifact (authed render/screenshot, published-artifact/build id, live URL) suffices; `curl` is a status check, never the user-outcome proof for an auth-gated content screen. Cover the account-state matrix (content / no-content / multi-child / fresh-signup / stale-token) for any auth-gated content flow — each must render an honest, non-misleading state. Tests-green / merged-to-develop is NOT proof. If a prod deploy is owner-gated and not yet fired, say so explicitly, prove on the highest environment reached, and give the exact command (using the REPORTED account/URL) to prove on prod once shipped. Output a copy-pasteable PROOF TABLE: `criterion | account/URL reproduced | code (file:line) | prod evidence (real-browser screenshot/artifact)`.
- Open the proof artifacts (videos / screenshots / curl output / changelog line)
  for the user — show the OUTCOME working, not just "tests pass".
- ROI table (per CLAUDE.md §6).
- Owner-decision items framed as a 4-part brief — Question / Context / Options
  (2-4, each w/ tradeoff) / Recommendation (opinionated, recommended first). Never
  a bare question; never listed as unfinished work.

## Staged agent pipeline (the `eil-*` fleet)

For any non-trivial implement/build/fix, the orchestrator drives a 7-stage CORE
pipeline (0-6), OPTIONALLY preceded by 3 product/design pre-stages (P1-P3) for
customer-facing / UI work. Each stage is its OWN subagent on the model best-suited
to its job (see the Model·effort column), each runs in the shared task worktree from
stage 0. The orchestrator owns the waits and passes each stage's structured return to the next.

| # | Stage | Agent | Model · effort | Output → next |
|---|-------|-------|----------------|---------------|
| 0 | Scaffold | `eil-scaffolder` | **sonnet · medium** (ladder: ⬇haiku·med / ⬆sonnet·high) | worktree + notes doc (goal, acceptance criteria, success rows, gates, principles, full-test cmd, `## State` block) |
| P1 | Product value (OPTIONAL — customer-facing) | `eil-product-value` | **fable · high** (ladder: ⬇sonnet·high / ⬆fable·xhigh→opus·xhigh) | voice-of-customer positioning — Thiel + Munger + Blue Ocean → `## Product value`, sharpens GOAL + acceptance |
| P2 | UX & design (OPTIONAL — UI work) | `eil-ux-designer` | **opus · high** (ladder: ⬇sonnet·high / ⬆opus·xhigh) | premium, low-cognitive-load design + the **Claude design link** → `## UX & design` |
| P3 | Design QA (OPTIONAL — UI work) | `eil-design-qa` | **opus · high** (ladder: ⬇fable·high / ⬆opus·xhigh) | adversarial design critique + edits; FORCES the Claude design link |
| 1 | Plan | `eil-planner` | **fable · xhigh** (TEMP owner-set 2026-07-10, revert→fable·high; ladder: ⬇sonnet·high/fable·high / ⬆opus·xhigh) | plan applying SRP/DRY/IoC/DI/MVC/PubSub/YAGNI, via-negativa first, 2-3 options + falsification, value-ranked (tracer-bullet) ordering |
| 2 | Adversarial plan review + beads | `eil-plan-reviewer` | **fable · xhigh** (TEMP owner-set 2026-07-10, revert→opus·high; ladder: ⬇fable·high / ⬆opus·xhigh) | attacked + edited plan, acceptance-coverage checked, then `bd create` beads |
| 3 | Implement | `eil-implementer` | **opus · high** (ladder: ⬇sonnet·high trivial bead / ⬆opus·xhigh intricate) | beads → code (incl. the falsification test), commit per green bead (pathspec) |
| 4 | Test | `eil-tester` | **sonnet · medium** (ladder: ⬇sonnet·low / ⬆sonnet·high→opus·high) | FULL suite green, verified total count, **change is covered** (new behavior has a real test), no weakened tests |
| 5 | QA (class-of-bugs) | `eil-qa` | **opus · high** (ladder: ⬇opus·medium / ⬆opus·xhigh) | every finding generalized to its CLASS + swept; **loops back to stage 1** for any change needing a design/impl edit (bounded); for UI work also judges visual-fidelity at DESKTOP width |
| 5.5 | Visual QA (MANDATORY for ANY UI change) | `eil-visual-qa` | **opus · high** (ladder: ⬇opus·medium / ⬆opus·xhigh) | builds prod-faithful web export → captures EVERY real route at mobile 390/tablet 768/**desktop 1280+** × AR + EN (Playwright, DPR≥2) → fetches the Claude-design ref via DesignSync `get_file` → side-by-side diff + READS the images itself (depth/spacing/font/alignment) → wires `vr:gate` as the machine gate → BLOCKS merge with `FAIL: <widget> reads <flat/wrong> at <breakpoint>×<locale>` until every surface visibly matches; a FAIL routes back to stage 1 (bounded). SKIP only for pure non-UI work (state the skip). |
| 5.7 | Verify (functional proof — WHEN RUNNABLE) | `eil-verifier` | **sonnet · high** (ladder: ⬇sonnet·medium / ⬆opus·high) | RUNS the deliverable for real → captures **screenshot/video** (browser via Playwright / iOS-sim recording / authed-curl response) proving each acceptance criterion actually WORKS → PASS/FAIL. Any break → **FAIL → loops back to stage 1** ("do another loop if anything is broken"). Saves ALL artifacts under ONE dated folder `docs/recordings/<YYYY-MM-DD>-<slug>/`. SKIP (state it) for pure headless work with no runnable surface. |
| 6 | PR + merge to develop + DEPLOY & prod-verify (deployer) | `eil-merger` | **sonnet · high** (ladder: ⬇sonnet·medium / ⬆opus·high→opus·xhigh) | acceptance proof verified (incl. the eil-visual-qa PROOF TABLE for UI work + the eil-verifier PASS + artifact for runnable work — never merges on tests-green alone) → ALWAYS opens a PR → REBASES onto develop + resolves conflicts → re-runs FULL suite green AFTER the rebase → fast-forward merges to develop → syncs develop→master → (EVERY repo EXCEPT alqosh) runs the FULL CI/CD pipeline to PROD (remote, or local when GH Actions is billing-blocked) → VERIFIES every acceptance criterion on the real prod URL → LOOPS back to stage 1 if any prod check is missing; ends MERGED + DEPLOYED + prod-verified + worktree CLEANED + repo on `develop`. alqosh deploy stays owner-gated (merge to develop only; master+deploy+prod-verify wait for explicit "ship/deploy") |
| 7 | Self-improve (closed loop) | `eil-self-improver` | **opus · high** (ladder: ⬇sonnet·high clear routing / ⬆opus·xhigh ambiguous) | harvests THIS loop's DURABLE learnings (each stage returned `learnings[]`) → durability-filter + DEDUP → routes each to its home (the `/eil` skill · a specific `eil-*` agent · the best-matching OTHER repo skill · memory/beads) → PROPAGATES the pipeline edits to EVERY repo in `~/.claude/eil-targets.json` + `~/.claude`. SKIPS (no-op) when no durable learning. Makes the NEXT run smarter everywhere. |
| 8 | Log telemetry (central CSV) | `eil-logger` | **sonnet · medium** (ladder: ⬇haiku·med pure-append / ⬆sonnet·high) | ALWAYS appends to the CLUSTER's private harness CSV (`ZGTR/eil-harness-<cluster>`) **ONE ROW PER AGENT RUN** — stage · agent · **model** (sonnet/opus/fable) · **effort** · **model_rationale** (why this tier, not cheaper/not pricier) · seconds (`duration_ms`) · tokens (`subagent_tokens`) · outcome — + a final **TOTAL** row (total time/tokens + improvement notes: biggest sink + a MODEL verdict). The orchestrator hands it `State.stage_metrics`. Logs every run (merged/looped/failed/skipped). |

**Optional product + design pre-stages (run BEFORE stage 1).** For customer-facing
or UI/UX work, run these in front of planning — each writes into the plan doc and
feeds the planner; SKIP them for pure backend/infra/internal work (state the skip
in one line):
- **P1 `eil-product-value`** — voice of the customer; positions via Thiel
  (zero-to-one / monopoly-niche / 10×), Munger (inversion + incentives + mental
  models), Blue Ocean (ERRC value innovation). Sharpens the GOAL + acceptance criteria.
- **P2 `eil-ux-designer`** — premium, simple, low-cognitive-load design against named
  UX principles (simplicity/via-negativa, Hick/Miller, hierarchy, recognition-over-
  recall, consistency, affordances+feedback, a11y AA, error-prevention, Fitts,
  aesthetic-usability/premium-polish, performance-as-UX). Imports the repo's
  design-system project via the **`claude_design` MCP (DesignSync)** — `get_project`/
  `list_files`/`get_file` (e.g. amal `62784efb-…`; run `/design-login` if unauthorized)
  — and implements AGAINST it. ENSURES each worked-on widget/section/screen/workflow
  has a Claude Design entry — CREATES it from our palette + 3D buttons/cards (`cards-3d`/
  `Alphazed Buttons`) via DesignSync if missing — then SYNCS + establishes a bidirectional
  CODE-LINK (entry ↔ `file:line`). Produces the **Claude design link** (DesignSync file /
  `frontend-design` mockup / pencil export) PLUS a real shareable artifact; ALWAYS
  reuses Claude Design (NO new widgets unless absolutely net-new → then push it to the
  design-system project + a code link). Also INVOKES **`Skill(frontend-design)`** for a
  distinctiveness/craft lens (web AND mobile: reject templated AI-slop defaults, typography
  personality, ONE signature, copy-as-material, screenshot self-critique) — SCOPED
  subordinate to the locked house style: dominant only on net-new surfaces, never breaking
  a per-repo invariant / reinventing a Claude Design widget.
- **P3 `eil-design-qa`** — adversarial design critique + edits; FORCES the Claude
  design link (blocks until the artifact exists + the design is premium + accessible), and
  applies the same **`frontend-design`** distinctiveness lens as a critique axis (flags
  templated-default / neutral-typography / scattered-boldness / decorative-structure /
  system-side-copy), scoped subordinate to the house style.

The planner (stage 1) consumes P1's `## Product value` + the P2/P3 approved
`## UX & design`. Stage-5 QA RE-ENFORCES the Claude design link at close for UI work.

**Backend-driven SDUI (Alphazed apps — MANDATORY for any NEW section/screen/workflow).**
In any repo with the SDUI / workflow-JSON architecture (Alphazed apps — the BE serves
screen + workflow JSON + section specs; the FE renders them generically), ALL new
user-facing UI is BACKEND-DRIVEN: a new section/screen/workflow ships as an **SDUI
section spec + workflow JSON served from the backend**, with all content/data in typed
**model objects (json/db)** the FE renders from — NEVER a bespoke client-hardcoded
screen/widget/flow, and never copy/options/layout/data inlined in the client. Reuse an
existing SDUI section/widget type before defining a new one (a new type = a BE-registered
spec + its generic FE renderer). eil-ux-designer designs INTO the SDUI system,
eil-planner names the BE screen-key/workflow-JSON contract + model objects, eil-implementer
builds the BE spec + generic FE render, eil-plan-reviewer + eil-qa BLOCK any client-hardcoded
UI where an SDUI/workflow path exists. SKIP only for a repo with NO SDUI architecture (a
static marketing/blog/printables site) — state the skip.

**The loop.** Stages 1→2→3→4→5 run in order; **stage 5 loops back to stage 1**
whenever QA surfaces a change that needs re-design/re-implementation (not just a
local guard). The cycle repeats — re-plan → re-review → re-implement → re-test →
re-QA — until `eil-qa` returns CLEAN (zero new findings of any class, every fixed
class covered by a regression test) AND the full suite is green AND every
acceptance criterion is met — i.e. the stated GOAL is reached. For ANY UI change,
stage **5.5 `eil-visual-qa`** then runs (between QA stage 5 and merge stage 6): it
captures every real production route at 3 breakpoints × 2 locales and READS the
pixels; **a visual-qa FAIL routes BACK to stage 1 (re-plan)**, same bounded
`loop_count ≤ 3` cycle as QA — the work is not done while any surface reads
flat/wrong at any breakpoint (DESKTOP included) or locale. Then, WHEN the deliverable
has a runnable surface, stage **5.7 `eil-verifier`** (cheap, Sonnet 5) RUNS it for real
and captures **screenshot/video proof** (browser / iOS sim / authed-curl) that each
acceptance criterion actually WORKS; **a verifier FAIL — any break: blank, crash,
console-error, 4xx/5xx, wrong behavior — routes BACK to stage 1 (do another loop)**,
same bounded `loop_count ≤ 3`. It's the cheap "green tests can still be a broken render"
catch, distinct from visual-qa's design-fidelity. All its artifacts go under ONE dated
folder `docs/recordings/<YYYY-MM-DD>-<slug>/`. Only when QA is CLEAN AND (for UI)
eil-visual-qa is PASS AND (when runnable) eil-verifier is PASS does stage 6 run. After
the merge (stage 6), stage **7 `eil-self-improver`** ALWAYS runs to close the loop.

**Closed-loop self-improvement (stage 7).** The pipeline LEARNS from running itself.
EVERY stage, before returning, surfaces any DURABLE, generalizable thing it learned
(about the pipeline, a stage, an agent, a reusable codebase convention/gotcha, or a
decision+rationale — NOT task-specific findings) in its `learnings[]` return. The
orchestrator aggregates these into the notes-doc `## Learnings (this loop)` block +
`State.loop_learnings`. After the merge, **`eil-self-improver`** (stage 7) durability-
filters + DEDUPS them, then ROUTES each to its home — the `/eil` skill `## Learnings /
Gotchas`, a specific `eil-*` agent (sharpened in place), the best-matching OTHER repo
skill, or memory (`bd remember` / a bead) — and PROPAGATES the pipeline edits to EVERY
target repo in **`~/.claude/eil-targets.json`** (+ `~/.claude`) via the no-checkout
plumbing recipe (split-on-the-standalone-`## Learnings`-header-line, assert-before-write,
preserve each repo's own tail). So the lesson learned in one repo's run improves `/eil`
+ its agents + the relevant skills/memory in ALL repos for the next run. It SKIPS
(no-op) when the loop produced no durable learning; it is idempotent + capped (≤3/loop)
and only ADDS reversible `develop` commits — it never deploys, never rewrites history,
and never treats its own edits as new learnings.

**Owner visual sign-off (re-skins).** For a re-skin / visual change, before declaring
done the pipeline SURFACES the eil-visual-qa screenshot set (the PROOF TABLE: every
real route × breakpoint × locale) to the OWNER — it does NOT self-certify visual taste.
Tests-green + a passing structural assertion is never a substitute for the owner seeing
the actual rendered surfaces at their real desktop-wide viewport.

**Model names (ladder short forms → exact model, always the LATEST):** `sonnet` = **Sonnet 5** (`claude-sonnet-5`) · `opus` = **Opus 4.8** (`claude-opus-4-8`) · `fable` = **Fable 5** (`claude-fable-5`) · `haiku` = **Haiku 4.5** (`claude-haiku-4-5`). Effort: `medium` < `high` < `xhigh` (ceiling — never `max`).

**Driving it — spawn from each agent's MODEL LADDER (cost control).** Spawn one stage at a time (`Agent` with `agentType:"eil-<stage>"`). Each `eil-*` agent carries a **`## Model ladder`** block (default rung + a cheaper ⬇ rung with a trigger + escalation ⬆ rungs with triggers). **RULES:**
- **Pass BOTH `model` AND `effort` EXPLICITLY at every spawn** — the value from that agent's ladder. Do NOT omit `effort`: an omitted effort inherits the SESSION effort (often `xhigh`), silently over-powering a `medium`/`high` stage and blowing the budget. The ladder default is the source of truth, not the session setting.
- **Every agent can move UP or DOWN its ladder by task difficulty — NO stage is locked to one rung.** Spawn at the DEFAULT rung; go to the ⬇ cheaper rung when its trigger matches (an easy task), or an ⬆ higher rung when the task is harder. Ceiling `xhigh`, never `max`.
- **Every OFF-DEFAULT rung requires a 1-line `model_rationale`** in that stage's `stage_metrics` row (why not the default) — the cost digest audits it. On-default rungs need no justification.
- **Model UNAVAILABLE → spawn the CLOSEST available model, never fail the stage.** If the chosen `model` can't be spawned (quota/region/deprecation/"model not available"), substitute the NEAREST tier and keep the SAME `effort`: opus → the strongest available reasoning model (else sonnet) · sonnet → the mid tier (else fable) · fable → the cheapest capable (fable↔sonnet) · haiku → the fastest available. Record `model_rationale: substituted <chosen>→<used> (unavailable)`. Degrade to the nearest and continue — an unavailable model never blocks or drops a stage.
- **USAGE-LIMIT GUARD — CHECK BEFORE LAUNCHING EVERY AGENT (both windows).** At the TOP of each stage, BEFORE the `Agent` spawn, read current usage. **HOW TO READ IT (there is no single official-% file — use this order):**
  - **PRIMARY — `/usage` (authoritative).** The orchestrator is the MAIN loop, so it can run `/usage` and READ the rendered panel in its own context — that panel shows the OFFICIAL 5-hour + weekly percentages + reset times. This is the source of truth; a spawned SUBagent cannot see it, so the ORCHESTRATOR must do the check (never delegate the read to a subagent).
  - **FALLBACK — `npx ccusage@latest blocks --active --json` (scriptable).** When a scriptable read is needed (headless/cron, or to get the exact reset time for the scheduler): the active block's `endTime` IS the 5-hour RESET time (use it for the scheduled resume), and a token-vs-limit `%` estimate comes from `--token-limit <plan-5h-limit>` (or `ccusage weekly` for the 7-day view). NOTE this is a LOCAL TOKEN estimate, not Anthropic's official %, so treat it as conservative (round UP) and prefer `/usage` when both are available. (`ccusage` is not installed — `npx -y ccusage@latest` fetches it on demand.)
  - **5-hour window ≥ 88%** → do NOT spawn. Invoke **`/eil-pause`** (graceful drain of any in-flight agents + full checkpoint), THEN arm a scheduler (`ScheduleWakeup`, or `CronCreate` for a longer wait) to RESUME the loop at the **5-hour-limit RESET time + 1 minute** (reset time from the `/usage` panel or ccusage's active-block `endTime`). One pause+scheduled-resume for the loop — not per-agent; on resume, re-check usage then continue from the checkpointed stage.
  - **Weekly window ≥ 95%** → do NOT spawn. Invoke **`/eil-pause`** and STOP — **NO scheduler** (the weekly reset is too far out; the owner resumes manually when ready).
  - **Below both thresholds** → spawn normally. Checking at the stage BOUNDARY (not mid-agent) means the loop pauses cleanly and stays fully resumable, never dying part-way through an agent.
Pass the prior stage's structured return forward via the State block (below). Trivial one-file edits may skip the fleet and run inline (judgment).

**Record telemetry PER AGENT as you go (for the stage-8 central log).** For EACH stage you spawn, record into `State.stage_metrics` an entry `{ stage, agent, model, effort, model_rationale, seconds, tokens, outcome }`: the `model`+`effort` you CHOSE at spawn, a 1-line **`model_rationale`** (WHY this tier — WHY NOT a cheaper model AND WHY NOT a pricier one; e.g. "Sonnet 5 high: straightforward implement, no deep reasoning → Opus wasted; below Sonnet risks quality" or "Opus xhigh: novel concurrency design → Sonnet would miss the race"), and — after the `Agent` call returns — its `usage.duration_ms`→seconds + `usage.subagent_tokens` + the stage `outcome`. YOU (the orchestrator) are the only one who sees a subagent's usage + made the model choice, so YOU record both. A looped-back re-run is its OWN entry. At close, hand `State.stage_metrics` + run context (run-slug, repo, goal, tier, outcome, pr_url, develop_sha) to **stage 8 `eil-logger`**, which writes ONE ROW PER AGENT (+ a TOTAL row) to the cluster's private harness CSV (`ZGTR/eil-harness-<cluster>`). ALWAYS runs; never gates the deliverable.

**Model = chosen PER AGENT by how hard ITS task actually is — pick between Sonnet 5 and Opus 4.8; CEILING `xhigh` (MANDATORY).**
Don't apply a blanket tier; each stage's model/effort is set by ASSESSING the difficulty of
THAT stage's real task this run (the table column is the typical case, not a fixed rule).
Two model families are available — **Sonnet 5** (fast + cheap + strong) and **Opus 4.8** (deepest reasoning) — choose from them by difficulty:
- **Sonnet 5 · `high`** (`model:"sonnet", effort:"high"`) — trivial / mechanical / repetitive OR straightforward, well-specified work (scaffold, a tiny merge, a templated edit, a clear-scope implement, most tests). This is the DEFAULT whenever the task is NOT reasoning-hard — Sonnet 5 is capable, so reach for it first to save cost/latency.
- **Opus 4.8 · `high`** (`model:"opus", effort:"high"`) — genuinely reasoning-heavy work (a real design/plan, subtle root-cause diagnosis, adversarial review of a non-trivial diff, a merge conflict against a moved develop).
- **Opus 4.8 · `xhigh`** (`model:"opus", effort:"xhigh"`) — the HARDEST/novel/subtle problems (a hard architecture call, a gnarly regression, a subtle concurrency/data-integrity question, last-line adversarial QA on a risky diff).
- **`xhigh` is the CEILING — NEVER request anything higher (no `effort:"max"`).** When torn between Sonnet 5 and Opus, prefer **Sonnet 5** unless the task has real reasoning DEPTH; don't burn Opus on easy work.
- Each agent self-assesses at spawn (its `**Run at:**` line is the guidance); if a stage discovers MID-RUN that its task is harder than it was spawned for, it FLAGS that so the orchestrator re-spawns it (or just the hard sub-step) on **Opus** (`high`→`xhigh`). Spend the bigger model where the reasoning is hardest; use Sonnet 5 everywhere else.
- ⏳ **TEMPORARY OVERRIDE (owner-set 2026-07-10, revert later): spawn stage 1 `eil-planner` AND stage 2 `eil-plan-reviewer` on `model:"fable", effort:"xhigh"`** (Fable 5) — running both the deepest planning + adversarial-planning reasoning on Fable 5 at max effort for now. **On revert: stage 1 → `model:"fable", effort:"high"`; stage 2 → `model:"opus", effort:"high"`** (their prior defaults). This override wins over the ladder above for those two stages only; all other stages self-select per the ladder.

**State & resume (single source of truth).** The stage-0 notes doc carries a
`## State` block — the ONLY handoff contract: `{ stage, goal, worktree, branch,
full_test_cmd, acceptance[{criterion, proof, met}], beads[{id,status}], loop_count,
open_findings[], goal_reached, stages_active[], stages_skipped[{stage,why}],
test_scope, loop_learnings[{insight,target,why_durable}], stage_metrics[{stage,agent,model,effort,model_rationale,seconds,tokens,outcome}] }`. Every stage READS it first and UPDATES it last. So any stage is
RESUMABLE after a pause/failure (re-read State + `bd ready`, continue) and the
pipeline is IDEMPOTENT — never restart from scratch when State says a stage passed.

**Acceptance gate (product-done, not just tests-green).** Stage 0 records the ask's
user-observable ACCEPTANCE CRITERIA (what the owner can SEE working), not only test
checks. Stage 6 does not merge until each criterion is demonstrably met WITH a proof
artifact (screenshot / curl output / video / changelog line). Order beads
value-first (thinnest end-to-end slice / tracer bullet before polish).

**UI acceptance = ONE ROW PER (real production route × breakpoint × locale).** For any
UI-bearing / re-skin change, the acceptance criteria MUST enumerate the ACTUAL
production routes the owner sees — NOT dev-preview/fixture routes like `/HomePreview`
(those are smoke-only and never count as prod-verified) — at breakpoints **mobile 390 /
tablet 768 / desktop 1280+** (**desktop MANDATORY**), in **AR + EN**. "Verified" for each
row = a screenshot at that (route × breakpoint × locale), DPR≥2, compared to the Claude
design, attached to the close-out PROOF TABLE. A UI acceptance set that omits the desktop
width, omits a locale, or points at a preview route instead of the owner's real route is
INCOMPLETE — it cannot be declared done. (This is enforced by the mandatory `eil-visual-qa`
stage below, which reproduces the OWNER'S exact route + viewport.)

**Functional acceptance for an auth / code / transactional flow = exercise a REAL
ACCEPTED input end-to-end, never the rejection path (hard lesson, auth session 2026-06-23 — these cost three "verified" claims the owner caught).**
- **The error/400 path proves the ENDPOINT exists, NOT that the flow works.** Submitting a junk OTP (`000000`) returns the same `auth_otp_invalid` whether the FE's length/format assumption is right or wrong — so a totally-broken happy path passes every error-path check. Drive a REAL accepted input (a real code, a real login). If you genuinely can't (e.g. you can't read the owner's email), declare the happy path **UNVERIFIED**, say WHY, and give the exact step the owner must run — do NOT call it "verified".
- **Assert the RENDERED copy in the owner's locale (AR), not testID/error-code.** A `Record<code,string>` map hardcoded in English passes every testID/code test while painting English on the Arabic screen. Every user-facing string goes through i18n; ship a regression test that renders under the non-default locale and asserts the localized text shows + the English literal does NOT.
- **Drive the LIVE web build by `data-testid`, never a text-locator.** react-native-web maps `testID`→`data-testid`; a `text=/Continue/` match silently hits the wrong DOM node → a PHANTOM failure that looks like a backend bug (cost 3 needless redeploys chasing it). List `[data-testid]` and target those; type into RNW inputs with real key events; confirm the value took.
- **jest uses the `react-native` NATIVE preset, not react-native-web** — a green jest suite does NOT cover the web DOM build, and rendering a component directly bypasses the real gate path (e.g. `loadInitChain` chain-selection). Add a react-native-web/jsdom faithful test (moduleNameMapper `react-native`→`react-native-web`) for any web-only path, driving the FULL gate, not a hand-mounted widget.
- **Eyeball a screenshot in the ACTUAL locale.** Screenshots caught hardcoded English "Continue"/"Email" and a plain un-designed screen that all green tests missed.
- **FE↔BE contract: confirm the real format by what the USER receives (the email/SMS), not the source on disk** — prod BE can lag its source (here prod sent a 4-digit OTP while source generated 6). Don't hard-code a magic length/format in the FE; derive it or accept a flexible range, and NEVER duplicate the constant across gates un-guarded (it shipped in BOTH the screen and the validator — grep every `\d{N}` when changing one).

**`eil-visual-qa` WORKS — it caught a defect that was unit-green + mobile-perfect (proof, 2026-06-23).** After the OTP screen passed 1551 jest tests AND looked premium on mobile/tablet, eil-visual-qa BLOCKED it: at **desktop 1280** the auth FORM screens rendered full-bleed/stretched to the ~1080 page-column cap instead of a centered ~400px form card. DESKTOP is the viewport that silently breaks — mobile/tablet hide it. Lessons: (a) a form/auth screen caps at a FORM-width card (~400), NOT the page-column cap (~1080) — wrap the body in a web-only centered `maxWidth:400` card (native passthrough) + a regression test asserting the cap on web; (b) NEVER skip eil-visual-qa for a UI change to keep momentum — it's the only stage that READS desktop×AR pixels; BLOCK on FAIL, fix locally, re-capture the failing rows, then merge.
**Parallel subagents need DISJOINT-FILE ownership (worked cleanly, 2026-06-23).** Two concurrent fixes on the same surface merged conflict-free because ownership was split by FILE: one agent owned TEXT/i18n (`AuthErrorBanner` + i18n keys), the other owned DESIGN/STRUCTURE (`OtpVerifyScreen` layout) — each told NOT to touch the other's files, design agent rebasing onto the i18n landing before its code-reconcile. Assign file ownership up front; land the smaller/text branch first, rebase the other onto it.
**Concurrent DEPLOY race + apex host (2026-06-23).** Two sessions deploying the SAME auth-SPA feature near-simultaneously → non-ff push rejection + rename/rename rebase conflict on the bundle, and the LIVE hash ended up being the SIBLING build, not yours — FINE when both built from the same `develop` tip (functionally identical); verify the live bundle is PREMIUM + correct, don't fight to force YOUR exact hash. The apex host (`thealphazed.com`, no-www) **301-redirects to www** — never independently stale; verify against `https://www.thealphazed.com/auth/`. Pre-existing `/en/signup` marketing e2e failures are NOT your auth change — prove byte-isolation (`public/auth/*` only), deploy past via the SAME `SKIP_E2E=1` the prior deploy used, flag the marketing regression separately.

**Net-new CUSTOMER-FACING SCREEN ⇒ P2/P3 design pre-stages + `eil-visual-qa` are MANDATORY, not collapsible.** The Triage "collapse to Standard" cost-saver applies to the plan/review/test stages — it NEVER licenses skipping the design pre-stages for a screen a user will see. Skipping them is exactly how a screen ships plain + untranslated with no Claude Design entry (auth session 2026-06-23). A registered + code-linked Claude Design entry (**mobile + web**, visible as a card, not just a file on disk) is an ACCEPTANCE CRITERION for any net-new user-facing screen — verify with DesignSync `list_files` AND that it indexes as a card.

**Merged-to-`develop` is NOT live — when the owner explicitly says "deploy / verify e2e", the prod SHIP is the deliverable, not a deferrable owner-gate.** Don't close out on a develop merge calling deploy "owner-gated" when the owner asked to ship. Drive the deploy and PROVE it on prod (bundle-hash CHANGED + a real-input live run). Only the irreversible-without-ask slice stays gated: a spend-cap, racing a concurrent deploy, a master push that auto-deploys with no prior ask. Web `/auth` is a pre-built bundle — a develop merge changes NOTHING live until rebuilt+redeployed; confirm via `curl -sSL https://www.thealphazed.com/auth/ | grep index-<hash>` differs, and remember prod can serve from a DIFFERENT host/branch (www vs apex, marketing master ahead of develop).

**Bounded outer loop.** The stage-5→stage-1 re-plan cycle is capped at
`loop_count ≤ 3`. If the 3rd cycle still finds design-level issues, STOP and surface
a 4-part owner decision brief (Question / Context / Options / Recommendation) — the
design space needs an owner call, not another silent loop. (Per-bead 3-attempt cap
and the owner-gate still apply independently.)

**Fan-out (parallel vs serial).** Independent beads (DISJOINT files) → fan out
parallel `eil-implementer` subagents, one worktree each (all off `develop`). Beads touching the SAME
file → ONE serial implementer in one worktree (parallel worktrees on a shared file
collide and produce conflicting branches). "Worktree always" = isolation from OTHER
agents, not one-per-bead when beads share a file.

## Anti-patterns

- Declaring green without reading the proof.
- Asking the user a clarifying/confirmation question instead of deciding with a stated rationale.
- Stopping at the first failing bead instead of driving the rest.
- Looping forever on one stubborn bead (3-attempt cap exists).
- Batching all commits to the end (commit each green bead).
- Auto-triggering an **alphazed-alqosh** deploy without the owner's explicit "ship/deploy" (alqosh is CircleCI-killswitch-gated). For every OTHER target repo, auto-deploy + prod-verify is the DEFAULT close — NOT gating it is correct; withholding it and handing back "run the deploy yourself" is the anti-pattern.
- Closing out a non-alqosh run at develop-merge and calling deploy "owner-gated" — the merger must carry it through develop→master → full CI/CD to prod → prod-verify → loop-if-missing (only alqosh stops at develop).
- Editing inline in the main agent instead of spawning a subagent in its own worktree (beads+subagent+worktree are MANDATORY, every time).
- Running a non-trivial reasoning stage BELOW Opus 4.8 `medium` (e.g. haiku) — only the mechanical scaffold stage drops to sonnet (merge now runs opus·high). Don't under-power plan/QA either: those want `xhigh`.
- Closing out WITHOUT opening a PR and merging to develop — the pipeline always ends with a PR merged to develop (deploy stays owner-gated, merge-to-develop does not).
- Merging to develop without re-running the FULL suite AFTER integrating develop — concurrent develop changes can break a branch that was green alone.
- Blind `--ours`/`--theirs` on a merge conflict instead of resolving at root cause (a conflict in a file you didn't touch = develop moved; integrate its intent).
- Surface-fixing a red test (tweak a literal, add a `sleep`, swallow an error, loosen a tolerance, special-case the one input) instead of understanding the underlying paradigm and fixing the true root cause via the separate test agent.
- Closing out (or handing back) before the stated GOAL is reached — beads-green / suite-green ≠ goal-reached; keep looping until the goal is verifiably met.
- Reasoning from analogy / habit / precedent / conviction instead of the thinking defaults (fallibilism, 80/20, first principles, beginner's mind) — re-derive from fundamentals and try to falsify yourself.
- Integrating develop by MERGING it into the branch (creates merge commits) instead of REBASING the isolated branch onto develop — under concurrent agents, rebase→ff keeps history linear (fall back to merge only for branches with merge commits or shared branches).
- Skipping the bead step and holding the work-list only in your head.
- Closing out with beads green but the FULL suite unrun, or skipping the adversarial PR review.
- Treating a review finding as optional — every real finding gets fixed and re-reviewed before close-out.
- Jumping straight to implementation — skipping the plan (stage 1) + adversarial plan review (stage 2) on non-trivial work.
- Fixing only the immediate bug at stage 5 instead of generalizing to its CLASS and sweeping siblings.
- Not looping QA (stage 5) back to re-planning (stage 1) when a finding needs a design change — patching around it instead.
- Merging on green tests + clean review while an acceptance criterion was never demonstrated (no proof artifact) — product-done ≠ tests-green.
- Declaring a UI change done on tests-green / a structural assertion ("a ledge View exists") while it renders FLAT — structure existing ≠ rendering correctly; eil-visual-qa must READ the pixels and judge depth/spacing/font/alignment.
- Trusting a SUBAGENT's visual/verification claim ("it reads 3D" / "looks good" / "verified") instead of READING the artifact (screenshot/test-output) yourself — sonnet subs were repeatedly WRONG about flat-vs-3D this session; "verified" = the ORCHESTRATOR looked at the artifact and judged.
- Declaring done on a PROXY for the outcome — tests-green, a structural assertion, ONE viewport, or a dev-preview route — instead of the OWNER'S reproduced view at the OWNER'S viewport (desktop included), shown to the owner. (Hit twice: structural-test-green-but-flat; mobile-dev-preview-verified-but-desktop-flat.)
- Claiming prod-verified from ONE viewport/route (a mobile dev-preview like `/HomePreview`) when the owner uses ANOTHER (a desktop-wide REAL route) — reproduce the OWNER'S exact view: real production routes, DESKTOP 1280+ mandatory, AR + EN.
- A green suite that doesn't actually cover the change — new behavior shipped with no test asserting it (the falsification test must be real and pass).
- Looping stage-5→stage-1 without bound — past `loop_count` 3 of design churn, escalate to an owner brief, don't silently re-plan forever.
- Restarting the pipeline from scratch after a pause/failure instead of resuming from the `## State` block + `bd ready`.
- Surfacing an owner gate as a bare question instead of the 4-part decision brief (Question / Context / Options / Recommendation).
- Calling an auth/code/transactional flow "verified" from the REJECTION path (junk code → 400) — that proves the endpoint, not the flow; exercise a real accepted input or declare the happy path UNVERIFIED with why.
- Asserting a screen works by testID/error-code/endpoint-status while its rendered COPY is hardcoded English on an RTL/non-English locale — test the rendered text in the owner's locale; all user-facing strings via i18n.
- Trusting a green jest suite to cover the WEB build — jest renders the native `react-native` tree, not react-native-web; web-only bugs (chain-selection, DOM events, document.title) need a react-native-web/jsdom faithful test driving the full gate.
- Driving a live web SPA with a text-locator (`text=/Continue/`) instead of `data-testid` — it hits the wrong node and manufactures a phantom bug you then chase across redeploys.
- Skipping the P2/P3 design pre-stages + eil-visual-qa for a NET-NEW customer-facing screen because the run "collapsed to Standard" — collapse never applies to design for a screen a user sees; the Claude Design entry (mobile+web, registered+linked) is an acceptance criterion.
- Declaring "deployed & verified e2e" done on a develop merge — web `/auth` serves a pre-built bundle; nothing is live until rebuilt+redeployed and proven by a CHANGED bundle hash + a real-input live run (mind www-vs-apex + marketing-master-ahead-of-develop).
- Hard-coding a magic constant (OTP length, code format) in the FE, or duplicating it across gates (screen + validator) un-guarded — derive/flex it from one source; grep every `\d{N}` when changing one; confirm the real value by what the USER receives, not the source on disk.
- Closing a loop WITHOUT running stage-7 `eil-self-improver` when the run produced a durable learning — the closed loop never closes, the lesson dies in one repo, and the other repos (+ the next run) never get smarter. (It's a no-op when there's nothing durable — so always invoke it; it decides to skip.)
- Closing a run WITHOUT stage-8 `eil-logger` appending the telemetry row to the cluster harness CSV — every run (even trivial/failed/skipped) must be logged with its time + tokens + improvement note, or we can't see where `/eil` is slow/expensive and can't tighten it. Also anti: NOT capturing each stage's `duration_ms`/`subagent_tokens` from the Agent result as you go (the orchestrator is the only one who sees them — a later logger can't recover them).
- Running EVERY stage / the FULL suite regardless of the task — design pre-stages + visual-qa on a pure backend bug, or the whole test suite for a localized leaf fix, is wasted cost. Activate only the stages the task needs + scope tests to the change's blast radius (record `stages_skipped` + `test_scope` with reasons). Inverse anti-pattern: SKIPPING the design stages / a relevant suite to save time when the task DOES touch a user surface or a shared/uncertain blast radius — when in doubt, run it.
- A self-improver that DUPLICATES a learning (no dedup) or splits a skill on the first `## Learnings / Gotchas` string match (it appears inline in rules/tables → truncates the file) — always grep-dedup before write, split on the standalone header LINE (last), and `assert <new> in <result>` before writing.
