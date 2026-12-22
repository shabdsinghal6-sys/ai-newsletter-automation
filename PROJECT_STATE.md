# Private AI newsletter · 21 December 2026

Permission 001 covered read-only compatibility checks. Permission 002 covers an isolated
Python workspace, architecture, tests using simulated data, records and a private archive.
This is the offline development track. Production stage acceptance remains sequential.
Permission 003 authorizes maintaining the private project repository. Permission 004
authorizes only existing Ollama recovery or official macOS installation and read-only
verification. Network news ingestion, model downloads, unrelated installations, paid
services, background configuration and delivery require separate approval.
No publication is allowed. See HANDOFF.md for the permission scope and migration.

## Stage 1

The supplied execution plan was reviewed. The development environment has Python,
SQLite and Git. The offline probe ran on Linux. Environment reports stay local.
The owner ran doctor.py on the target Mac and supplied the result. Offline prerequisites
passed. The local inference CLI was not found on PATH. Check the existing application,
loopback service and model inventory before considering installation. Model availability,
resource use under inference and power conditions are still unverified. An owner
diagnostic reported substantial free memory at idle and an unreachable local Ollama
server. Permission 004 was approved, but installation has not been verified as done.
No inference was run.

## Development checkpoint 0.1.1

| Stage | Evidence available | Production gate outstanding |
| --- | --- | --- |
| 1 | Linux probe and owner-provided Mac prerequisite check passed | Existing model inventory, memory pressure and power conditions |
| 2 | Private GitHub, main branch, design, initial review | Ongoing review of future changes |
| 3 | Offline registry, 21 fixture rows, ranking and previous-event exclusion | Approved live sources, permitted access, network controls and real dates |
| 4 | Scripted routing, schema rejection, escalation | Commercial licence check for exact weights, matched article benchmarks, memory and heat |
| 5 | HTML, text, JSON, evidence and QA simulation | Human-verified real claims, editorial examples, refinement and length |
| 6 | Fixed clock, eligibility, two slots and gate tests | Real macOS trigger, monitoring, catch-up, notifications and live refresh |
| 7 | Automated tests including rollback, export recovery and restore | Production audit, hardware testing, encrypted recovery and four observed reviews |

The authenticated GitHub account was verified and Permission 003 authorizes a private
project repository. The primary repository is shabdsinghal6-sys/ai-newsletter-automation
on main. Private visibility and push access were verified at creation. Never put exports, environment-specific reports or database files there.
The original execution plan takes precedence over this development summary.

The private main branch received 22 reviewed files in commit a625dd0.
The subsequent offline build passed 44 tests including export verification.
The old ZIP is an earlier checkpoint. Use GitHub main for current files.

## Migration to local Codex

The owner created a local Codex project and asked to migrate the old conversation.
The original two prompts are now in OPERATING_INSTRUCTIONS.md and
PHASE_1_EXECUTION_PLAN.md. AGENTS.md tells the next agent how to resume.
HANDOFF.md contains the actionable conversation history, exact approval boundaries
and local next steps. These files preserve project continuity without a raw transcript.

## Next steps in order

1. Verify Darwin arm64 in local Codex. Clone or open this exact private repo without
   overwriting work, read the handoff and rerun the tests. Under Permission 004,
   locate or install the official Ollama app, verify server/model inventory and
   resource conditions. Ask before new model downloads or other new permissions.
2. Request approval for a narrow source trial after reviewing usage rights, licensing,
   privacy and editorial attribution for each source. No article downloads so far.
3. Keep automatic delivery outside Phase 1. Record errors, rejected stories, edits,
   scheduling misses, resource usage and security findings for every reviewed edition.
   Proposed minimum for a later autonomy review is four consecutive manually reviewed
   editions with no unsupported significant claims, no critical findings, complete
   evidence coverage, no missed deadlines and a demonstrated recovery drill. Meeting
   those targets never changes the approval requirement automatically.

## Mac verification · 21 December 2026

