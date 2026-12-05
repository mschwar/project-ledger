# Current

This is the canonical executable frontier for Project Ledger. Read it before roadmap/backlog archaeology.

The first canonical-identity walking skeleton is implemented on `main`.

## Product objective

A cold agent should be able to take a messy project referent, determine which conceptual project the operator means, identify trustworthy manifestations and current state, understand uncertainty, and continue work without replaying filesystem/repository archaeology.

## Current walking skeleton

Implemented:

```text
registered sources
 -> compatibility scan
 -> frozen v0 compatibility observation contract (P1.1)
 -> typed manifestation observations
 -> exact-remote identity evidence + explicit decisions
 -> identity evidence model (records + scoring, P2.3)
 -> canonical project IDs + durable immutable lineage registry (`registry/project-lineage.json`, `ledger lineage`, P2.5 + U3) + resolved-field provenance
 -> first-class identity review queue (P2.6)
 -> resolved identity questions do not recur under identical inputs (P2.7 ratchet)
 -> PROJECT_KEY_AMBIGUOUS resolves via canonical_key + honest resolution_actions (P2.8)
  -> versioned sidecar declaration validation (`schemas/project-ledger-sidecar.schema.json`, `ledger/sidecar.py`, `load_sidecar()` `HEAD`-drift `stale_sidecar` warnings, v1 `schema_version`, forbidden `canonical_project_id`, typed `observation["sidecar"]["declarations"]`, bounded `SIDECAR_DECLARATION_INVALID` review, P1.7)
  -> divergent sidecar declarations surface as a bounded review (P1.4)
  -> explicit source result/freshness semantics: unavailable vs observed_empty vs observed; content_as_of only from authoritative upstream evidence (P1.5)
  -> canonical projects + identity review
  -> preferred-location resolver + ranked observations with reason codes/confidence + git working-tree drift & `stale_sidecar` sensing (P3.5 / Reality Provider)
  -> gbrain source cross-linking (`gbrain_source_slug` + collision-free `gbrain.page_key` metadata on canonical projects and capsules) + idempotent GBrain `projects/<slug>.md` projector (`ledger sync-gbrain`, including live `Git State` and `Machina Continuity`, U1)
  -> bounded project capsules at state/projects/<canonical_project_id>.json with read-only `capsule["ctx"]` explicit `.ctx/` ingestion + pure-Python `compiled_structural_scan` synthesis (including bounded `operational_surfaces`, `operational_surface_count`, `dependency_summary`, and subsystem `arch_role`, P3.2 + U2 + #39) and read-only `.machina/state.json` continuity (U1)
  -> human canonical ledger view at state/canonical-projects.md (P3.7 + U1)
  -> deterministic pure-Python lifecycle posture & attention-urgency rules (`ledger/rules.py`, preserving Law 3 sidecar declarations and Law 5 null `total_files` semantics, #45)
  -> frontier zero-shot weak-overlap triage candidates (`registry/weak-overlap-triage-candidates.json` + `ledger review --approve-candidates`, all weak overlaps triaged into `registry/identity-decisions.json`, 0 open identity reviews, 0 untriaged weak overlaps)
  -> Wave 4 semantic change feed (`state/changes.json` + bounded `state/runs/<run_id>.json` header-indexed snapshots + `ledger changes`, P4.5 + U4)
  -> single-pass `os.scandir` incremental checkpoints + fast inventory stat short-circuit + zero-subprocess warm compile cache (`state/source-checkpoints.json`, P5.1 + U4) + opt-in `--check-remote` un-fetched origin drift sensing (#45)
  -> strict 1:1 git-repository scope (`require_git: true`, `exclude_autosnapshot_repos: true`) + GitHub remote discovery & SSH checkout reconciliation (`ledger sync-github`, `state/github-sync.json`, `ops/project-ledger-discovery-watchdog.sh`) + passive `INV-FLEET-GAME-01` peer unpushed-repo census ingestion (`inventory_kind: "peer_census"` across `iz`, `thing1`, `matty-pc`, `mac`, WQ-5)
  -> single-read estate portfolio triage index (`state/portfolio-index.json`, `ledger portfolio`), pure-Python cross-repository dependency & reverse blast-radius graph (`ledger/ecosystem.py`), and passive `INV-FLEET-GAME-01` fleet occupancy overlay (`ledger/fleet.py`)
  -> system manifest (`v1.3.0`)
  -> installable `ledger` CLI + stdlib read-only MCP stdio and tailnet-bound Streamable HTTP server (`ledger-mcp` / `python -m ledger mcp`, `ops/project-ledger-mcp-tailnet.sh`, 10 read-only tools)
  -> ledger sync-github / ledger orient / ledger portfolio / ledger resolve / ledger show / ledger locate / ledger explain / ledger review / ledger changes / ledger lineage / ledger sync-gbrain / ledger sources / ledger mcp
```

