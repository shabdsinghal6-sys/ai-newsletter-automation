# Offline validation · 21 December 2026

The Linux x86_64 workspace ran Python 3.12.16 and SQLite 3.55.0.
The command `python3 -B -m unittest discover -s tests -v` exercised 44 cases.
The complete captured output is in tests.txt. The fixture walk produced 6 main
stories and 2 separate preliminary stories. The main preview contains 285 words
including labels and links. Its QA state blocks release.

On the original 0.1.0 build, fifty sequential in-memory simulations in one warm process had a median elapsed time
of 2.61 ms and a maximum of 4.91 ms. These timings exclude startup, persistent disk
writes, network acquisition and model inference. They cannot predict Mac performance.

The release scan first rejected a local diagnostic import, which was reviewed and
added to the local module list. A second run passed. No new package was installed.
The tests cover source restrictions, invalid dates and conflicting numbers, simulated
routing failures, concurrency exclusion, interrupted export, rollback, restoration,
corruption detection and approval invalidation. A simulated sleep flag only checks
decision logic. No live provider, scheduler, private source or real model was exercised.

Version 0.1.1 adds read-only verification of the latest export, database foreign key
checks, and missing timezone and database failure simulations. The Mac query test
uses a mock. It cannot certify a particular machine. See tests.txt for the rerun.

## Mac verification · 21 December 2026

All 44 offline tests passed on Darwin arm64 with Python 3.14.7. The release scan passed on 26 files. The dry run returned six fictional stories and two reserve entries with release blocked. No real inference was exercised.

## Local model check · 21 December 2026

Ollama 0.40.17 served both Q4_K_M tags on loopback. On a fictional release of Finch offline editor 2.7, qwen3:8b drafted one accurate sentence. qwen3:4b exceeded the 80-token cap on plain extraction. On retry with a JSON schema, its parsed result exactly matched the expected version. The tests used sequential requests, 2048-token contexts, temperature zero and immediate unloading. This single fixture does not establish editorial quality.

## Single-release private trial · 21 December 2026

One unauthenticated request retrieved the official Ollama v0.40.25 release dated 19 December via GitHub's public releases API. GitHub documents public read access and limits excessive use under section H. This approval covered one private trial. Source: https://github.com/ollama/ollama/releases/tag/v0.40.25 . Access references: https://docs.github.com/en/rest/releases/releases and https://docs.github.com/en/site-policy/github-terms/github-terms-of-service#h-api-terms .

On the Mac, Qwen3 4B extracted the requested change and tag into JSON. Both matched the source exactly. Qwen3 8B drafted from those checked fields. Manual comparison confirmed the version, sign-in behavior and headless Linux qualification. The draft retained the internal cmd label, a readability issue. Both models stopped normally and Ollama reported zero loaded afterward. Raw inputs and outputs stayed in the ignored local runtime folder. This targeted test did not evaluate independent story selection, full-edition quality or recurring collection. Resume with broader validation only within a separately approved source scope.

## Multi-release private edition trial

The bounded Ollama releases feed returned 25 records. Three stable notes dated December 14–19, 2026 entered the trial. Local Qwen3 4B selected 20 source passages and exceeded the requested four-per-note cap on one release, including contributor credits and dependency housekeeping. Qwen3 8B grouped the evidence into five distinct stories. The first draft invented an issue date range, leaked evidence IDs into reader copy, and blurred download size with model size. Source review corrected these issues and restored the later Clef platform update. Private HTML, text, JSON, original model draft and evidence remain under runtime/broader. The reviewed intro and story bodies total 274 words. Hold publication for reading length, narrow coverage and human approval. All models unloaded. Next implementation work is deterministic candidate limits, contributor filtering, source-derived dates and exclusion of internal IDs from reader text. This trial grants no recurring collection permission.

## Cached multi-release rerun

Reused the original private cache, three stable notes v0.40.23 through v0.40.25. Four passages per release (12 total, previously 20), zero contributor credits, five stories. The title used UTC release dates December 14–19, 2026. Reader exports contained public source links and no internal evidence IDs. Ollama showed zero models loaded afterward. All 47 automated tests and the heuristic audit passed. Editorial review blocked release: the Clef story omitted its size/architecture evidence index, the Linux sign-in item implied a user option, and the tokenization story asserted unsupported reliability gains. The draft is also below the reading-length target. Preserve raw artifacts privately in runtime/broader/fixed.

## Claim-level review gate

Reran Qwen3 4B extraction and Qwen3 8B drafting locally on the same three cached December 14–19 notes. Twelve passages, five reviewed stories, zero loaded models at generation completion. Reviewed subject, preview, introduction, five headings and thirteen body sentences against release passages and metadata. Removed unsupported reliability and efficiency claims, retained automatic headless Linux sign-in behavior, and linked Clef architecture, default download size and platform chronology to their specific passages. Corrected Nemotron download wording and discarded a redundant recap. Raw model output failed independent review. The reviewed export requires a separate trusted ledger; programmatic checks bind passages to the cache, while semantic judgments still require review. All 48 tests and release audit passed. Reading length and owner approval remain open.