The Mac passes the offline prerequisites and regression suite. Ollama 0.40.17 responds on IPv4 loopback only and lists zero installed models. Model benchmarking awaits approval for a specific download. The local working snapshot was recovered through the private GitHub connector. Native Git clone still requires local authentication.

## Local model check · 21 December 2026

The owner selected Qwen3 8B for primary drafting and 4B for smaller tasks. Both local tags passed a role-specific synthetic inference check, with structured output required for the successful 4B extraction. Real-article benchmarking and integration into the production path remain pending.

## One-release trial checkpoint

Completed the owner-approved private Ollama release trial. Qwen3 4B extracted verified fields and Qwen3 8B drafted one factually supported sentence with a minor readability issue. See reports/VALIDATION.md for the source, checks and limits. Recurring collection and publication remain gated.

## Broader private trial

Completed a five-story private draft from three official releases and verified it against the notes. Publication remains blocked. See reports/VALIDATION.md for selection failures, editorial corrections and next implementation work.

## Cached multi-release rerun

The cached-release CLI now enforces four unique selections per release, filters contributor credits before inference, derives title dates from UTC metadata and separates internal references from reader exports. The same-note Mac rerun passed these four checks. Keep the resulting edition on hold pending claim-level support and editorial review. See reports/VALIDATION.md.

## Claim-level review gate

The cached release trial now stages raw model drafts separately and exports reader copy only from an independently reviewed claim ledger. The same-note Mac rerun and source checks are recorded in reports/VALIDATION.md. Keep the short private edition on hold for owner review.

## Multi-source reading-length trial

Seven official release notes (PyTorch, vLLM, Diffusers, ONNX Runtime, Anthropic Python SDK, OpenAI Python SDK and Transformers) were retrieved using one unauthenticated GitHub Releases API request per project under the reviewed API terms. On Darwin arm64, localhost Ollama ran Qwen3 4B and 8B sequentially and reported zero loaded models after generation. Extraction returned 28 passages, including noise. The raw draft had 17 stories and 878 story-body words, missing the requested structure and length. Independent editing produced seven source-checked stories and 1,030 reader words excluding source links (about 5.2 minutes at 200 words/minute). Practical suggestions are labeled separately. Drafts and evidence remain private under runtime/field-edition. The automated draft failed editorial acceptance; the reviewed copy meets reading length. Next checkpoint is tighter model output validation and independent editorial approval before publication.

## Seven-source full-length rerun · 21 December 2026

Completed a seven-source baseline rerun on the Mac using Qwen3 4B and 8B via local Ollama. The 817-word raw draft missed length and factual acceptance. Independent claim review and editing produced a seven-story, 1,121-word edition (5.6 minutes at 200 words/minute) in ignored runtime/field-edition-rerun. See reports/VALIDATION.md. Review the private edition before any approval; no recurring collection or publication was enabled.

## Standalone Qwen3 full-length rerun · 21 December 2026

The private cached-release trial now has a standalone llama.cpp path on the Mac with local Qwen3 4B and 8B GGUF copies. The repeatable command is in README.md. The same seven sources produced a 1,285-word assembled raw draft and a 1,248-word reviewed draft with eleven source-checked factual sentences. Both live under ignored runtime/field-edition-qwen-direct. The trial uses locked factual coverage and model-written exercises. The existing Ollama service is optional for this path. See reports/VALIDATION.md for runtime evidence, editorial changes and remaining boundaries. Owner editorial approval remains pending.

## Integrated private newsletter commands

The standalone Qwen3 Mac runner is now reachable through the main newsletter CLI.
See README.md for `private-draft`, `private-export` and `private-verify`.
The Mac test mapped eleven claims with 4B and drafted seven stories with 8B.
Pending and mismatched review decisions blocked export. The approved private-only
review produced a 1,248-word edition and passed export verification. See
reports/VALIDATION.md. The preview remains subject to owner editorial approval
before any publication.

## Workspace audit and refreshed sources

The Mac runtime, model digests, fixture dry run and prior private export checked
out. Shared files matched private GitHub main before these changes. The unused
local trial file is archived under ignored runtime. Native Git authentication
remains outstanding. The project is a local source snapshot maintained through
the GitHub connector.