This crosses the **estate observation and orientation** boundary, the **immutable conceptual project identity** boundary, and the full **Wave 3–8 agent read-plane** boundary (`P3.1`–`P3.7`, Waves 6–8). It also delivers the **Wave 4 semantic change-feed** boundary (`P4.5`), the **Reality Provider seam** (`machina`, `homelab`, `gbrain`), the **cross-repository blast-radius graph**, and the **native stdlib Model Context Protocol (MCP) stdio and tailnet Streamable HTTP read surfaces**.

Identity is deliberately conservative:

- exact normalized repository remote is the only automatic merge authority;
- names and compatibility `project_key` values are exact referents, not automatic merge authority;
- non-remote duplicate manifestations remain separate until an explicit decision exists;
- split/reject decisions can block an otherwise exact automatic match;
- ambiguous exact referents remain explicit rather than being guessed.

The **identity evidence model (P2.3)** now records and scores why observations unify
(or do not): every evidence kind carries a strength (`strong`/`weak`/`negative`), weak
name/semantic similarity is explicitly marked weak (never auto-merging), negative
split/reject evidence is first-class, and the materialized `identity-evidence.json`
exposes per-project unifying evidence + summaries. This is descriptive scoring — the
merge authority is unchanged.

The **decision registry (P2.4)** now covers the full durable decision-type set: merge,
split, reject-match, alias, canonical human key assignment (`canonical_key`), and
supersession (`supersede`). Every decision carries a stable `decision_id` and may carry
`rationale`, `evidence` refs, `authority`, and `decided_at`. Supersession is
append/supersede oriented (never silently rewritten): a superseded decision is inactive
for the compile, and a `supersede` referencing an unknown decision becomes a bounded
`DECISION_SUPERSEDE_UNKNOWN` review.

The **canonical-ID compiler (P2.5)** now guarantees a distinct `canonical_project_id`
per conceptual project: a normalized remote is only used as the anchor when it is
unique to one project across the compile, so a split/reject that keeps two
observations sharing an exact remote in separate projects no longer collides. Each
canonical project also carries a `resolved_fields` claim-provenance map explaining
which observation/decision/evidence produced its `project_key` and `display_name`.

The **identity review queue (P2.6)** is now first-class: every review item carries
`severity`, `reason_automation_stopped`, `resolution_actions`, and `evidence`, and
decision-scoped reviews (`DECISION_SUPERSEDE_UNKNOWN`) carry a non-empty
`affected_decision_ids` referent so two distinct unknown-target reviews no longer
collapse to one `review_id` (a data-loss bug fixed in P2.6). Observation-scoped
review IDs are unchanged.