## Multi-source reading-length trial

Seven official release notes (PyTorch, vLLM, Diffusers, ONNX Runtime, Anthropic Python SDK, OpenAI Python SDK and Transformers) were retrieved using one unauthenticated GitHub Releases API request per project under the reviewed API terms. On Darwin arm64, localhost Ollama ran Qwen3 4B and 8B sequentially and reported zero loaded models after generation. Extraction returned 28 passages, including noise. The raw draft had 17 stories and 878 story-body words, missing the requested structure and length. Independent editing produced seven source-checked stories and 1,030 reader words excluding source links (about 5.2 minutes at 200 words/minute). Practical suggestions are labeled separately. Drafts and evidence remain private under runtime/field-edition. The automated draft failed editorial acceptance; the reviewed copy meets reading length. Next checkpoint is tighter model output validation and independent editorial approval before publication.

## Seven-source full-length rerun · 21 December 2026

Reused seven official release snapshots from PyTorch, vLLM, Diffusers, ONNX Runtime, Anthropic's Python SDK, OpenAI's Python SDK and Transformers. The published dates span November 12 through December 18, 2026 UTC. These public snapshots were previously collected through the documented GitHub Releases REST API under GitHub's API terms. The rerun retrieved no new release material. The story angles were fixed for this comparison, so this does not measure unguided story discovery.

The Mac ran Qwen3 4B extraction (10 selected source passages across seven notes) and Qwen3 8B drafting (one structured call per story) through /Applications/Ollama.app on 127.0.0.1:11434. The raw output had seven sections and 817 words in headings, claims and exercises. It missed the length gate and contained unsupported inferences, including applying torch.load to saving archives and attributing a stability rationale to the Transformers quantization change. Independent editing checked the seven headings, coverage metadata and 11 factual sentences against the cached notes. Practical exercises are labeled and carry no claimed test outcomes. The reviewed edition is 1,121 words including headings and excluding links, about 5.6 minutes at 200 words/minute. Ollama reported zero models loaded after generation. All 48 regression tests and the heuristic audit passed.

The raw draft, reviewed edition, claim ledger and source passages remain in ignored runtime/field-edition-rerun. The reviewed edition meets the reading-time target and remains pending owner approval. Standalone automated drafting quality remains open.

## Standalone Qwen3 full-length rerun · 21 December 2026

Reran the same seven official release snapshots from the full-length baseline. There was no new source retrieval. Verified the official Apple Silicon llama.cpp b13368 archive against its GitHub release SHA-256, and copied both existing Q4_K_M GGUF files into project-local storage with matching model digests. Standalone llama.cpp ran the models through separate authenticated IPv4 loopback listeners on the Mac. The program stopped the 4B server before starting 8B and stopped 8B before export. No requests went to the Ollama API and the existing Ollama service was not altered. The app, archive, and weights are not deployed or tracked by Git. Upstream binary: https://github.com/ggml-org/llama.cpp/releases/tag/b13368 .

Qwen3 4B mapped the eleven previously reviewed claims to passages from the same notes. Release identity and exact passage text were compared with cached originals. Qwen3 8B wrote the exercises in seven sections. The assembler supplied the factual release sentences from the reviewed ledger so the draft could not paraphrase them into unsupported coverage claims. Bounded drafting retries and edition word-count checks were exercised. The assembled raw draft was 1,285 words (6.4 minutes at 200 words/minute). Verified all eleven factual sentences, seven headings, and UTC date range. Reviewed the exercises independently and adjusted practical methodology, including measuring ONNX session initialization rather than boot, testing stream consumers separately, and keeping the Transformers quantization settings fixed across package versions. The reviewed edition was 1,248 words (6.2 minutes). Both drafts, evidence and review ledger are private under runtime/field-edition-qwen-direct. All 51 tests and the release audit passed. This covers drafting around pre-reviewed facts; free-form factual drafting and unattended publishing remain unverified.

## End-to-end private pipeline on the Mac

The main CLI ran the same seven cached releases through standalone llama.cpp.
Qwen3 4B matched all eleven required claim references. Qwen3 8B drafted exercises
for all seven stories. The staged draft was 1,285 words, and both llama.cpp model
processes shut down. The draft, cached evidence and claim mappings matched the
previous independently reviewed run. After rechecking the inputs and exact draft,
the editorial exercise revisions were applied to the current review digest.