All seven latest release notes were unchanged on refresh. The main CLI passed an
end-to-end test using the next stable note from each of the same projects. The
October 27 to December 18 retrospective has seven stories, eleven independently
checked claims and 1,340 words. The gate blocked pending and stale decisions,
then read-only verification matched the reviewed export to SQLite. See
reports/VALIDATION.md for source versions and local paths.

Next up is a bounded repeatable acquisition and ranking workflow with per-source
permissions, freshness checks, and deduplication. The tested path still starts
from editor-curated evidence. Later gates include model license and representative
quality and resource benchmarks, a macOS schedule with missed-run recovery and
rolling reserve, a production recovery exercise, and the four owner-reviewed
editions required by the plan. Automatic publication is outside Phase 1.

## Repeatable collection and ranked intake

The seven approved GitHub Releases feeds have explicit collect, rank, extract
and source-review commands in README.md. The collector snapshots bounded pages,
reuses validated cached responses, and leaves the prior complete batch in place
on a failed collection. Ranking applies a UTC freshness window, exact identity
and content deduplication, an optional prior-batch comparison, and deterministic
recency and substance scores. Actual publication history and semantic
cross-source deduplication remain separate work.

The Mac test found three projects within seven days and used a labeled 45-day
retrospective for full edition validation. All seven conditional requests
returned 304. A comparison against the prior batch returned no unchanged
candidates. The 4B and 8B workflow produced a reviewed, SQLite-verified
seven-story private edition with eight checked claims and 1,259 words. The
claim review and final editorial review remain required. See reports/VALIDATION.md.
Recurring scheduling, buffer freshness, and delivery remain outside this change.

## Semantic duplicate and publication history filtering

The seven-source workflow now checks an owner-confirmed local publication
history and compares 4B evidence suggestions against shortlisted changes.
It keeps uncertain matches in review and rejects decisions based on a stale
history snapshot. Private previews do not enter publication history. See README.md
for the explicit record-publication command and the isolated test history option.

On the Mac, an isolated history filtered an exact release and a differently worded
previously covered change. Local 4B extraction and 8B drafting produced a
five-story private edition with five source-checked claims and 1,102 words after
review. SQLite verification, the release audit and all 64 tests passed. No
actual publication history was created or updated. See reports/VALIDATION.md.

## macOS preparation and rolling reserve

The private scheduler is implemented as a per-user launchd tick with a saved
refresh checkpoint, missed-run recovery, idempotent drafting, and separate
primary and reserve slots for Monday and Thursday at 08:00 Kolkata time.
Resource and freshness checks gate scheduled work. Claims and editorial
approval remain explicit, and the worker never exports or publishes on its own.

A native launchd rehearsal on the Mac recovered a missed refresh and ran local
4B and 8B for five primary and five reserve stories. The 1,151-word primary
preview passed integrity verification after independent review. Its reserve
remained preliminary. Rollover restaged the upcoming slots and required fresh
review. The Documents checkout triggered macOS privacy controls, so native
tests ran from a private staged copy. The rehearsal agent was unloaded and
recurring operation still needs an accessible project location. See README.md
and reports/VALIDATION.md for the config, actual results, and private paths.

## Recurring Mac worker enabled

The active per-user LaunchAgent now starts the owner-only worker in
`~/Library/Application Support/AI Newsletter` at login and checks at minute 05
each hour. This replaces the protected Documents path for background work.
Run scheduler status, source review and final private export commands from
the installed worker for its active intake IDs. Its `runtime/` owns the
schedule, reviews and publication history.

Native launchd execution succeeded from the installed location. Its first
live tick deferred according to the AC and idle checks. A timed private
rehearsal used 4B and 8B, held the edition for the required source and
editorial reviews, and verified the reviewed SQLite export. The rehearsal
agent was removed from launchd and recurring private preparation remains
enabled. See reports/VALIDATION.md for the verification evidence.