The **resolution ratchet (P2.7)** now pins, for every first-class review type that a
durable decision can resolve, the full review-resolution loop: resolve once, persist
the decision, rerun with identical observations, assert the review does not recur,
and assert the resolving decision is discoverable in the compiled state a future
`ledger explain` will read. This closes the Gate C guarantee that a resolved identity
question does not recur on unchanged inputs. Covered resolutions: `merge` closes
`PROJECT_KEY_AMBIGUOUS`; superseding the conflicting negative decision closes
`DECISION_CONFLICT` and `AUTO_MATCH_BLOCKED_BY_DECISION`; superseding the stale
decision closes `DECISION_REFERENCE_UNAVAILABLE`; adding the referenced decision closes
`DECISION_SUPERSEDE_UNKNOWN`.

The **`PROJECT_KEY_AMBIGUOUS` resolution-results gap (P2.8)** is now closed: the review
is computed on each canonical project's *resolved* `project_key` (canonical_key
override applied) rather than the raw compatibility hint, so a `canonical_key` decision
that assigns a distinct key to one of two same-key projects now disambiguates and
clears the review — matching the advertised `resolution_actions`. The actions were
corrected to the two paths that actually clear (`merge` and `canonical_key`); a
`reject_match` confirms distinctness but, with the human key still shared, does not
clear the warning (now stated in `reason_automation_stopped`). Genuinely-unresolved
same-key review IDs (r0 `the-garden`, estate-3/4) are unchanged; raw hints remain
reachable as `project_key_hint` referents. This previously surfaced as a
documentation/semantics inconsistency recorded as a future spec (t_92cca8a6), not a
data-loss or correctness bug.