Pending and stale review files were rejected without creating an edition store.
The reviewed run exported HTML, text and JSON with 1,248 reader words (6.2 minutes
at 200 words/minute). Read-only verification matched all six preview and internal
files against the SQLite snapshot and completion marker. HTML contained seven
approved source links and omitted internal evidence references. The snapshot
kept release_allowed false. All 53 automated tests and the release audit passed.
No source fetch or Ollama inference was used. Private Mac output remains under
runtime/private-editions/mac-pipeline-test.

## Workspace audit and previously untested release batch

Verified the Apple Silicon llama.cpp binary, archive and both GGUF digests against
the recorded values. The previous reviewed SQLite export verified again, and the
fictional dry run completed. On the incoming GitHub main checkpoint, 33 shared
files matched their local Git blob IDs exactly. The only extra project file was
an obsolete independent experiment, archived in the ignored runtime directory.
GitHub confirmed private visibility. Native git still could not authenticate
noninteractively. The working directory remains a source snapshot, and the
parent-level doctor.py copy matches the project copy. Raw notes, weights, logs,
decisions, drafts, and database exports remain local.

Refreshed the latest release of each of the same seven approved projects using
one public API request per project. All tags and note bodies were unchanged.
One additional bounded release-list request per project supplied the next stable
note, previously untested here. The retrospective used PyTorch 2.15.0, vLLM 0.34.0,
Diffusers 0.42.1, ONNX Runtime 1.30.1, Anthropic Python SDK 2.22.0, OpenAI Python
SDK 3.74.0, and Transformers 5.27.0. Their release dates span October 27 to
December 18, 2026 UTC. The newest releases were checked separately, rather than
presenting this older batch as new releases.

Prepared a new source-checked baseline for these notes, including per-story
exercise topics. On the Mac, standalone Qwen3 4B matched all eleven source
references and 8B drafted seven sets of exercises. The draft contained 1,312
reader words. An independent review checked all claims, headings and dates again
and revised the exercises. Pending and stale decisions blocked export. The
reviewed edition contains 1,340 reader words (6.7 minutes at 200 words/minute).
All reader and internal files verified against SQLite. All seven HTML source
links point to the intended notes, files are owner-only, and both model processes
shut down. The offline test suite passed 54 tests and the release audit passed.
The private edition and review materials are under
runtime/private-editions/fresh-source-test. Publication stays disabled.

## Repeatable seven-source collection and ranked Mac edition

The bounded collector fetched one public release-list page from each approved
repository into the private Mac workspace. A second run sent cached ETags and
received seven HTTP 304 responses. Ranking the repeat against the first batch
at 45 days suppressed 29 unchanged eligible release records and returned zero
candidates. Tests exercised malformed identity, prereleases, future timestamps,
the exact freshness boundary, repeated and conflicting tags, cross-source exact
content duplicates, revised notes, ranking stability, and interrupted collection.

On the first batch, the default seven-day window found three eligible projects.
An explicit 45-day retrospective retained seven, skipped 22 stale records and
ranked the selected releases by recency and substance. Qwen3 4B proposed excerpts
for each ranked release. Pending source review did not create a claim baseline.
The first drafting attempt stopped on claim mapping with the full candidate
pool. Using only editor-cited passages isolated the remaining disagreement over
a redundant Transformers reference. The editor narrowed that claim to a single
directly supporting passage. Both gates stayed in effect.

The final Mac run mapped eight claims with Qwen3 4B and drafted exercises with
Qwen3 8B through standalone llama.cpp. The raw edition had 1,231 words. A pending
review and a wrong draft digest each blocked export. The final independently
reviewed preview had seven stories, eight checked claims and 1,259 words
(6.3 minutes at 200 words/minute). The SQLite export verification passed, both
model processes stopped, and release_allowed remained false. The prior private
exports also verified. All 59 automated tests and the release audit passed.
The local output is runtime/private-editions/mac-ranked-review. Raw pages and
review material are in ignored runtime folders.

## Semantic duplicate and publication history validation

Used the existing 45-day Mac batch from the same seven approved sources and
a separate synthetic publication-history database. The default history was
untouched and there was no delivery. Default ranking retained seven projects.
The test history excluded two exact eligible release rows, removing one project
from the ranked shortlist. Qwen3 4B then suppressed a selected OpenAI SDK change
as a paraphrase of a simulated earlier publication, leaving five projects.

On initial probes, issue/commit citation formatting and cross-repository framing
caused the conservative comparator to retain some known repetitions. The final
comparator checks both orders, strips citation formatting and uses the named
upstream product for cross-source comparisons. A standalone 4B probe matched a
synthetic cross-source paraphrase and retained a distinct, closely related
Diffusers change. The final intake exactly reproduced the decisions used for
the edition. The algorithm uses a bounded term shortlist and recent-history
window, so this does not establish recall for all paraphrases.

