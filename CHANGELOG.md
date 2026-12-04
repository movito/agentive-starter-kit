# Changelog

All notable changes to the Agentive Starter Kit will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Fixed

- **Packaged setup door: three fresh-install defects, and the wheel that
  carried none of the door** (KIT-0118; closes issues #144, #145, #146).
  An operator's from-scratch run filed all three against the same
  install:

  - **The planning scaffold wrote prose into the machine-read identity
    record** (#145). `engine-consumer.sh` seeded
    `target_path: ../<target-repo>  # TODO: set the product repo path`
    — and `load_record()` / `_parse_install_record()` have no `#`
    handling, so the TODO hint *became* the recorded target path.
    Recorded values are now bare. When `--target-github` is given
    without `--target-path`, the path is derived as `../<repo>` per the
    documented sibling layout; the operator hint moved to the console,
    on the door's own completion tail (the engine's Step 4 tail is
    unreachable under `--internal-record-only`). An adopt of a
    pre-KIT-0118 tree strips the legacy prose out of its
    `## Target Repository` section rather than copying it into the
    record.
  - **Doctor FAILed projects for declining evaluators** (#146.1). The
    `--without-evaluators` answer was never persisted, while the
    consumer engine copies `.adversarial/` unconditionally — so
    `30-evaluators.sh` and `31-evaluator-cli.sh` FAILed every install
    that took the door up on its own offer. An **answered** offer (flag,
    preset, or interactive prompt) is now recorded as an `evaluators:`
    line in the kit-install region, mirroring `bots:` end to end —
    surgical add on a preserved region, conflicting value is an error,
    never a silent overwrite. Both checks SKIP on `evaluators: no` and
    say how to re-enable. A *non-interactive default* records nothing:
    writing a defaulted "no" would let a plain `agentive adopt` mask the
    checks on a project that never declined anything. An absent line is
    a legacy install and keeps the previous behavior.
  - **The TASK_PREFIX warning was unreachable on fresh installs**
    (#146.2). `20-env-keys.py` returned on the required-key FAIL before
    the prefix block ran — and the seeded `.env.template` ships
    `ANTHROPIC_API_KEY` commented *and* `TASK_PREFIX` empty, so the two
    co-occur on every fresh install. The prefix finding is now collected
    first and folded into the FAIL detail; verdict semantics are
    unchanged and the check still emits exactly one protocol line.

  Both doctor record readers (the packaged driver and the inline
  fallback in `scripts/core/project`) learned `evaluators:` together,
  with a conformance table pinning them to one meaning. The declaration
  reaches the checks as `DOCTOR_EVALUATORS`, so the driver stays the
  record's single reader.

### Removed

- **The three one-release deprecation shims — KIT-ADR-0028 phase 1b**
  (KIT-0092, agentive-kit 0.3.1). Their bodies became thin delegators
  over the package at 0.2.0 with a one-release promise; that release
  has shipped, so the files are gone:

  | Removed | Replacement |
  |---|---|
  | `scripts/core/preflight-check.sh` | `agentive preflight` |
  | `scripts/core/prepare-review-input.sh` | `agentive review-input` |
  | `scripts/core/gh-review-helper.sh` | `agentive review-helper` |

  Same flags, same output contracts, same exit codes — the shims only
  forwarded. Every kit-shipped caller (`.claude/` commands and skills,
  `docs/CROSS-REPO-PATTERN.md`) now invokes the CLI, and the package's
  own `--help` text no longer points at the deleted paths. The three
  entries are dropped from `scripts/.core-manifest.json` and from both
  ship lists in `engine-consumer.sh`, so a repo bootstrapped or synced
  at 0.3.1 neither receives nor chases them. **Downstream projects
  still calling the `.sh` paths must switch to the CLI**
  (`uv tool install agentive-kit`).

  `scripts/core/project` and `scripts/local/new-worktree.sh` are
  untouched — their own deprecation clocks started later and belong to
  phase 3. The parity test matrices that ran every scenario twice
  (bash + python) lose their bash half and now pin the package
  directly: 188 → 94 cases across
  `tests/test_preflight_check.py`, `tests/test_prepare_review_input.py`
  and `tests/test_gh_review_helper.py`, with no scenario coverage lost.

- **dispatch-kit integration retired** (KIT-0077) — the operator no
  longer runs it. `.dispatch/config.yml` is archived to
  `docs/archive/dispatch-config.yml.archived`; `setup-dev.sh` loses its
  `--with-dispatch` gate and both dispatch steps (2.0.0 — a removed
  flag); the `local` extra leaves `pyproject.toml` (dispatch-kit was
  its only member); and the unguarded `dispatch emit` instructions leave
  the `code-reviewer` agent and the `/wrap-up` command.
  What is retired is the kit's **adoption** of dispatch — configuration,
  installer, and agent instructions. **Kept**: the `origin: dispatch-kit`
  provenance headers; the guarded fire-and-forget emits in shipped
  `scripts/core/` and the shipped commands (they still serve
  `movito/dispatch-kit` as a downstream sync consumer, and on any machine
  with the CLI on PATH they genuinely fire); the `.dispatch/` runtime
  entries in `.gitignore` — precisely because those emits still
  regenerate `bus.jsonl`, so it must stay ignored (verified: a preflight
  run recreated it during this task); and every historical record.
- **Two version-pinned docs archived** (KIT-0077):
  `.kit/docs/UPGRADE-0.4.0.md` and `.serena/claude-code/USE-CASES.md`
  moved to `docs/archive/` (the latter as `SERENA-USE-CASES.md`), with
  all six live citers repointed.

### Changed

- **Agent and skill bodies command the `-v2` evaluators, and a test pins
  the names** (KIT-0122). The evaluator library never changes a published
  evaluator in place: a new model ships under a new name and the old one
  is marked deprecated. adversarial-workflow ≤ 1.0.1 runs a deprecated
  evaluator without any warning, so a stale name in a body is a review
  gate on a superseded model. Two of the names the bodies commanded,
  `code-reviewer` and `arch-review`, ran on OpenAI o3, which OpenAI shuts
  down on 2026-12-11.

  - **Swept**: `code-reviewer` → `code-reviewer-v2`,
    `code-reviewer-fast` → `code-reviewer-fast-v2`,
    `arch-review` → `arch-review-v2`,
    `arch-review-fast` → `arch-review-fast-v2`, in `planner` /
    `planner-f5`, `feature-developer` / `feature-developer-f5`,
    `architecture-reviewer`, the `code-review-evaluator` and `bot-triage`
    skills, `agentive review-input`'s next-step output,
    `docs/CROSS-REPO-PATTERN.md`, `REVIEW-PIPELINE.md`,
    `EVALUATOR-LIBRARY-WORKFLOW.md` and the migration playbook.
    `claude-code` and `claude-arch` have no v2 and are unchanged.
  - **The soft "prefer `-v2`" note is now a rule**: never invoke the
    un-suffixed names; if no `-v2` name is installed, stop and surface
    it instead of falling back.
  - **Guard**: `tests/test_evaluator_name_contract.py` declares the
    evaluators the kit commands and fails when an instruction surface
    invokes the predecessor of one (runs in CI). Where evaluators are
    installed it also fails on any name the library marks deprecated,
    and checks that every commanded evaluator is live in the pinned
    install.
  - **Costs**: the `~$0.33` figure for the deep code reviewer was
    measured on o3. `code-reviewer-v2` is marked "not yet measured".
  - **Evaluator library pin `v0.10.0` → `v0.11.0`**
    (`.adversarial/config.yml`, its packaged copy and the pyproject
    mirror). v0.11.0 is the release that ships `code-reviewer-v2` and
    `arch-review-v2`. Existing projects pick them up with
    `agentive install-evaluators --force` after bumping their own pin.
  - Reaches consumer projects with the next agentive-workflow plugin
    release; the Plugin Drift Guard is red until then, by design.

- **`agentive-kit` 0.4.0** (KIT-0118, closes #144). The PyPI wheel was
  published before KIT-ADR-0030 and contains **no door** — no `agentive
  new` / `agentive adopt` — yet reported the same `agentive version` →
  `0.3.1` as main, which has both. That falsified
  `docs/STARTING-A-PROJECT.md`'s "No kit clone is required to create a
  project" for every PyPI install and made bug reports against "0.3.1"
  ambiguous. 0.4.0 ships the door plus the three fixes above (see
  **Fixed**), in one release train.

- **Canon-fix bundle — fail-closed thread counting + stale sync
  references** (KIT-0105 PR 2 of 3; passengers KIT-0112 complete +
  KIT-0103 R1): `/retro`'s reviewThreads count now requests
  `pageInfo { hasNextPage endCursor }` and REFUSES to certify
  completeness past 100 threads (jq `error(…)`, exit 1, actionable
  pagination message) instead of silently under-counting — the same
  rationale that made `reviewThreads` the mandatory truth source over
  REST; both arms falsified live. The class grep
  (`first: N` in `.claude/`) found exactly one site, quoted
  before/after in the PR. The bot-triage skill gains the **seventh
  lying-status face** (KIT-0110: CodeRabbit status `pass — Review
  rate limited` while NO review exists behind a spending cap;
  recovery = raise cap + explicit `@coderabbitai review`). KIT-0103
  R1: the six rostered `.claude/` files still referencing the retired
  copy-sync machinery (`project sync --dry-run` in the upgrader's
  refusal table + Phase 8, `scripts/.core-manifest.json` in the
  wrap-up/setup-preset/new-project builder notes and both
  feature-developer project-context fills) now state the packaged-era
  truth; `project sync-status`/`linearsync` (live Linear commands)
  and accurately-historical lesson text were verified NOT stale and
  left alone. Every touched rostered component got a manual
  `version:` bump (KIT-0111's guard doesn't exist yet). This merge
  opens the drift guard's expected-red window by design — release
  2.1.0 (PR 3) greens it.

- **`project-intake` becomes location-agnostic and ships in the
  plugin — KIT-ADR-0031** (KIT-0105, PR 1 of 3): the intake agent no
  longer claims a kit-checkout home. It verifies the `agentive` CLI up
  front (absence prints the install command — never a dead end), treats
  its own working directory as the candidate prototype folder when no
  path is given, composes the packaged door (`agentive new`) instead of
  `scripts/local/bootstrap`, and reports door gaps to the operator as a
  ready-to-paste task body instead of filing into a `.kit/` tree it may
  not have. The intended flow is now real: open Claude in the Cowork
  output folder and run the intake in place. Every surface that said
  intake runs from a kit checkout is updated (agent body, handoff
  template + packaged twin, `docs/STARTING-A-PROJECT.md`,
  `docs/CROSS-REPO-PATTERN.md` + packaged twin, `/new-project`), the
  KIT-0081 F3 main-branch guard is carried through unchanged and pinned
  by contract-string tests, and a new end-to-end intake acceptance test
  (`TestIntakeAcceptance`) exercises the flow's mechanical spine in CI
  — create → doctor → seeded-path existence (the KIT-0081 F2 class, by
  machine; KIT-ADR-0034's enforcement mechanism). The plugin-side
  roster flip (`ships: true`) and release 2.1.0 land in the
  agentive-skills marketplace (PR 3).

- **The door ships in the package — KIT-ADR-0030** (KIT-0104, PRs
  #129 + #130 + the prose sweep): the setup door is now `agentive new` /
  `agentive adopt` — same flags, same resolution chain (preset home
  anchors to the TARGET's parent in the packaged world), same engines
  running as packaged data, byte-pinned to their kit-tree twins by
  `tests/test_door_data_sync.py`. Project creation no longer requires
  standing in a kit checkout. `scripts/local/bootstrap` is a thin exec
  shim over the packaged door (removal pinned to 0.10.0 — KIT-0107;
  engine consolidation filed as KIT-0108) and keeps exactly one legacy
  branch, `--adopt --design-materials`, until project-intake (KIT-0105)
  succeeds it. Two deliberate retirements ride the shim: **adopt is
  packaged-mode** (content scaffold + record; the legacy copy-adopt
  that rsync'd the toolchain is gone) and **`--no-kit` is rung 0 from
  BOTH verbs** (KIT-ADR-0032: plain repo + check hook, no `.kit/`, no
  record — `new --no-kit` is the KIT-0104 F4 addition; the old
  seeded-record `--no-kit` is gone). The shape × profile matrix has
  exactly one implementation: the package. The prose sweep (KIT-0104
  F5/F6) retires the factory-clone precondition from every live
  surface: `docs/STARTING-A-PROJECT.md` teaches the sibling layout
  instead of the factory model (creation runs from anywhere; the kit
  clone is the kit's development home and the seat of the guided
  flows), README's Quickstart leads with `uv tool install agentive-kit
  && agentive new`, `/new-project` and `/setup-preset` derive their
  interviews from `agentive new --help` (runtime-read — no hardcoded
  flag list, pinned by `tests/agentive_kit/test_door_units.py`), and
  the preset/config-home docs say what the packaged door actually
  does: anchor to the TARGET's parent, `<projects-parent>/
  agentive-config`.
- **The door switches to package-install mode — KIT-ADR-0028 phase 2**
  (KIT-0093, agentive-kit 0.3.0): `bootstrap --new` (both shapes)
  scaffolds CONTENT — `.kit/` skeleton with workflow docs,
  `agent-handoffs.json`, `current-state.json`, `docs/adr/`, a README
  naming the repo's purpose, `.adversarial/config.yml` born on the
  kit's pins, a minimal pre-commit delegating to `agentive validate`,
  and the per-repo check hook — and copies **nothing else**: lifecycle
  scripts come from the `agentive-kit` package (verified on PATH or
  `uv tool install` instructed), agent/skill/command bodies from the
  `agentive-workflow` plugin (registry-verified or install lines
  printed). New `engine-scaffold.sh`; `engine-export.sh` retired (its
  functions enumerated in PR #116's decision table);
  `engine-consumer.sh --packaged` keeps the CLAUDE.md record's one
  writer while shipping no `kit_markers.py` copy. The scaffold
  acceptance test (KIT-0082, landed RED in PR #115) pins the contract:
  zero copies, verify-or-instruct lines, env invariants, reference
  closure, entry flow.
- **`agentive` CLI gains `doctor` and `install-evaluators`**
  (agentive-kit 0.3.0): the packaged doctor driver reads the
  kit-install record in-process (`agentive_kit.markers`) when no
  repo-local `kit_markers.py` exists; doctor checks 30/31/55 print
  world-matched fix commands. `GEMINI_API_KEY` corrected in the
  evaluator installer tail (KIT-0081 F4 — the runtime always read
  `GEMINI_API_KEY`).
- **Entry UX (absorbing KIT-0078/KIT-0087)**: `/new-project` is the
  one user-facing entry; the `create-project` agent folded away (its
  competing `pipx`/per-evaluator install stories died with it — the
  provisioning story has exactly one home, `agentive
  install-evaluators`); `project-intake` writes project context into
  repo-owned CLAUDE.md sections (KIT-ADR-0025) and fills `.env`
  `TASK_PREFIX`; README/STARTING-A-PROJECT/UPDATING-YOUR-PROJECT tell
  the packaged story, including the sanctioned rename/retarget
  procedure (KIT-0081 F6).
- **Preset guard retightened** (KIT-0092 Part B, executed with phase
  2): the never-distributed probe checks the config-home location
  (`agentive-config`) only, not the package name; ALLOWED back to the
  three genuine readers.

- **`agent-handoffs.json` becomes single-writer** (KIT-0086 F1, landed
  inside `agentive_kit.lifecycle` per KIT-0090 F6): lifecycle moves
  write the shared coordination JSON only when the checkout is on
  `main`; feature-branch (and undeterminable-branch) moves now produce
  zero diff in it, ending the KIT-0084 / PR #105 squash-merge conflict
  class. The task's own `HANDOFF-*.md` files are still rewritten on
  every branch. The stale-path drift WARN (KIT-0086 F2) follows as a
  doctor check in the doctor-migration PR.

- **`.kit/context/` is legible again** (KIT-0077): the 100 handoffs,
  review starters, and session records belonging to tasks in a terminal
  folder moved to `.kit/context/archive/`. The flat listing is now live
  coordination only (`agent-handoffs.json`, `patterns.yml`,
  `current-state.json`, `REVIEW-INSIGHTS.md`, the in-flight task's
  handoff). Pure `git mv` — no history lost. Both consumer copy paths
  learned to drop the new directory: `engine-export.sh` gained an
  explicit `rm -rf` (its `.kit/context/` scrubs are `-maxdepth 1`) and
  `engine-materials.sh` an `--exclude='context/archive/'` (its task-ID
  pattern is anchored at depth 1). A guard test now covers each path.

### Added

- **Review pipeline, Tier 2 — read-only reviewer delegation**
  (KIT-0116 Phase 2). **KIT-ADR-0036** codifies the carve-out to the
  no-Task-delegation rule: reviewer agents whose declared toolset is
  read-only may be spawned as background subagents via the Agent tool;
  every retained tool is ruled in the ADR, and **Bash is removed from
  `code-reviewer`** (FR-6 default remedy — the diff scope arrives in
  the spawn prompt, findings return as the final message, the caller
  persists). New **`architecture-reviewer`** agent (implementation-
  level ADR/pattern/boundary review, read-only from birth, runs on the
  `architecture` flag). fd bodies gain the Tier-2 spawn contract in
  Phase 5b; planner/fd footgun text now cites the ADR instead of an
  absolute. The Phase-1 drift checks armed mechanically on the ADR's
  existence and pass. Surfaces bumped: feature-developer 2.8.0 / -f5
  1.8.0, planner 2.3.0 / -f5 1.3.0, code-reviewer 2.0.0,
  security-reviewer 1.4.0, document-reviewer 1.4.0,
  architecture-reviewer 1.0.0 (new — needs plugin rostering at the
  arc-end release).

- **Review pipeline, Tier 1 + flag system** (KIT-0116 Phase 1, closes
  the KIT-ADR-0035 Decision #3 obligation's first rung). New
  `.kit/context/workflows/REVIEW-PIPELINE.md` is the single value
  authority for the review ladder: the harness-native `/code-review`
  skill becomes a default-on pre-PR gate in the feature-developer
  workflow (new Phase 5b, fix-or-defer triage, persisted
  `<TASK-ID>-review-pass.md` record), `/security-review` runs when the
  new planner-declared `**Review Flags**:` field says so, and the
  `/preflight` command grows Gate 8 ("review pass done" —
  session-checked; CLI mechanization filed as KIT-0120). The tier
  heuristics encode three measured axes, including KIT-0118's
  argv/input-validation seam finding. Drift pinned by
  `tests/test_review_pipeline_contracts.py` (red-first), with
  Phase-2 checks (KIT-ADR-0036 citations, reviewer Bash-absence)
  arming mechanically when the ADR lands. Surfaces bumped:
  feature-developer 2.7.0 / -f5 1.7.0, planner 2.2.0 / -f5 1.2.0,
  preflight command 1.6.0, commit-push-pr command 1.2.0,
  TASK-STARTER-TEMPLATE 2.2.0.

- **`scripts/local/plugin_resync.py` — the release resync tool**
  (KIT-0110 R1): codifies the method three releases ran as hand-rolled
  `/tmp` tooling. Work-list from roster hashes (never `git diff`,
  KIT-0099); three-way merge per drifted component (base = the kit
  file's historical content matching the rostered `kit_sha256`, found
  by history-walk + hash-match; theirs = kit working tree; ours = the
  published plugin body) so the KIT-ADR-0025 generalization is never
  flattened by a copy; conflicts surfaced as `<body>.conflict` beside
  an untouched published body, never auto-resolved; base-not-found
  fails loud naming the component, with nothing written. Maintains the
  roster's hash columns: `kit_sha256`/`kit_version` refreshed on clean
  merges, and the new `plugin_sha256` column (hash of each shipped
  body) written for every shipped component — the input for the
  marketplace-side CI check that closes the drift guard's blind half
  (KIT-0109 retro: a bump-hashes-forget-bodies release previously went
  green with stale content published). `--dry-run` emits the work-list
  only; `--hashes-only` refreshes the column without touching bodies.
  Reuses the drift guard's roster parser so tool and guard cannot
  disagree about the schema. The guard's header now states the
  division of verification (kit ↔ roster here; published bodies
  marketplace-side), and its PyYAML error message points at the kit's
  `.venv`.
- **Markdown lint owned locally — KIT-0094** (passenger on the
  KIT-0104 prose-sweep PR): `.markdownlint-cli2.jsonc` runs the same
  tool CodeRabbit runs, scoped to live markdown (historical records,
  task specs, test fixtures, and byte-pinned packaged twins excluded
  — the `.coderabbitignore` precedent), with the rule decisions
  recorded once in the config (MD013/MD033/MD036/MD041/MD060 off,
  MD029 `one_or_ordered` — the KIT-0092 diff-hunk numbering
  false-positive class is decided here, not per-thread). A tree-wide
  pre-commit gate (`pass_filenames: false` — CLI paths would extend
  the config globs and bypass its ignores) fails a violation locally
  before it can become a bot thread; falsified once by design. One
  class sweep brought the ~1,150 pre-existing violations across 95
  in-scope files to zero.
- **`agentive-kit` package skeleton — KIT-ADR-0028 phase 1, PR 1**
  (KIT-0090): `packages/agentive-kit/` with `src/agentive_kit/`
  modules `gitio` (single home for git invocations; KIT-0080's
  portable resolvers with failure-path tests), `lifecycle` (task
  moves + validation + coordination-metadata sync; `start`/`complete`/
  `block` are CLI shorthands over it), `root`
  (CWD-walk project discovery: nearest ancestor with `.kit/` +
  `CLAUDE.md`, loud refusal outside a kit repo), typed boundary models,
  and an `agentive` console entry (name verified collision-free on
  PyPI). `./scripts/core/project` delegates its lifecycle commands to
  the package (installed copy first, in-repo source as the dogfood
  fallback) and keeps its remaining commands package-free until their
  extraction PRs. Per-module tests replace the migrated monolith
  sections (KIT-0089 F3 direction).

- **Doctor migrated into `agentive-kit`** (KIT-0090 PR 2): the driver,
  kit-install record reader, config-home resolution and preset
  comparison now live in `agentive_kit.doctor`; `./scripts/core/project
  doctor` delegates (same fallback chain as the lifecycle commands).
  Per-check decision recorded: all checks remain executable files run
  by the driver — the executable contract is the tested public seam —
  and the check set also ships as package data for post-phase-2
  installs (repo-local `doctor.d` wins whenever present). New check
  `35-handoffs-paths.py` (KIT-0086 F2): WARNs on stale task paths in
  `agent-handoffs.json` without reintroducing a second writer.
  Workflow docs updated to the single-writer rule (KIT-0086 F3).

- **Evaluator provisioning migrated into `agentive-kit`** (KIT-0090
  PR 3): `agentive_kit.evaluators` carries the library installer, the
  CLI ensure step and both pin readers; `install-evaluators` delegates
  with the inline package-less fallback. KIT-0079 closes by reference:
  the library pin now reads `.adversarial/config.yml`
  (`evaluator_library_version`, canonical) first with pyproject as
  fallback mirror — planning-shape repos resolve it without a
  pyproject — and the interim `test_library_pin_mirrors_agree` drift
  test is deleted. Scope note: the bash surfaces (preflight,
  review-input, worktree lib) are deliberately deferred to their own
  PR — raised as a sequencing decision, not silently merged.

- **agentive-kit publish + dogfood** (KIT-0090 PR 4):
  tag-triggered PyPI publish workflow (`agentive-kit-v*` → build from
  `packages/agentive-kit/`, wheel smoke test, trusted publishing —
  configure the PyPI trusted publisher before the first tag). README
  Requirements gains the install/upgrade row. `project setup` now
  dev-installs the in-repo package (kit checkout only; CI deliberately
  keeps testing the package-less fallback path — recorded decision),
  and the script's help carries the one-release-cycle shim deprecation
  note (F5).

- Builder-only commands (`/new-project`, `/setup-preset`, `/wrap-up`)
  now declare `distribution: builder-only` in frontmatter with a note
  that their absence from `scripts/.core-manifest.json` is intended
  (KIT-0077 F5) — closing the taxonomy question the dedup analysis
  raised.

## [0.9.0] - 2026-07-28

The ADR-0027 release: the kit's historical setup entrances became ONE
door with shapes, profiles, operator presets, and a doctor — and every
compatibility shim that transition created is now gone (the
shims-with-filed-removal rule, enforced). Also in this release: the
factory front door for new projects, per-worktree venvs, and the truth
sweep + doc curation that grounded the docs in the tree.

### Removed

- **The 0.9.0 removal set — every deprecation window closes**
  (KIT-0076, executing KIT-0047 + KIT-0054 + KIT-0059; core scripts
  4.0.0 — removing a core script is a breaking change to the sync
  surface):
  - `scripts/core/verify-setup.sh` (a deprecation shim over
    `./scripts/core/project doctor` since KIT-0046) is deleted.
  - The three entrance shims (`scripts/local/bootstrap-consumer.sh`,
    `scripts/local/bootstrap.sh`, `scripts/optional/create-project.sh`)
    and the door's `--legacy-shim` fidelity channel are deleted:
    `scripts/local/bootstrap` is the only entrance, and every run gets
    the record-conflict check, offers, record augmentation, and doctor
    tail. Characterization suites re-pinned on the door's own flags.
  - The `.kit/skills/` read-both symlinks are deleted:
    `.claude/skills/` is the only skills home; the manifest's
    `kit_builder` tier retargets to it.
  - The legacy `~/.config/agentive-kit/preset` notice (door + doctor)
    retires — the path was never read after KIT-0058; runtime code no
    longer reads or surfaces it.
- **Downstream migration note**: consumers get the retired surfaces
  deletion-pruned on their next `project sync` (the downstream pass
  runs the sync per repo). Frozen pre-KIT-0053 `create-project.sh`
  copies inside consumer checkouts keep working — they are full
  implementations, not shims.

### Added

- **`project doctor`** (KIT-0046, KIT-ADR-0027 P4; core scripts
  3.2.0): pluggable `doctor.d/` health checks behind one driver — the
  4-field `DOCTOR:check:VERDICT:detail` contract, exit contract
  0 ok / 1 fail / 2 warn-only / 3 driver error; `verify-setup.sh`
  became its deprecation shim (removal filed then, executed above).
- **Planning-repo shape + shape-scoped sync** (KIT-0048, KIT-0049,
  KIT-ADR-0027 P2): `--shape planning` installs coordination without
  toolchain (no venv — verified on system Python), and `project sync`
  gained a manifest-intersection allowlist so planning repos sync
  safely (updates-not-additions, deletion pruning, schema refusals).
- **Factory front door** (KIT-0067, KIT-0066): the `/new-project`
  skill + `docs/STARTING-A-PROJECT.md` route every new-project path
  through one interview; the `project-intake` agent graduates a
  prototype + handoff brief (`.kit/templates/
  PROTOTYPE-HANDOFF-TEMPLATE.md`) into the split planning/code pair.
- **Real per-worktree venvs** (KIT-0071): `new-worktree.sh` provisions
  a real virtualenv per worktree (the `.venv` symlink destruction
  vector is closed — `project setup` refuses symlinked venvs), plus
  the `55-worktree-provisioning.sh` doctor check.

- **Visible config home + `/setup-preset`** (KIT-0058, ADR-0027 P7
  amendment; core scripts 3.5.0):
  - The operator config moved from the invisible
    `~/.config/agentive-kit/` to a **visible sibling of the kit
    checkout** — `<kit-parent>/agentive-config/` — resolved
    worktree-safely via `--git-common-dir`. `AGENTIVE_KIT_CONFIG_DIR`
    is the only override (never a search chain); the loaded preset
    path is named in door output.
  - First-use guardrail seeding (orchestrate step, idempotent, never
    overwrites, never creates the folder): `.gitignore` (`env.source`,
    `*.env`) + README.
  - New doctor check `doctor.d/90-config-home.sh`: private-remote
    assertion via `gh repo view` (WARN on public or gh failure),
    tracked `env.source` = FAIL, no git/no remote = PASS.
  - The legacy `~/.config/agentive-kit/preset` is **never read** — a
    one-line notice names it (door + doctor); notice retires at 0.9.0
    with the KIT-0059 removal set.
  - `/setup-preset` (`.claude/commands/setup-preset.md`):
    conversational preset builder that derives its interview from
    `bootstrap --help` at runtime (no hardcoded question list),
    refuses pasted secrets (path references only), and validates
    written keys against the door's accepted set.

- **Degraded modes + operator presets** (KIT-0056, KIT-ADR-0027
  P5+P7; core scripts 3.4.0):
  - *The floor (P5)*: a `bots:` declaration in the CLAUDE.md
    kit-install region (`bots: none` | subsets of `coderabbit
    bugbot`; door flag `--bots`, engine-written, `_doctor_install`
    family-read) makes preflight Gates 2/3 report honest
    `SKIP:declared absent in kit-install` instead of false FAILs for
    bot-less adopters. Absent line = both bots expected — zero
    migration. Invalid declarations fail closed (gates run) with a
    NOTICE; doctor FAILs a malformed `bots:` line
    (`DOCTOR:bots-record:FAIL`). Single-key degraded evaluation is
    documented in the code-review-evaluator skill — the review record
    names its mode; Gate 5 unchanged.
  - *The ceiling (P7)*: the operator preset
    `~/.config/agentive-kit/preset` (flat `key: value`; keys: shape,
    profile, bots, evaluators, venv, target-path, target-github,
    env-source) fills the KIT-0053 `resolve` stub — resolution stays
    CLI > preset > kit defaults > prompt, one resolver. Unknown keys
    WARN and skip; malformed/duplicate lines fail loud naming the
    line; `--no-preset` bypasses; on `--adopt`, an existing
    kit-install record beats the preset. `env-source:` copies an
    operator-owned .env template to `--new` targets at mode 0600 —
    never printed, never staged. `project doctor --against-preset`
    reports record↔preset divergence as INFO-only `PRESET:` lines.
    The preset is never distributed; shipped example:
    `docs/preset.example`.

- **The one setup door** (KIT-0053, KIT-ADR-0027 P3):
  `scripts/local/bootstrap` is the single kit-side entrance —
  `--new`/`--adopt` × `--shape single|planning` × `--profile
  python|none`. The door owns the shape×profile legality matrix
  (planning→none forced; illegal combos exit 2 naming the legal
  pairs), resolves answers through a documented chain (CLI → preset
  layer stub [P7 seam] → kit defaults → interactive prompt; every
  prompt has a flag, so non-TTY runs never hang), offers evaluator
  install and venv setup, and finishes every door-native install with
  a `project doctor` report (verdict reported, never encoded — exit
  contract 0 install-ok / 1 install-failed / 2 usage). The legacy
  shims and the design-materials exec path skip the doctor tail
  (byte-fidelity / interactive-exec constraints, documented in the
  door header).
- The three historical entrances (`bootstrap-consumer.sh`,
  `bootstrap.sh`, `create-project.sh`) are now frozen-surface shims
  that exec the door; their implementations moved behind it as
  `engine-consumer.sh`, `engine-materials.sh`, `engine-export.sh`.
  Historical flag forms stay byte-identical (characterization-pinned).
  Shim removal is filed as KIT-0054, pinned to 0.9.0.
- **Language profiles — the check hook separates kit from toolchain**
  (KIT-0050, KIT-ADR-0027 P1; core scripts 3.3.0):
  - `ci-check.sh` becomes a thin dispatcher: when the project-owned
    hook `scripts/local/checks.sh` exists it runs `--mode ci` and
    passes the exit code through; hook-absent behavior is byte-identical
    to before (characterization-pinned). A present-but-broken hook
    (not executable, directory, broken symlink) errors loudly instead
    of silently falling back.
  - Hook micro-contract (a paragraph, never a schema): `--mode
    ci|local`, exit 0/1 only, stdout diagnostics, repo-root invocation,
    no other environment guarantees.
  - `bootstrap-consumer.sh --profile python|none`: `python` (single
    default) seeds the kit's own gauntlet — moved, not rewritten,
    including the KIT-0035 Black-drift warning; `none` (forced for the
    planning shape) seeds a loud no-op. The hook is consumer-owned
    after seeding: re-bootstrap preserves it and it rides no sync tier.
  - The CLAUDE.md `kit-install` region gains a `profile:` line;
    `_doctor_install()` reads shape+profile with back-compat defaults
    (absent → `python` for single, `none` for planning) and fails loud
    on malformed values or the illegal planning+python combination.
  - Doctor toolchain checks (venv skew, Black pin) are profile-scoped
    via `# profiles: python` headers — the KIT-0048 declaration
    mechanism generalized; they SKIP by declaration under `none`.
  - The kit's own CLAUDE.md Project Rules section is wrapped in a
    `KIT-LOCAL: project-rules` region (content unchanged); bootstrap
    seeds consumers' Project Rules per profile from that single source.

### Changed

- **Truth sweep + doc curation** (KIT-0069, KIT-0073): the pre-0.9.0
  cruft audit's prose findings fixed and verified tree-grounded
  (complete-coverage verification, residuals fixed same-day); a
  33-document curation pass (trims, merges, archives) cut the README
  from ~580 to 96 lines.
- **Whole-repo aider purge + Python ceiling lift** (KIT-0065; core
  scripts 3.7.0). Aider is retired everywhere; the four dead
  `.adversarial/scripts/*.sh` wrappers (evaluate_plan,
  proofread_content, review_implementation, validate_tests) are
  deleted — the evaluation path is the `adversarial` CLI +
  `scripts/core/prepare-review-input.sh`. Verified `adversarial init`
  (1.0.x) does not re-provision them. The Python `requires-python`
  ceiling `<3.13` — justified only by the retired dependency — is
  lifted after the full suite and dev stack passed on 3.14
  (`>=3.10` now; CI matrix runs 3.10/3.12/3.14). `project setup`
  drops the uv-based 3.12-venv workaround and its detection helpers;
  agent/template docs point at the current
  `<input-name>--<evaluator>.md` log naming and the
  `echo y | ADVERSARIAL_UNATTENDED=1` unattended invocation.

- **Canonical homes + the prune** (KIT-0057, KIT-ADR-0027 P6 — the
  arc's final task):
  - ONE skills home: the three builder skills (code-review-evaluator,
    review-handoff, self-review) moved from `.kit/skills/` into
    `.claude/skills/`; `.kit/skills/<name>` survives one release as
    read-both symlinks, removed in 0.9.0 (KIT-0059). Plugin copy
    refresh filed (KIT-0060).
  - Kit identity: `pyproject.toml` is `agentive-starter-kit`; the
    export engine now resets a `--new` target's name to the
    placeholder + TODO itself (characterized — targets never inherit
    the kit's name).
  - Seam-guards from KIT-0056's retro: baked planning-manifest
    `core_version` == `scripts/core/VERSION` (proven to fire on
    desync), and a cross-reader bots-declaration conformance harness
    (one fixture table through door/project/preflight, incl.
    duplicate-key first-wins).
  - Docs converge on the canonical map (CLAUDE.md/README trees,
    DISTRIBUTION-ARCHITECTURE canonical-homes table).

### Fixed

- **Functional repairs from the pre-0.9.0 cruft audit** (KIT-0068;
  core scripts 3.6.0). Behavior-broken surfaces only — the audit's
  prose findings are KIT-0069's, aider residue KIT-0065's:
  - `project linearsync`, `project create-agent`, and `project
    reconfigure`'s identity rewrite now target the real v0.4.0+ paths
    (`scripts/optional/…`, `scripts/core/logging_config.py`) with
    friendly errors naming the missing file on consumer checkouts
    (A00/A01/A02/A11). The reconfigure test fixture that modeled the
    pre-v0.4.0 layout — and masked the breakage for months — now
    models the real tree, and a fixture-path guard test pins every
    modeled path to the actual repo.
  - Linear sync: the root `.env` resolves again from
    `scripts/optional/` (A15), and any `[A-Z]{2,6}-NNNN` task id is
    accepted — the hardcoded `TASK-|ASK-` patterns rejected every
    live KIT-* task (A14).
  - `engine-materials.sh` no longer ships `scripts/local/`, kit-only
    tests, the kit's planning corpus (prefix-agnostic task/context
    excludes), or `.kit/adversarial/` into consumers, names its drops
    in output, and gained a `--scaffold-only` test seam with an
    export-content test (A12/A13).
  - `.adversarial/config.yml` regenerated from the template and
    verified against the installed CLI 1.0.1; unread keys
    (`auto_run`, `git_integration`, `save_artifacts`) deleted from
    config + template (A67). Self-referential
    `.adversarial/evaluators/evaluators` symlink removed and
    `new-worktree.sh` now refuses to link over an existing
    destination — the creation vector (A69).
  - Toolchain agreement: pre-commit Black rev matches the pyproject
    pin with a consistency test (A84); ruff is now enforced
    (ci-check.sh step 4/7 + CI lint step; 24 mechanical violations
    fixed) instead of declared-but-never-run (A88); ci-check.sh's
    flake8 args byte-match CI's, also test-pinned (A91).
  - `project version` reads `scripts/core/VERSION` (was a hardcoded
    v1.1.0, six minor releases stale — A04); the evaluator-library
    pin read fails loud naming pyproject.toml instead of silently
    installing v0.5.3, with a Python 3.10 tomli/regex fallback (A08);
    `main()` prefers `.venv` and the recovery hint says
    `./scripts/core/project setup` (A10); `scripts/core/__init__.py`
    docstring describes the actual package (A05).

- `create-project.sh`'s derived-prefix fallback crashed on macOS
  (BSD `tr` read the leading dash of its delete-set as an option) —
  every flagless export died. Found by the KIT-0053 characterization
  net.

## [0.8.0] - 2026-07-14

The kit-stabilization release: seven hardening tasks (KIT-0034 →
KIT-0044), the worktree session topology, and a clean board — downstream
project upgrades were deliberately deferred to the next phase.

### Added

- **Preflight completion gates hardened across three passes** (KIT-0034,
  KIT-0042, KIT-0043):
  - Gate 2 (CodeRabbit) gains a fallback — commit-status pass + latest
    review APPROVED + zero unresolved threads — ending the SHA-exact
    false negatives that hit three consecutive tasks. (Verified surfaces:
    CodeRabbit = commit statuses, BugBot = check-runs.)
  - Gate 1 distinguishes PENDING from FAIL: unregistered runs and
    non-terminal unknown statuses are PENDING, an at-cap run list is
    PENDING (never PASS, `CI_RUN_LIMIT` knob), and a completed
    non-success run still FAILs.
  - Gates 5/6 support multi-task bundle PRs via the lead-task +
    pointer-files convention; FAIL messages name the convention (and the
    multi-PR-task case), and zero-byte pointer files no longer satisfy
    the gates (`-type f -size +0c`). Gate 7 prefix boundary fixed
    (`KIT-0004` can no longer match `KIT-0040-*`).
- **`upgrader` agent** (KIT-0032) — automates the ongoing plugin-upgrade
  runbook (`docs/PLUGIN-UPGRADE-GUIDE.md`): pin bumps, manifest sync,
  local `model:` pin refresh, Provenance restamp.
- **Worktree-based implementation sessions** (KIT-0044, piloted in
  KIT-0043): `scripts/local/new-worktree.sh` creates a fully-provisioned
  per-task worktree from fresh `origin/main` (enumerated artifact list:
  `.venv`, `.env`, `.adversarial/evaluators/`); un-skippable LAUNCH block
  in the task-starter template; `WORKTREE-WORKFLOW.md` documents
  topology, the pre-commit `GIT_DIR` contract with its `core.bare`
  canary, closeout, and lifecycle; the bare-hub layout is evaluated and
  declined with recorded revisit triggers. Eliminates the
  shared-clone/wrong-branch hazard class.
- **Suite-wide `GIT_*` test isolation** (`tests/conftest.py`) — after a
  pre-commit-in-worktree subprocess leak flipped `core.bare` on the real
  repo, all tests now run under a cleaned git environment; validated by
  a hostile-`GIT_DIR` canary run.
- **Fable-5 agent variants** — `feature-developer-f5` and `planner-f5`
  (PRs #66, #68), plus semver `version:` frontmatter and refreshed model
  pins across all agents (#61) and a distribution-architecture overview
  (`docs/DISTRIBUTION-ARCHITECTURE.md`, #62).
- **Workflow codification** (KIT-0037/38/39, KIT-0034):
  `STACKED-PR-WORKFLOW.md` (retarget-after-squash-merge recipe, the
  base-retarget-doesn't-trigger-CI gotcha), `TEMP-THEN-COMMIT-PATTERN.md`
  (atomic multi-file script mutations), and self-review checklist items
  8–10 (wrapper exit-code convention, scoped staging, verify shipped
  hints against installed tools).

- **Stub-`gh` regression harness for `preflight-check.sh`**
  (`tests/test_preflight_check.py`, KIT-0040 F1) — runs the real script
  against canned `gh` payloads via a fake `gh` on PATH, covering the
  KIT-0034 8-state verification matrix (Gate 2 status/check-run fallback,
  fail-closed paths, Gate 1 PENDING vs FAIL precedence) in CI. The script
  itself stays shell + gh; the stub pattern is reusable for other
  shell+gh scripts.
- **Task moves now sync coordination metadata** (KIT-0040 F2) —
  `./scripts/core/project move|start|complete|block` rewrites the moved
  task's numbered-folder path in `.kit/context/agent-handoffs.json` and
  the task's `HANDOFF-*.md` files, so status moves no longer strand stale
  paths for CodeRabbit to flag. Re-running a move for a task already in
  place doubles as a metadata repair.

- **Pull-based consumer sync — one engine, two callers** (KIT-0036,
  KIT-ADR-0026). Core scripts sync (Channel B) gains a consumer-initiated
  pull path alongside the existing push Action.
  - New `scripts/core/sync_from_manifest.py` — a single, tested Python engine
    (`sync(source, target, options) -> SyncReport`; thin argparse CLI) that
    both the push Action and the new pull command invoke, so the two cannot
    drift. Two-pass temp-then-commit apply (safe self-update, exec-bit
    preserving), engine-computed `partial_sync` completeness, a frozen
    exit-code contract (0 clean/applied · 1 drift/warnings · 2 usage · 3
    manifest · 4 I/O), and path-traversal / destructive-misuse guards.
  - New `./scripts/core/project sync` subcommand — pull core files on demand:
    `--dry-run`, `--ref <tag>`, `--source <dir>`, `--tier`, `--only`,
    `--no-branch`. Fetch resolves `--source` dir → `gh api` tarball → shallow
    clone. Defaults to a `chore/core-sync-<version>` branch; nothing is pushed
    or merged — the consumer reviews a plain diff.
  - `workflow_dispatch` on `sync-core-scripts.yml` with an optional `repo`
    input (guarded by a `validate-dispatch` job) for on-demand pushes.
- **Portable downstream agents via KIT-LOCAL markers** (KIT-0033) — resolves
  the four PR #57 bot threads on under-scaffolded consumer bootstrap.
  - `planner.md` and `feature-developer.md` wrap their consumer-customizable
    sections (Project Context, and Stack Notes for feature-developer) in
    stable `<!-- BEGIN/END KIT-LOCAL: <region> -->` markers. ASK's own filled
    content is unchanged — only the markers and a short mechanism note are
    added.
  - New `scripts/local/kit_markers.py` (stdlib-only) merges marker regions:
    fresh bootstrap seeds them with consumer-neutral placeholders (no kit
    identity); re-bootstrap preserves the consumer's filled regions
    byte-for-byte while refreshing agent structure *outside* the markers.
    Without markers the only safe rsync mode is `--ignore-existing`, which
    leaves consumers stuck on whatever agent version they first bootstrapped.
  - `bootstrap-consumer.sh` provisions a working `.kit/` skeleton
    (`tasks/1-backlog … 7-blocked`, `context/`,
    `templates/TASK-STARTER-TEMPLATE.md`) so the shipped V2 planner +
    feature-developer workflows run on day one, and marker-merges the two
    agents instead of rsyncing them blindly.
  - New `--no-kit` opt-out flag: skips the `.kit/` scaffold and drops
    `planner.md` / `feature-developer.md`, with a one-line summary of what
    was skipped.
  - `tests/test_kit_markers.py` covers the merge logic, including the
    re-bootstrap byte-preservation guarantee.

- **KIT-0033 backlog task** (`.kit/tasks/1-backlog/`) — portable agents
  downstream: marker-based Project Context / Stack Notes overwrite,
  `.kit/` skeleton scaffolding during bootstrap, F3 opt-out, and
  re-bootstrap refresh that survives both consumer customization regions.
  Captures the deferred work that surfaced via PR #57 bot review.
- **`bootstrap-consumer.sh --no-kit` now prunes pre-existing kit agents**
  on re-run (#68), `feature-developer-f5` wired into
  `KIT_AGENTS`/`AGENT_EXCLUDES` (#66), and a marker-membership test
  guards the whole class mechanically (KIT-0034).
- **Worktree provisioning symlinks gitignored** so `git worktree remove`
  works cleanly after a session (KIT-0044).

### Changed

- **`ci-check.sh` warns on venv Black version drift** against the
  `pyproject.toml` pin (KIT-0035) — stale-venv phantom failures now read
  as environment issues; warn-only, the format gate is unchanged.
- **Evaluator trio runs before PR open for doc-dominated tasks**
  (KIT-0035, adopted into the code-review-evaluator skill and both
  feature-developer agents) — validated twice with zero-noise first bot
  rounds.
- **`prepare-review-input.sh` 1.5.1** — non-TTY large-input evaluator
  runs use the verified `echo y |` confirm pattern; the previously
  advertised `ADVERSARIAL_UNATTENDED` flag never existed in the installed
  library (KIT-0035 → KIT-0044).
- **`docs/PLUGIN-UPGRADE-GUIDE.md` detection greps hardened** and
  `.claude/agents/upgrader.md` re-synced in lockstep (KIT-0035).
- **`sync-core-scripts.yml` push trigger parked** — `CROSS_REPO_TOKEN`
  was never provisioned (22/22 failed runs since 2026-03-09);
  dispatch-only until KIT-0045 re-enables it deliberately, with the
  re-enable checklist embedded in the workflow file. Matrix `fail-fast`
  disabled so one leg can't mask the others.
- **Dependency floors refreshed** (dependabot #46–#50, #55):
  `pytest>=9.1.1`, `pytest-asyncio>=1.3.0`, `ruff>=0.15.21`,
  `python-dotenv>=1.2.2`, `gql>=4.0.0`; `actions/checkout@v7`.
- **Core scripts 3.1.0** (two consumer-visible script changes on top of
  the 3.0.0 sync-engine major).

- **`./scripts/core/project sync` now means core-file sync, not Linear sync**
  (KIT-0036) — **BREAKING**. `sync` was previously an alias for `linearsync`;
  it now runs the manifest sync engine. Use `linearsync` (or `linear`) for
  Linear task sync. Reflected in the core-scripts major bump to **3.0.0**.
- **`sync-core-scripts.yml` refactored to a thin shell around the sync engine**
  (KIT-0036) — all tier/path/opt-in/cleanup logic now lives in the tested
  `sync_from_manifest.py`; behavior is gated by characterization tests.
- **Planner and feature-developer agents consolidated** (PR #57) — versioned
  suffixes dropped, one canonical agent per role.
  - `planner.md` rewritten as **v2.0.0**: phased + gated workflow modeled on
    feature-developer-v6, with first-class single-repo / split-repo topology
    detection, 8 phases (triage → spec → eval → handoff → assignment →
    monitor → review → completion), gates on evaluation and review, and
    explicit branch-isolation guardrails for split mode.
  - `feature-developer.md` rewritten as **v2.0.0**: canonical Opus-class
    agent (`claude-opus-4-8`) consolidating v6's template structure with
    v7's filled-in ASK Project Context and Stack Notes (pytest, DK
    pattern_lint, pre-commit gauntlet, defensive coding rules, evaluator
    paths, task lifecycle).
  - Both adopt EXTENSION POINTs for downstream customization and the same
    Repository Topology detection (`grep '## Target Repository' CLAUDE.md`).
  - `bootstrap-consumer.sh` now ships `planner.md` downstream alongside
    `feature-developer.md` (was: `planner.md` excluded), and sweeps retired
    agent variants with `rm -f` before rsync so re-runs against existing
    consumer checkouts do not leave legacy defs side-by-side.
- **Live invocations repointed** to the canonical agents in `bootstrap.md`,
  `create-project.md`, `scripts/local/bootstrap.sh`,
  `scripts/optional/create-project.sh`, `retro.md`, and
  `.kit/docs/LINEAR-SYNC-BEHAVIOR.md`. Top-level docs refreshed: `CLAUDE.md`
  agent table, `README.md` create-project blurb, `.kit/docs/tmux-tips.md`
  example commands.

### Fixed

- **`kit_markers.py` marker-merge robustness** (KIT-0040 F3, resolves the
  two BugBot findings open on PR #58 since the KIT-0033 merge):
  - A prose mention of a region's BEGIN marker inside another (preserved)
    region no longer aborts re-bootstrap as "malformed" — the malformed
    check is now line-anchored instead of a raw substring test.
  - Benign whitespace drift inside a marker line (extra spaces/tabs) no
    longer makes the region unparseable — previously a drifted marker
    silently replaced customized consumer content with placeholder TODO
    text on re-bootstrap. Drift beyond the whitespace tolerance is now
    *detected* by a deliberately looser line-anchored check and fails
    fast instead of clobbering. Well-formed and drifted regions still
    round-trip byte-for-byte.

### Removed

- **`scripts/core/check-sync.sh`** (KIT-0036) — retired in core **3.0.0**. It
  diagnosed drift against a local kit checkout but could not treat it and
  re-implemented its own file-walk. Replaced by `./scripts/core/project sync
  --dry-run` (reports drift) and `./scripts/core/project sync` (applies it),
  both driven by the manifest. Consumers are notified via the sync engine's
  generic `removed_entries` announcement.
- **`.claude/agents/planner2.md`** and **`.claude/agents/planner3.md`** —
  content consolidated into the canonical `planner.md`.
- **`.claude/agents/feature-developer-v3.md`**,
  **`.claude/agents/feature-developer-v6.md`**, and
  **`.claude/agents/feature-developer-v7.md`** — content consolidated into
  the canonical `feature-developer.md`.

## [0.7.0] - 2026-06-13

### Fixed

- **`setup_logging` idempotency guard** — now keys on its own tagged
  handlers rather than "any handler present." A foreign handler (e.g. the
  log-capture handler pytest 9.1.x attaches to the logger under test) no
  longer makes `setup_logging` return early and skip level/handler
  configuration, which had made `tests/test_logging.py` fail under the
  CI pytest version while passing on older local pytest.
- **CI lint step** — `flake8` added to the `[dev]` extras in
  `pyproject.toml`. The `test.yml` Lint job invokes bare `flake8` after
  `pip install -e ".[dev]"`, but flake8 was missing from the extra, so
  the lint job failed with exit 127 (`command not found`) on every PR.

### Added

- **Cross-repo config preflight check** (KIT-0030, KIT-ADR-0024 §2) —
  `scripts/core/check_cross_repo_config.py` fails CI when a repo
  *declares* the cross-repo split (a concrete `../<name>-code` sibling
  path or planning-split prose in README/CLAUDE.md) but CLAUDE.md lacks a
  parseable `## Target Repository` section; warns when the section exists
  but the target is not checked out locally (planning repo stays usable
  without it). Wired as step 6 of `scripts/core/ci-check.sh`. The portable
  cross-repo *tooling* is deliberately not treated as a declaration, so
  single-repo projects (including this kit) pass. 100% test coverage.
- **`scripts/core/lib/target_repo.sh` + `prepare-review-input.sh`**
  upstreamed from suwinex so the kit carries the helper scripts its
  cross-repo commands depend on (manifest `scripts_core`: 14 → 17;
  `core_version` 2.0.0 → 2.1.0).

### Changed

- **Kit brought to the canonical cross-repo generation** (KIT-0030) —
  the kit was a stale snapshot while the newest generation stranded in
  suwinex (KIT-ADR-0024's "improvements strand where invented"). Commands
  `check-bots`/`check-ci`/`preflight`/`retro`/`triage-threads` upgraded to
  1.1.0 and `wrap-up` to 1.3.0 (cross-repo Step 0 auto-detection with
  graceful `SINGLE_REPO_MODE` fallback + planning-repo exception); the
  `check-bots`/`verify-ci`/`preflight-check`/`gh-review-helper`/
  `wait-for-bots`/`ci-check` scripts replaced with their cross-repo-aware
  versions. Skills upgraded: `bot-triage` 1.1.0, `pre-implementation`
  1.2.0, `code-review-evaluator` 1.2.0. Project-specific `ixda-services`/
  `ID2-` examples genericized; dangling `.kit/context` links repointed to
  `docs/CROSS-REPO-PATTERN.md`.
- **`feature-developer-v7` extension points filled for the kit repo
  itself** (2.1.1) — `## Project Context` and `### Stack Notes` now
  carry the kit's own conventions (KIT-NNNN, `.kit/` layout, pre-commit
  gauntlet, DK rules, manifest consistency) so the agent can be
  launched in this repo. The filled sections double as the worked
  example; the unfilled template survives in `feature-developer-v6.md`
  for KIT-0030 distribution.

### Notes

- **Two distribution channels coexist** (KIT-0030 / KIT-ADR-0024 §3 vs.
  KIT-0026): the `agentive-workflow` plugin is the *outbound* channel that
  ships skills/commands/agents to planning/consumer projects; the
  `.core-manifest.json` sync (KIT-0026) remains the *kit-to-kit* channel
  for scripts plus kit-internal copies of the same artifacts. The kit is
  the single canonical authoring source feeding both. Consolidating to one
  channel is possible later but is explicitly out of scope here.

## [0.6.0] - 2026-06-12

### Added

- **Canonical `feature-developer-v7` agent** (KIT-0029) — reconciles the
  forked variants (kit/label-maker v6 1.1.0, suwinex v6 1.3.0, moss v7
  2.0.0) into one portable definition in `.claude/agents/`. Retains the
  v7 innovations as portable content: inline CI/bot polling via
  ScheduleWakeup with prompt-cache-window guidance (bot-watcher
  sub-agent deprecated), verify-before-believing reflex for evaluator
  claims, evaluator trio table, and the five-gate phase workflow. Adds
  topology detection (split mode via `## Target Repository`, single-repo
  fallback, planning-repo exception) so one file serves both monorepo
  and cross-repo projects. Project-specific content moved to mandatory
  extension points (`## Project Context`, `### Stack Notes`,
  `### Recurring Footguns`) filled at bootstrap/onboarding. Two new
  portable learnings from downstream retros: batch same-category bot
  fixes into one commit; evaluators miss CSS/cascade and
  dual-render-path bugs — flag for manual review.
- **Agent model-pin policy** — canonical agents pin a model ID plus
  `last-updated`; upgrade procedure documented in
  `docs/MANIFEST-UPGRADE-GUIDE.md` (new "Agent Model Pins" section).

### Changed

- **`feature-developer-v6.md` retained as the Opus-class variant** —
  rewritten (1.2.0) as a content-identical copy of canonical v7 v2.1.0
  with the model pin `claude-opus-4-8`. Not all projects can run
  `claude-fable-5`, which v7 pins. The rewrite removes the deprecated
  bot-watcher sub-agent pattern and stale ixda-services strings that
  the old 1.1.x lineage carried; a banner instructs editors to improve
  v7 first and re-copy, so the two files cannot drift on workflow
  content.

### Removed

- **`feature-developer-v5.md`** — superseded by canonical v7. Downstream
  copies are untouched; adoption is KIT-0030 (plugin) / KIT-0026 (agents
  manifest tier) scope.

## [0.5.1] - 2026-06-12

### Changed

- **adversarial-workflow upgraded to v1.0.0** — Fixes Gemini evaluator verdict extraction (bold markdown patterns like `**FAIL**` now parsed correctly). No config changes needed.
- **Canonical cross-repo pattern doc** (KIT-0028) — `docs/CROSS-REPO-PATTERN.md` absorbed all fork-only content (suwinex-planning's field-testing revisions and the 2026-04-22 adversarial evaluator recipe); project forks in suwinex-planning and label-maker-planning replaced with link stubs carrying only project deltas. `## Provenance` stamps added to the three active planning repos; label-maker-planning regained its machine-readable `## Target Repository` section.
- **Evaluator library pin bumped to v0.10.0** — was v0.5.3. Adds the `-v2` evaluators (`arch-review-fast-v2`, `code-reviewer-fast-v2`, `claude-arch`, …) which pin explicit model IDs; the v1 names are deprecated upstream.

### Fixed

- **Serena MCP server command updated** — Serena upstream renamed the package to `serena-agent` and the executable entry point from `serena-mcp-server` to `serena start-mcp-server`. Updated all setup scripts, documentation, ADRs, and troubleshooting guides to use the new command format.
- **Evaluator installer wrote to a path the CLI never reads** — `install-evaluators` still targeted `.kit/adversarial/evaluators/` after `.adversarial/` was restored to the repo root (0.5.0). Installs silently landed where `adversarial` could not find them, leaving deprecated v0.5.2 evaluators in use. Now installs to `.adversarial/evaluators/`.

### Related

- KIT-0028 channel note: doc canonicalization is convention repair only; the cross-repo helper scripts (`prepare-review-input.sh`, `lib/target_repo.sh`) referenced by the canonical doc still live downstream and upstream via KIT-0026/KIT-0030.

## [0.5.0] - 2026-03-30

### Changed

- **Builder/Project separation via `.kit/` boundary** (ASK-0044) — All builder-layer infrastructure (templates, skills, context, tasks, ADRs, launchers, docs) moved into `.kit/`. Implementation-layer files (agents, commands, skills in `.claude/`) stay where Claude Code expects them. Clean separation between "how we build" and "what we build".
- **ADR directory structure flattened** (ASK-0047) — `docs/decisions/adr/` simplified to `docs/adr/`, `.kit/decisions/starter-kit-adr/` simplified to `.kit/adr/`. Shorter paths, less nesting.
- **Tiered manifest for cross-repo sync** (KIT-0024) — `.core-manifest.json` upgraded from flat file list to tiered format (`scripts_core`, `commands_core`, `commands_optional`, `kit_builder`). Sync workflow now copies per-tier with directory auto-creation. Core scripts v1.3.0.
- **`.adversarial/` restored to repo root** — ASK-0044 moved it into `.kit/adversarial/`, but `adversarial-workflow` v0.9.9 hardcodes the path. Moved back until upstream supports configurable directories (ADV-0053, movito/adversarial-workflow#58).
- **`actions/checkout` upgraded to v6** — CI workflow updated via Dependabot

### Added

- **Root-resolution preamble for all shell scripts** (ASK-0043) — Every shell script now resolves `PROJECT_ROOT` via `SCRIPT_DIR` chain and validates with `pyproject.toml` guard. Prevents silent failures when scripts move to different directory depths.
- **`/babysit-pr` command** — Monitors PR bot reviews (CodeRabbit, BugBot) and triages findings
- **KIT-0026 task spec** — Planned: sync agent definitions and skills to downstream repos via new manifest tiers
- **ADV-0053 task spec** — Planned: make `adversarial-workflow` CLI directory configurable (upstream issue filed)

### Fixed

- **Linear sync import paths** (ASK-0045) — Fixed broken imports in Linear sync modules after v0.4.0 scripts restructure. Added stdlib logging fallback for direct script execution.
- **Repo root cleanup** — Removed stale `.env.example` (canonical is `.env.template`), archived `UPSTREAM-CHANGES-2025-01-28.md`, relocated `tmux-tips.md` to `.kit/docs/`, added `.ruff_cache/` to `.gitignore`
- **Test fixture for identity leak scanner** — Updated to match new `.adversarial/` location at repo root

## [0.4.0] - 2026-03-09

### Changed

- **BREAKING: Scripts restructured into `core/` + `local/` + `optional/`** (ASK-0042) - All shared scripts moved from `scripts/` to `scripts/core/`, project-specific scripts to `scripts/local/`, and opt-in scripts to `scripts/optional/`. See `docs/UPGRADE-0.4.0.md` for migration guide.
- **Core scripts versioned independently** - `scripts/core/VERSION` tracks the shared scripts version (currently 1.2.0), decoupled from the project version
- **`verify-setup.sh` reads Python constraints from `pyproject.toml`** - No longer hardcoded; dynamically reads `requires-python` for version range and project name
- **`verify-ci.sh` self-references corrected** - Help text now points to `./scripts/core/verify-ci.sh`
- **Black upgraded to v26.1.0** - Formatter updated via Dependabot
- **`actions/upload-artifact` upgraded to v7** - CI workflow updated via Dependabot
- **Evaluator library bumped to v0.5.2** - Fixes gemini-3-pro deprecation

### Added

- **Cross-repo sync workflow** - GitHub Action (`.github/workflows/sync-core-scripts.yml`) auto-opens PRs in downstream repos when `scripts/core/` changes on main
- **Core manifest** - `scripts/.core-manifest.json` tracks core version, source repo, and file inventory for sync verification
- **Drift detection script** - `scripts/core/check-sync.sh` compares local core scripts against upstream, reports drift in both directions
- **DK002 lint rule** - Pattern lint now flags `open()`, `.read_text()`, and `.write_text()` without explicit `encoding=` kwarg
- **DK002 test coverage** - 12 new tests covering all DK002 scenarios (bare open, text mode, binary mode, read_text, write_text, noqa suppression)
- **Python 3.10 compatibility** - `verify-setup.sh` and `project` script use `tomllib`/`tomli` fallback for Python < 3.11

### Fixed

- **`project_dir` path resolution** - `scripts/core/project` now correctly resolves repo root via `.parent.parent.parent` (was `.parent.parent` before the move)
- **Nonexistent `start-daemons.sh` references removed** - Three agent files (planner, planner2, tycho) referenced a script that never existed
- **`feature-developer.md` stale path** - Updated `./project complete` to `./scripts/core/project complete`
- **Sync workflow correctness** - Uses `git status --porcelain` (not `git diff`) to detect untracked files; sets git user identity for commits; uses step outputs for conditional PR creation

## [0.3.3] - 2026-03-04

### Added

- **Project bootstrap script and agent** - New `scripts/bootstrap.sh` overlays starter kit scaffolding onto existing projects; bootstrap agent reads design materials, configures pyproject.toml, agents, Serena, and creates initial backlog tasks
- **DK004 lint rule for bare except** (ASK-0039) - Pattern lint now flags `except Exception: pass` and `except BaseException: pass` that silently swallow errors, with noqa suppression support
- **Root-level CLAUDE.md architecture overview** (ASK-0038) - Primary entry point for agents entering the project, covering directory structure, project rules, agent context, and key scripts
- **Linear sync behavior reference** (ASK-0037) - Documentation of Linear sync status determination, task monitor behavior, and legacy status migration
- **Retro command saves to file** - `/retro` now persists retrospective output to `.agent-context/retros/`
- **Dispatch-kit workflow integration** - Skills, commands, scripts, and agents ported from dispatch-kit for event-driven coordination

### Changed

- **Expanded reconfigure to catch all identity leaks** (ASK-0036) - `reconfigure_project()` now replaces 8 additional identity patterns (pyproject.toml, conftest.py, CHANGELOG URLs, CLAUDE.md, README, logging config, planner URL). Adds `--verify` flag, git remote URL derivation, and title-case project names
- **Canonical env template consolidated** (ASK-0040) - `.env.template` is now the single source of truth; `.env.example` synced with header comment, all references updated
- **Linear dependencies made optional** (ASK-0035) - `gql[requests]` and `python-dotenv` moved to `[linear]` extra; base install no longer requires them
- **Template cleaned for downstream use** (ASK-0034) - Archived 34 completed tasks, removed starter-kit-specific SETUP.md and branding, moved legacy docs to `docs/archive/`
- **dispatch-kit moved to optional `[local]` extra** - Prevents CI failures since dispatch-kit is not on PyPI

### Fixed

- **Agent launcher delegates to standalone scripts** - `agents/launch onboard` now correctly delegates to `agents/onboarding` instead of launching a blank session without the initial prompt
- **Corrected create-agent.sh path references** - Agent-creator and workflow docs pointed to old `.agent-context/scripts/` location instead of `scripts/`
- **Corrected evaluator names in agent definitions** - Replaced non-existent `architecture-planner` / `architecture-planner-fast` with actual library names `arch-review` / `arch-review-fast`
- **Prevented feature-developer-v3 self-delegation** - Anti-delegation instructions added so the agent implements tasks directly instead of trying to spawn another instance of itself
- **CI coverage restored** - Added pattern lint tests that were missing after refactoring

## [0.3.2] - 2026-02-11

### Changed

- **Agent models upgraded to Opus 4.6** - Updated planner, feature-developer, security-reviewer, and AGENT-TEMPLATE to use `claude-opus-4-6`
- **Evaluators now installed via library** - Evaluators directory (`.adversarial/evaluators/`) is now gitignored; install with `./scripts/project install-evaluators`
- **Removed deprecated `evaluator_model` config** - Use `adversarial list-evaluators` and `--evaluator NAME` flag instead

### Added

- **UV auto-detection** (ASK-0032) - Setup script automatically detects UV package manager and uses it to create Python 3.12 venvs on Python 3.13+ systems
- **Agent creation automation** (ASK-0033) - New `scripts/create-agent.sh` with concurrent-safe locking, icon patterns, and force overwrite support

## [0.3.1] - 2026-02-02

### Added

- **Multi-provider evaluator configs** - 10 pre-configured evaluators across 4 providers (Anthropic, Google, Mistral, OpenAI) with index.json registry
- **Anthropic evaluator support** - Added claude-adversarial evaluator for critical review

### Fixed

- **Python version ceiling check** (ASK-0030) - Setup now validates `>=3.10,<3.13` upfront with clear error messages and remediation options (pyenv, brew, python.org). Prevents cryptic pip errors on Python 3.13+ due to aider-chat constraint.
- **Shell-aware venv activation** - Onboarding now shows fish/csh alternatives alongside bash/zsh
- **Python version references** - Updated all documentation from "3.9+" to "3.10+" to match actual constraints

### Changed

- **Simplified README setup** - Removed redundant "Set Up Development Environment" section; onboarding handles setup automatically

## [0.3.0] - 2026-02-01

### Changed

- **Upgraded adversarial-workflow to v0.7.0** - Now requires `>=0.7.0` with multi-evaluator support, configurable timeouts, and custom evaluator definitions
- **Provider-agnostic documentation** - Replaced all model-specific language (e.g., "GPT-4o") with evaluator-agnostic descriptions throughout prompts and documentation

### Added

- **Multi-evaluator architecture** (ASK-0029) - Support for multiple evaluation providers via custom evaluators. Users can now use Gemini, Mistral, Anthropic, or local models alongside OpenAI.
- **Evaluator library installer** - New `./scripts/project install-evaluators` command installs pre-built evaluators from adversarial-evaluator-library with version pinning and commit hash tracking.
- **Project setup command** (ASK-0028) - New `./scripts/project setup` creates virtual environment, installs dependencies, and configures pre-commit hooks. Includes Python version check, corrupted venv detection, and `--force` flag for recreation.
- **Evaluator setup in onboarding** - New optional phase in onboarding for installing additional evaluators
- **Custom evaluators directory** - `.adversarial/evaluators/` with README explaining how to create custom evaluators
- **Evaluator discovery** - Documented `adversarial list-evaluators` command to discover built-in and custom evaluators

### Fixed

- **Linear sync no longer breaks test collection** - Changed `sys.exit(1)` at import time to runtime check with `GQL_AVAILABLE` flag. Tests now skip gracefully when gql package not installed instead of failing during pytest collection.
- **Added `requires_gql` marker** - Tests that need the gql package are now marked and can be skipped with `-m "not requires_gql"`. Pattern documented in KIT-ADR-0005.

## [0.2.2] - 2025-12-06

### Added

- **Upstream tracking option in onboarding** - Users can now opt to add the original starter kit as an upstream remote during onboarding, making it easy to pull future updates with `git fetch upstream && git merge upstream/main`.

### Changed

- **Simplified Serena activation instructions** - Removed confusing placeholder references and redundant fallback sections from all 6 agent files. Activation section is now consistent and minimal across all agents.
- **Enhanced CI verification script** - `verify-ci.sh` now uses jq for proper JSON parsing, filters to push events only, reports on latest commit SHA, and provides clear verdicts (PASS/FAIL/IN PROGRESS/MIXED). Added `--wait` flag to block until workflows complete. Exit codes: 0 for pass, 1 for fail.
- **CI-checker model upgraded to Sonnet** - Switched from Haiku to Sonnet (`claude-sonnet-4-20250514`) for more reliable tool invocation behavior.

### Fixed

- **CI-checker agent tool execution** - Added explicit CRITICAL instruction requiring use of Bash tool to execute gh commands, fixing issue where Haiku would sometimes show commands in markdown without actually running them.
- **Code-reviewer Serena activation** - Removed explicit Serena MCP tools from frontmatter (caused activation to be skipped) and added code-reviewer to launcher's serena_agents list. Agents should discover Serena tools after activation, not via frontmatter listing.

## [0.2.1] - 2025-12-04

### Added

- **Structured knowledge capture from code reviews** (KIT-ADR-0019) - Code review insights are now captured in `.agent-context/REVIEW-INSIGHTS.md`, organized by module with recommended patterns and anti-patterns. Future agents can learn from past reviews.
- **Mandatory code review workflow** (KIT-ADR-0014) - Implementation agents now create review starters and request code review before task completion. Reviews are versioned (round 1, round 2) to preserve history.
- **Review fix workflow** - Streamlined process for handling CHANGES_REQUESTED verdicts with lightweight fix prompts instead of full task starters.

### Changed

- **Removed Thematic project-specific content** - Cleaned DaVinci Resolve, SMPTE, Electron references from agent templates for cleaner starter kit experience.
- **Improved Serena activation instructions** - Code-reviewer and other agents now have clearer, more direct activation instructions.

### Fixed

- **Reconfigure command handles upstream project name** - `./scripts/project reconfigure` now uses regex to replace any `activate_project()` call, not just the `"your-project"` placeholder. This fixes the case where downstream projects merge upstream and get `"agentive-starter-kit"` in their agent files instead of their configured project name.
- **Code-reviewer no longer overwrites existing reviews** - Reviews are now versioned (`-round2.md` suffix) to preserve review history.

## [0.2.0] - 2025-12-03

### Added

- **Task lifecycle management** - Agents now run `./scripts/project start <TASK-ID>` when picking up tasks, automatically moving them to `3-in-progress/` and updating status headers for visibility
- **TDD infrastructure out of the box** - pytest, pre-commit hooks, and test workflows ship ready to use
- **Startup task scanning** - Planner agent checks `delegation/tasks/2-todo/` on session start and summarizes pending work
- **CI verification script** - `./scripts/ci-check.sh` for local pre-push validation
- **Browser warning for Serena** - Dashboard flash warning added to prevent confusion during LSP initialization

### Changed

- **Project CLI location** - Moved from `./project` to `./scripts/project` for cleaner root directory
- **Simplified planner startup** - Planner now asks what to build when no tasks exist, recognizes TDD is pre-configured
- **Improved onboarding** - Clearer Linear API key instructions, better Serena activation guidance for new projects
- **Updated adversarial-workflow** - Upgraded to v0.5.0

### Fixed

- Custom task prefix support in glob patterns (e.g., `ASK-*`, `TASK-*`)
- Invalid model ID `claude-sonnet-4-5` corrected to `claude-sonnet-4`
- Dependencies `gql` and `python-dotenv` moved to main dependencies (were missing)
- Various path inconsistencies in documentation and agent instructions

## [0.1.0] - 2025-11-25

### Added

- Initial release of the Agentive Starter Kit
- Multi-agent coordination system with specialized agents (planner, feature-developer, test-runner, etc.)
- Linear task synchronization with bidirectional status updates
- Serena MCP integration for semantic code navigation
- Adversarial evaluation workflow with GPT-4o
- Task delegation system with numbered folder workflow
- Agent handoff protocol via `.agent-context/`
- Pre-configured Claude Code settings and permissions

<!-- Release tags v0.5.1, v0.6.0 and v0.7.0 were never cut, so no compare
     link can exist for those three headings. The [0.8.0] link therefore
     spans v0.5.0...v0.8.0. Cutting the missing tags (or accepting the gap
     deliberately) is a release-hygiene decision for the 0.9.0 cut.
     Found during KIT-0069 / A66. -->
[Unreleased]: https://github.com/movito/agentive-starter-kit/compare/v0.9.0...HEAD
[0.9.0]: https://github.com/movito/agentive-starter-kit/compare/v0.8.0...v0.9.0
[0.8.0]: https://github.com/movito/agentive-starter-kit/compare/v0.5.0...v0.8.0
[0.5.0]: https://github.com/movito/agentive-starter-kit/compare/v0.4.0...v0.5.0
[0.4.0]: https://github.com/movito/agentive-starter-kit/compare/v0.3.3...v0.4.0
[0.3.3]: https://github.com/movito/agentive-starter-kit/compare/v0.3.2...v0.3.3
[0.3.2]: https://github.com/movito/agentive-starter-kit/compare/v0.3.1...v0.3.2
[0.3.1]: https://github.com/movito/agentive-starter-kit/compare/v0.3.0...v0.3.1
[0.3.0]: https://github.com/movito/agentive-starter-kit/compare/v0.2.2...v0.3.0
[0.2.2]: https://github.com/movito/agentive-starter-kit/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/movito/agentive-starter-kit/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/movito/agentive-starter-kit/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/movito/agentive-starter-kit/releases/tag/v0.1.0