The **Wave 3 agent read plane (`P3.1`–`P3.7`), Reality Provider seam (`P4.1`–`P4.4`, `P5.1`–`P5.3`), 2026-10-31 gap-closeout hardening (`PL-GAP-CLOSEOUT-01..03`), and Strategic Unlocks (`U1`–`U5`, `PL-STRATEGIC-UNLOCK-01..03`)** are now implemented:
- `ledger resolve <referent>`, `ledger locate <project>`, and `ledger show <project>` return the authoritative checkout path (`preferred_location.location`) and `gbrain_source_slug` / `gbrain` cross-links (`active-repos`, `the-garden`, `central-notes`, `central-knowledge`, `central-catalog`, `atlas-registry`, `default`, excluding `/central/registry/mirrors/`). They also return `historical_canonical_id` lineage resolution across anchor upgrades and retained `state/runs/` snapshots, plus explicit git drift and `stale_sidecar` warnings (`GIT_BEHIND_UPSTREAM`, `GIT_MAIN_BEHIND_ORIGIN`, `GIT_AHEAD_OF_UPSTREAM`, `GIT_DETACHED_HEAD`, `GIT_DIRTY_WORKTREE`, `stale_sidecar`).
- `registry/project-lineage.json` (`schemas/project-lineage.schema.json`, `ledger/lineage.py`, `ledger lineage [--sync|--check]`, `U3`) pins all `187` canonical and historical `canonical_project_id` values durably across remote additions, GitHub repository renames, merge absorptions, and `state/` wipes while demoting superseded anchor IDs into unambiguous `historical_canonical_id` referents.
- `ledger explain <referent>` (`P3.6` + `U1`) returns full provenance across canonical projects (including Machina continuity summary when present), observations, review items, identity decisions, and `chg_*` change events.
- `state/canonical-projects.md` (`P3.7` + `U1`) provides a human-auditable canonical ledger view with preferred locations, GBrain sources, git drift warnings, Machina continuity notes, and expandable multi-manifestation provenance.
- `ledger review` and `registry/weak-overlap-triage-candidates.json` (`P5.1`–`P5.3`) replace Wave 5's legacy custom local-LLM deduplication pipeline with frontier zero-shot triage batches. Both Batch 1 (21 weak-overlap pairs / 33 durable decisions) and Batch 2 (19 post-`CONV-001` weak-overlap pairs / 29 durable decisions) are approved in `registry/identity-decisions.json`. Shadowed backwards-compatibility symlinks in `/central/projects` are deterministically suppressed (`is_shadowed_symlink`). All 7 redundant secondary or top-level checkouts (`steam-db-mattified`, `gbrain-candidate`, `gbrain-master`, `/central/projects/song-clean` under `/central/archive/batch2-retired-checkouts-20261030/`, plus `/central/3813-patio`, `/central/proxy-lead`, and `/central/white-rabbit` under `/central/archive/retired-top-level-checkouts-20261031/`) are reconciled, archived, and superseded cleanly (`0` open identity reviews and `0` untriaged weak overlaps).
- `state/changes.json`, bounded header-indexed run snapshots at `state/runs/<run_id>.json` (`RUN_HISTORY_MAX_RUNS = 50`), and `ledger changes [--since <run_id>] [--project <referent>] [--entity-kind <kind>] [--change-type <code>]` (`P4.5` + `U4`) provide zero-churn semantic estate deltas across runs without decoding all retained snapshot payloads on read.
- `state/source-checkpoints.json`, `ledger/checkpoints.py`, and compile-stage checkpoint caching (`P5.1` + `PL-GAP-CLOSEOUT-02` + `U4`) provide single-pass `os.scandir` source and candidate fingerprinting, fast `inventory_policy` artifact stat short-circuiting, and in-memory `compile_state` handoff. Compile-stage (`sidecar_envelope` + `git_drift` + `ctx_raw_skeleton`) checkpointing runs with `0` subprocesses and `~1.98s` CPU time on warm 14-source / 224-candidate estate refreshes (`--full-scan` forces full reconciliation).
- `schemas/project-ledger-sidecar.schema.json`, `ledger/sidecar.py`, and `load_sidecar()` (`P1.7`) validate `.project-ledger.json` sidecar `schema_version` (`1` / `1.0` / `1.0.0` + legacy unversioned), forbid `canonical_project_id` in sidecars, and validate field types across v1 declarations and nested `git` sub-objects without altering frozen `CSV_FIELDS`. They emit `stale_sidecar` warnings when declared commit, branch, or timestamp lags live `git rev-parse HEAD`, attach `observation["sidecar"]` (`sidecar_declaration` claims emitted only when `sidecar.present == True`), and surface malformed sidecars as bounded `SIDECAR_DECLARATION_INVALID` review items.
- `schemas/*.schema.json` provides all 16 Draft 2020-12 `JSON` Schemas (`system-manifest.schema.json`, `portfolio-index.schema.json`, `observations.schema.json`, `canonical-projects.schema.json`, `project-capsule.schema.json`, `identity-evidence.schema.json`, `review-queue.schema.json`, `changes.schema.json`, `source-checkpoints.schema.json`, `github-sync.schema.json`, `run-snapshot.schema.json`, `project-lineage.schema.json`, `project-catalog.schema.json`, `identity-decisions.schema.json`, `weak-overlap-triage-candidates.schema.json`, `project-ledger-sidecar.schema.json`) covering compiled `state/` and committed `registry/` or sidecar contracts. Together with `tests/test_state_schemas.py` and `pyproject.toml` (`ledger` and `ledger-mcp` console scripts + `ruff check .` lint gate with `build_ledger.__all__`), they enforce 100% executable schema and packaging contracts.
- `registry/project-catalog.json` (`ledger/catalog.py`, `schemas/project-catalog.schema.json`) and live `last_commit` extraction (`ledger/sources/git.py`) equip all `114` live remote-backed canonical repositories with curated `display_name`, `description`, `goal` (why it exists), `what_it_does`, `primary_language`, and `last_commit` (`sha`, `short_sha`, `committed_at`, `subject`, `author`, `branch`). Repo-local `.project-ledger.json` declarations (`goal`, `what_it_does`, `description`, `primary_language`) override catalog entries when present, while uncurated new repositories fall back to `state/github-sync.json` `remote_metadata`, package manifests, `README` sections, and `ctx` structural summaries.
- `ledger/github_sync.py`, `ledger sync-github [--check | --dry-run]`, `ops/project-ledger-discovery-watchdog.sh`, `ops/systemd/`, `ops/install-systemd-units.sh`, and `ledger_config.json` (`require_git: true`, `exclude_autosnapshot_repos: true`) enforce strict 1:1 git correspondence across `12` live git sources plus `4` optional passive `peer_census` roots (`iz`, `thing1`, `matty-pc`, `mac` under `/central/registry/reports/repo-census/`). Every 15 minutes (`project-ledger-watchdog.timer`), they discover new non-archived GitHub repos, auto-clone them over `SSH` into `/central/repos/active`, materialize unborn-`HEAD` clones once first commits land, and fast-forward clean default and tracked branches (`pushed_at` cache). Every 24 hours via `remote_fetched_at` (`--unmatched-fetch-interval 86400`) and daily at `03:30 UTC` (`project-ledger-watchdog-fullscan.timer`, `--force-fetch`), they also fetch and fast-forward all unmatched local live checkouts (third-party upstream clones, fork `origin` remotes, archived checkouts, and non-GitHub network remotes). Optional `peer_census` snapshots (`WQ-5`) surface unpushed local `git init` peer repositories in capsules and `state/github-sync.json` (`local_without_remote`) with zero interactive `SSH` probes during `ledger refresh`. They expose secondary non-`upstream` remotes (`fork`) and `<owner>/<repo>` shorthand, audit lineage parity (`ledger lineage --check`), and pin new canonical IDs (`ledger lineage --sync`). Watchdog runs serialize via `flock` (`PROJECT_LEDGER_WATCHDOG_LOCK_FILE`), retain a bounded `alerts/` ring buffer (`PROJECT_LEDGER_MAX_ALERTS=100`), and `ops/install-systemd-units.sh` enables, checks, and restarts `project-ledger-mcp.service`.
- `ledger/portfolio.py`, `ledger/ecosystem.py`, and `ledger/fleet.py` (Wave 7) materialize `state/portfolio-index.json` (`v1.0.0`, `ledger portfolio`) during `compile_state()`. They compile single-read estate triage rows plus pure-Python cross-repository dependency and reverse blast-radius edges (`depends_on`, `depended_on_by`, enriched onto `ledger show` and `ledger explain`). They also attach a passive `INV-FLEET-GAME-01`-compliant fleet occupancy overlay from `/run/user/1000/homelab/fleet-pulse.json` with zero network probes.
- Split/rejected observations sharing an exact normalized remote and raw `project_key` auto-disambiguate to `<key>-<8char_id_prefix>` (`DISAMBIGUATED_SPLIT_PROJECT_KEY`) while preserving raw `project_key_hint` referents and `PROJECT_KEY_AMBIGUOUS` review visibility (`docs/work/FUTURE-SPEC-project-key-disambiguation-20260919.md`, closing all 6 `docs/work/FUTURE-SPEC-*.md` items).
- `ledger/structural_ctx.py` and `ledger/capsules.py` (`P3.2` + `PL-GAP-CLOSEOUT-02` + `U1` + `U2` + `#39` + `#45`) ingest explicit read-only `ctx` structural capsules (`.ctx/skeleton.json`, `.ctx/fleet-capsule.json` / `.ctx/capsule.json`, Tier-2 `.ctx/CONTEXT-0.md`) and synthesize pure-Python structural skeletons (`source_format = "compiled_structural_scan"`, zero target writes under Law 10) inside the `16 KiB` capsule budget. They never short-circuit on prose `CONTEXT.md`, expose bounded `operational_surfaces` (`<= 12`, `CLI`/`HTTP`/`MCP`/env), `operational_surface_count`, `dependency_summary` (`internal_edge_count`, iterative Tarjan `cycle_count`), and subsystem `arch_role`, and project read-only `.machina/state.json` unit/checkpoint/completion continuity into `current_state.machina_continuity` (`session_receipts_reason_code = "OWNED_BY_MACHINA"`).
- `ledger/rules.py` and `ledger/sources/git.py` (`#45`, retiring `ledger/jev.py` and `heads/*.json`) compute deterministic pure-Python advisory lifecycle posture (`active_development`, `maintained_stable`, `dormant_archive`, `ephemeral_experiment`) and attention urgency (`0..3`) with explicit reason codes (`infer_capsule_posture_reasons`). They honor Laws 3 and 5 while adding opt-in `--check-remote` (`GIT_REMOTE_AHEAD`) un-fetched origin drift sensing.
- `ledger/gbrain_pages.py` and `ledger sync-gbrain` (`U1` + Wave 6) idempotently project timestamp-free Reality Provider fenced blocks (`<!-- BEGIN PROJECT-LEDGER REALITY --> ... <!-- END PROJECT-LEDGER REALITY -->`, including live `Git State` and `- **Machina Continuity:**`) across all collision-free `projects/<slug>.md` pages in GBrain (`--source default`). Self-referential GBrain repository pages omit volatile commit hashes and `Last Commit` lines so `sync-gbrain --push` never triggers self-commit churn. Full-estate syncs safely prune orphaned pure stubs, `--prune-shadow-source` removes poisoned foreign-source shadows, and `--push` rebases and pushes `/home/prime/brain` commits to `origin`.
- `ledger/mcp_server.py` (`ledger-mcp` and `python -m ledger mcp [--transport {stdio,http}] [--host 127.0.0.1] [--port 3132]`, `U5` + Wave 8) exposes Project Ledger's 10 read-only Reality Provider tools (`ledger_orient`, `ledger_sources`, `ledger_portfolio`, `ledger_resolve`, `ledger_show`, `ledger_locate`, `ledger_explain`, `ledger_changes`, `ledger_review`, `ledger_lineage`) and `ledger://` resources/templates (`ledger://portfolio`). It supports stdlib `JSON-RPC` 2.0 stdio and Streamable `HTTP` (`ops/project-ledger-mcp-tailnet.sh` binds strictly to `ai-server`'s Tailscale `IPv4`).
- Competing session-receipt storage (originally Wave 4) is retired in favor of `machina` (which owns Work Unit / Attempt / Receipt kernel state) and `homelab` (which owns worktree leases).