A separate isolated rehearsal recorded seven URLs from an integrity-verified
private export and added zero on repeat. Tests covered already-published
filtering before the per-project limit, missing and stale review decisions,
history changes after intake, attempts to reinstate a suppressed passage, and
semantic disagreement. The adaptive five-story length budget met the existing
edition-level word gate after the initial per-story budget blocked a short
exercise. On the Mac, Qwen3 4B mapped five checked claims and Qwen3 8B drafted
a 1,045-word edition. Independent review produced a 1,102-word private preview
(5.5 minutes at 200 words/minute). SQL export verification and all 64 tests
passed, as did the release audit. Both model servers shut down and
release_allowed stayed false. See runtime/private-editions/mac-history-review
and the ignored release intake and test history directories.

## macOS scheduler and rolling reserve rehearsal

The generated live plist passed plutil validation. A one-shot user launchd
probe from the Documents project was blocked by macOS. Logs showed a denied
stdout open, and a second probe with temporary logs reached the Documents
privacy prompt for Python. The diagnostic jobs were unloaded without changing
privacy settings. A project-only staged copy in a private temporary directory
ran successfully as a real user LaunchAgent. It used existing GGUFs and
standalone llama.cpp, cached official release notes, and an explicitly simulated
clock/window. The production resource probes were checked separately on the Mac.
The overnight clock changes and missed deadline scenarios were rehearsed with
inputs, without forcing the machine to sleep or changing its clock.

The first native tick prepared five eligible Thursday candidates and six
Monday reserve candidates, with no shared release URLs. Two independent
source reviews selected five stories in each slot. The next native tick was
set beyond the scheduled refresh and recorded missed_refresh_recovery. Both
slots ran Qwen3 4B to map claims and Qwen3 8B to draft exercises. The primary
draft mapped six claims and contained 1,133 words. The reserve mapped five
claims and contained 1,137 words. Both held for editorial review. The export
command blocked both pending review templates. After independent primary
editorial review, its 1,151-word private preview matched the SQLite snapshot.
The reserve remained a preliminary draft.

Replaying the same native tick retained the sequence number and the same two
draft jobs. The scheduler then ran with a clock past the Thursday deadline.
Monday rolled forward to primary and the following Thursday became the reserve.
The worker refreshed both intakes and required source review again. Private
state and read-only verified output were preserved under
runtime/schedule/rehearsal/mac-native-results. All 67 tests and the release
audit passed. Tests exercised idle/resource deferral, a failed collection,
backoff and resumption, deadlines, and reserve freshness. The one-shot
LaunchAgent was unloaded. A recurring agent from the Documents checkout was
not enabled. No real publication history, privacy settings, or delivery changed.

## Recurring Application Support deployment

Installed the worker at `~/Library/Application Support/AI Newsletter` with
owner-only access. The deployed package, configuration and fixtures matched
all 18 source files copied from the reviewed project. Both reused GGUFs
matched their recorded digests. Installed and enabled the per-user
`com.shabdsinghal.ai-newsletter-private` LaunchAgent in `~/Library/LaunchAgents`.
The installed plist passed plutil validation and matched the generated file.
launchctl confirmed the installed working directory, enabled state and hourly
calendar with minute 05. The first live invocation exited successfully and
wrote its state under the new location. It deferred collection and inference
because AC and idle requirements were unmet on that tick.

A separate rehearsal agent ran in the installed worker with cached approved
sources and an isolated clock and state. It staged five primary and six
reserve candidates. Pending source review failed closed. After the exact
source passages were reviewed, a calendar-only rehearsal fired at 15:51 IST
and exited successfully. Qwen3 4B mapped six checked claims and Qwen3 8B
drafted five stories. Both model servers shut down. Pending editorial review
blocked export. The final 1,151-word private preview matched its SQLite
snapshot. The rehearsal agent was unloaded after the test. The live agent
remained enabled. All 67 automated tests and the release audit passed.

The additional live tick also exited successfully and deferred under the
normal power and idle gate. A targeted launchd power probe reported battery
power, and the battery registry showed no connected external source at that
check. Both temporary test agents were unloaded. The recurring job remained
enabled and the tested 4B/8B edition remains private in the installed worker.
The fresh live collection will start on an eligible normal tick.

## December 23–24 live verification

The scheduled-000001 manifest reports seven fetched sources.
Its primary and reserve intake templates remained pending at three
and two candidates. Following rollover the latest verified live refresh,
scheduled-000004, had two primary candidates and no reserve candidates.
Both slots were thin. The 24 GiB Apple M5 Pro rejected the installed
Qwen3.8 27B NVFP4 MLX model with 17.3 GiB available after overhead and
18.1 GiB required. The local 4B extraction and 8B review-question runs
completed successfully. The resulting private worksheet remains pending.
