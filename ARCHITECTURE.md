# Design

A single Python process accepts an explicit command and exits. The standard library
provides SQLite, structured data, escaping, time zones and tests. The fixture mode
runs wholly offline. The private cached-release mode starts temporary llama.cpp
processes on loopback. Run either mode from a trusted local folder.

## Trust boundaries

1. Offline fixtures in a fixed directory cross a bounded JSON parser. An explicit
   registry allows only fictional HTTPS hosts. Reject unknown keys, ambiguous dates,
   unsafe links and unsupported source classes. Keep reasons without logging raw text.
2. Rank eligible events using transparent scores. Group by event and compare independent
   sources. Check the entire candidate set before a release can be approved.
3. Test model routing against scripted responses. Only approved statement identifiers
   survive the selection step. Models cannot choose URLs, change the registry, write
   files or grant approval. Editorial templates reference a curated evidence ledger.
4. Treat the database as canonical. Transactional writes store status, provenance and
   document versions together. Rebuild export files from the committed snapshot.
   A private local folder separates reports from reader previews.
5. Production will require a reviewed acquisition adapter, evidence review, measured
   local model selection and an availability trigger. Only then validate four manually
   reviewed issues and recovery on the target machine. There is no autonomous delivery.

## Constraints

The business target is Monday and Thursday at 08:00 Asia/Kolkata. No sleeping Mac can
guarantee a deadline. A preliminary issue can be too thin and must then be flagged.
Freshness takes priority over filling a buffer. A final release after a factual change
requires a fresh review. Multi-source agreement cannot establish ground truth.

## Private cached-release pipeline

The newsletter CLI runs `private-draft`, `private-export` and `private-verify`.
A project lock serializes draft and export work. Drafting validates the seven
cached official releases and reviewed baseline, loads Qwen3 4B to map claims
to exact source passages, then loads Qwen3 8B to draft the exercises. Each
loopback server exits before the next stage. The draft is held in its own job folder.

A reviewer checks the exact staged draft and can refine exercises in a decision
bound to the draft digest. Export rechecks the source identity and claim references,
then saves a SQLite snapshot and writes HTML, text, JSON and separate internal
evidence and QA. Private verification compares those files with the committed
snapshot and completion marker.

## Approved release collection and intake

The explicit collector snapshots the seven configured GitHub release pages.
It requests each page serially and reuses a complete prior page on HTTP 304.
A complete-batch pointer advances only after every response is saved.
The local ranker uses the batch timestamp in UTC, rejects future and stale
rows, resolves exact duplicate identities and fingerprints, and retains at
most one release per project. An optional earlier batch filters unchanged notes
without treating a previous collection as a published edition.

The intake asks Qwen3 4B to propose passage indices from the ranked releases.
An independent source review chooses facts and cites exact excerpts before
preparing the private baseline. The drafting and export review remain separate.

## Semantic and historical suppression

The private publication database records verified edition source URLs and factual
summaries only after an explicit publication record command. Ranking excludes
recorded release URLs before enforcing one release per project. Intake compares
shortlisted 4B suggestions against prior retained suggestions and summaries
from a bounded recent publication window. The same local 4B model checks both
comparison orders. It cannot publish, write records, or approve claims.

Suppression decisions and the publication URL-set fingerprint travel with
the intake. Source review protects against reinstating suppressed passages.
Drafting and export check that the history snapshot behind a ranked intake is
still current. Synthetic and live publication histories use separate paths.

## macOS preparation worker and rolling reserve

A per-user launchd calendar trigger calls a single private scheduler tick
from the project directory. It defers work until power, idle time and memory
permit. State records the two upcoming Kolkata deadlines, the last attempted
refresh, a resumable collection and intake checkpoint, and the current draft
or recorded hold for each slot. Atomic state plus the shared project lock
protect runs from overlap. A repeated tick reuses finished work. Collection
retries are separate from editorial draft retries.

The primary and reserve are planned from the same checked batch with separate
freshness cutoffs at their deadlines. The reserve excludes primary release
URLs and known-same suggestions. Source and final editorial approvals remain
explicit. A rollover flags missed deadlines, refreshes reserve evidence before
using it as primary, and rebuilds an upcoming reserve. No scheduler state
grants publication authorization.