All planned Wave 0–8 Project Ledger capabilities and Strategic Unlocks (`U1`–`U5`) are now implemented (`unavailable_capabilities == []` in `state/system-manifest.json`), and all 9 legacy pre-Wave-2 `origin/*` branches have been archived into a verified git bundle (`/central/archive/project-ledger-p02-branch-hygiene-20261031/`) and pruned so `main` is sole authority (`P0.2`).

## Current commands

```bash
ruff check .
ledger validate
ledger sync-github [--check | --dry-run] [--clone-root /central/repos/active] [--force-fetch] [--json]
ledger refresh [--full-scan] [--check-remote]
ledger refresh --no-markdown-mirror [--full-scan] [--check-remote]
ledger compile [--check-remote]
ledger orient
ledger sources
ledger portfolio [--urgent] [--dirty] [--behind] [--remote-ahead] [--cycles] [--lifecycle STATE] [--depends-on PROJECT] [--depended-on-by PROJECT] [--limit N] [--json]
ledger resolve <referent>
ledger show <project>
ledger locate <project>
ledger explain <referent>
ledger review [--approve-candidates] [--decision-id ID]
ledger changes [--since RUN_ID] [--project REFERENT] [--entity-kind KIND] [--change-type CODE]
ledger lineage [--check | --sync] [--merge-from PATH] [--json]
ledger sync-gbrain [--brain-dir /home/prime/brain] [--project REFERENT] [--ingest] [--push] [--prune-shadow-source ID] [--dry-run] [--json]
ledger mcp [--transport {stdio,http}] [--host 127.0.0.1] [--port 3132]
ledger-mcp [--transport {stdio,http}] [--host 127.0.0.1] [--port 3132]
python -m unittest discover -s tests
```

