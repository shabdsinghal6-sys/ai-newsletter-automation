# Decision log

## 2026-12-21

- Approved scope follows Permissions 001 and 002. Keep simulated work isolated.
- Use a local Git repository with no remote. A Git bundle preserves history in the
  release without distributing executable hooks, local configuration or personal details.
- SQLite transactions suit one local writer. A server adds maintenance without a
  measured concurrency need. No third-party Python packages are required.
- Use strict JSON fixtures for reproducible tests. XML and live HTML need separate
  parser and access-policy reviews. Never assume permission from public visibility.
- Keep scheduling and model interactions as simulations until their hardware,
  legal, security and quality gates are verified. All test results refer to fixtures.

## Simulation parameters, open to revision

- Six main items and two reserve items demonstrate the buffer. Never withhold
  important news merely to pad a future edition. The 7-day age limit, 2-hour
  freshness window, 200 words per minute estimate and 4096 MiB eligibility example
  are provisional test settings. Real resource thresholds need hardware measurements.
- Five editorial ratings in order cover novelty, importance, technical value, reader
  relevance and impact. The score adds recency and evidence breadth, then a small
  category adjustment. Scores and event identifiers are hand-authored. No semantic
  duplicate detection or automated truth assessment is claimed.
- Source links use reserved example domains. Offline preview labels remain visible.
  Approval states are a pure function under test. No command promotes a real issue.

## Private repository

Permission 003 supersedes the initial local-only version control decision.
GitHub main is the primary source. Start it with a reviewed snapshot so the original
machine-specific diagnostic stays in the private offline archive. The original two
offline commits are preserved there. No licences, external workflows or collaborators
were added. Keep the repository private. Never force-push the offline branch over main.

## Standalone private edition integration

Keep the fixture and cached-release workflows under the same CLI. Use separate
per-job private stores for reviewed editions. Share the existing snapshot,
rendering and integrity-verification code. A first-pass draft remains available
for review, and an explicit decision bound to its digest gates preview export.

## Collection and ranking scope

Use an explicit seven-source GitHub Releases snapshot, eligibility and ranking
stage. Keep the standard freshness window at seven days and require an explicit
wider window for retrospectives. Provide previous-batch suppression as a
comparison only. An earlier collection does not grant publication status.
Keep model passage suggestions and both editor decisions in the local workflow.

## Local scheduling and rolling reserve

Use a per-user launchd check with the publication calendar computed in the
worker's Asia/Kolkata timezone. Persist preparation progress in the private
workspace and resume on the next eligible tick. The next slot is a separate
reserve with deadline freshness checks and deduplication against the primary.
Keep the reserve review and any subsequent publication decision independent.

## Installed Mac scheduler location

Deploy the reviewed worker to an owner-only application data directory at
`~/Library/Application Support/AI Newsletter`. Store the active runtime, private
reviews, model weights and publication history alongside the worker there.
Register a per-user LaunchAgent in `~/Library/LaunchAgents`. This keeps
background access scoped to the worker's own files and resolves the macOS
Documents privacy blocker without changing privacy settings.