`python -m ledger <subcommand>` and `python build_ledger.py` remain supported entrypoints.

## Reality / proof boundary

- Latest code authority: `main` (sole branch on `origin`; legacy pre-Wave-2 branches archived under `/central/archive/project-ledger-p02-branch-hygiene-20261031/`).
- Generated `state/` is rebuildable projection, not canon.
- The committed Markdown ledger is historical evidence, not proof of current source freshness.
- Homelab owns the deployed provider seam (`project-ledger-watchdog.timer` 15m incremental + `project-ledger-watchdog-fullscan.timer` daily 03:30 UTC); Project Ledger owns source/project schema, identity semantics, and GBrain reality-block projection.
- Live provider proofs on `ai-server` are complete (`docs/work/R0-LIVE-PROVIDER-PROOF-20260919.md` plus October 2026 post-`CONV-001` Wave 1–5 live timers, pre-spawn `machina`/`homelab` preflight gates, and 176-project GBrain page projection).

## Active bounded programme — reality to identity

### R1 — Canonicality + assurance repair

Status: **complete**.

Evidence:

- canonical frontier and execution programme landed;
- operating docs agree with the executable substrate;
- configured CI discovers the provider regression test.

### R2 — Identity walking skeleton

Status: **complete**.

New observable capability:

> Given an exact canonical ID, known path, exact normalized repository remote, operator-approved alias, project-key hint, or display name, return one canonical project, explicit ambiguity, or unresolved.

Automatic identity remains narrower than resolution: only exact normalized repository remotes auto-merge. Explicit identity decisions are durable compiler inputs.

The full multi-source estate fixture (`tests/fixtures/multi-source-estate.json` +
`tests/test_multi_source_estate.py`) is now the primary canonicalization acceptance
environment. It pins the compiler's exact deterministic output for every estate column
(live+mirror+backup, renamed/moved, same-name unrelated, missing remote, divergent
sidecars, inventory-only, inaccessible source, strong vs weak evidence), so canonical
identity cannot silently drift from demonstrated estate behavior.

### R0 — Live provider proof

Status: **complete** (2026-09-19). Evidence: `docs/work/R0-LIVE-PROVIDER-PROOF-20260919.md`.

The demonstrated reality has been ratcheted into a durable regression fixture:
`tests/fixtures/r0-reality-cases.json` + `tests/test_r0_reality_regressions.py`
reproduce the exact canonical project IDs (homelab/white-rabbit/reality-ledger
multi-manifestation merges) and the `the-garden` `PROJECT_KEY_AMBIGUOUS` review ID
from the production proof, so the identity compiler cannot silently drift from
demonstrated behavior.

Ran the deployed homelab Project Ledger watchdog against current `main` (`bf04d7b`)
on ai-server. Result: `observations=132 sources=14 health=ok changed=yes`, run
`run_4c8e9084d4ca23637eac9267`. All 14 sources available; 129 canonical projects from
132 observations; 1 open review item (`the-garden` PROJECT_KEY_AMBIGUOUS). Representative
multi-manifestation merges (homelab, white-rabbit, reality-ledger) and the `the-garden`
ambiguity are captured as candidate fixtures.

Deployment defect surfaced and fixed on the seam: the committed config still listed
three dead roots (`/home/matt/project-ledger`, `/home/matt/GoogleDrive`, `/opt/homelab`)
that aborted the watchdog; removed as a host-specific uncommitted seam edit. The
committed upstream template has now been reconciled with the live host (2026-09-19):
the three dead roots are removed from `ledger_config.json` and marked `[Needs validation]`
in a provenance note (see `docs/work/FUTURE-SPEC-reconcile-ledger-config-template-20260919.md`).

## Stop condition

Do not add broad ingestion adapters, UI, model-first dedupe, portfolio analytics, workflow engines, or heavy incremental machinery while exact canonical identity is still unavailable.

After R0 produces current production evidence, synthesize the next constraint from demonstrated use. Do not automatically start R3 merely because it is next in the design sequence.