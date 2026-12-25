# AI newsletter automation

Offline development build 0.1.1 · Python 3.12+ · macOS or Linux with the IANA time zone database

This release runs a fixed fictional Monday morning. It produces a reader preview
and a preliminary Thursday draft. It never contacts a source, starts Ollama, schedules
a process or sends mail. No package installation, account or key is needed.

## Resume the project in local Codex

Start with AGENTS.md and HANDOFF.md. The original governing instructions and full
Phase 1 plan live in OPERATING_INSTRUCTIONS.md and PHASE_1_EXECUTION_PLAN.md.
The current project records and latest private GitHub main replace chat-memory
dependence. Follow the permission boundaries and perform actual target validation.

## First check

Open Terminal in the project directory. The read-only diagnostic checks
available tools, storage, SQLite and India time zone data. On macOS it also reads CPU and memory details.
It does not enumerate models. Review the report before sharing it.

```sh
python3 -I -B -S doctor.py
```

If Python or SQLite is missing, stop and review options before installing anything.

## Run the simulation

For an in-memory run that leaves no demo database, use `python3 -B -m newsletter demo --dry-run`.
To produce local files from the same fixtures, run the following command.

```sh
python3 -B -m newsletter demo
```

Expect six stories, two buffer entries and release_allowed set to false. The
reader files are under runtime/outputs/v0001/preview. Open edition.html locally.
The fictional links are displayed as text to prevent accidental requests.
The internal folder holds evidence, QA and a preliminary draft. Only use a version
with a COMPLETE marker. Run `python3 -B -m newsletter verify` to compare all six
files and the marker against the latest committed demo run. This read-only check
also blocks unexpected files in either output folder. The integrity check cannot
establish the truth of a claim or grant permission to send. Check that the last command succeeded. An older export may
still exist after a failed run. The initial fixture has 285 words including labels and links.

## Maintenance

- Run `python3 -B -m unittest discover -s tests -v` after changes.
- Run `python3 -I -B -S audit.py` before committing. Review the staged diff manually.
- Repeating a run reuses the version for the same payload. A different payload creates
  another version. There is no human approval command in this simulation.
- On a failed run, fix the input, storage or permission problem and rerun. If SQLite
  is corrupt, keep the damaged directory for investigation. Move it aside and replay
  only the supplied fixtures in a fresh folder. Avoid overwriting unique data.
- Only the original offline ZIP includes a local history.bundle. To recover source history in a new
  sibling directory run `git clone history.bundle ../newsletter-recovered` from that
  extracted folder. For current development use the private GitHub main branch. For rollback, inspect
  earlier commits with `git log --oneline` and use a fresh worktree at a reviewed commit.
- Read PROJECT_STATE.md and SECURITY.md before further work. No public deployment.

## Rerun the private edition with llama.cpp

The standalone Qwen3 path accepts a local `llama-server` executable and two local
GGUF files. Use the same verified claim ledger and source snapshots as the previous
trial. The command starts a temporary loopback server for 4B extraction, shuts it
down, then starts and stops a separate server for 8B drafting. Model weights,
binaries, input notes, and drafts belong in the ignored runtime folder.

From the project directory on the configured Mac, choose a new output folder for
each run.

```sh
umask 077
python3 -B -m newsletter.grounded_field_trial \
  runtime/field-edition runtime/field-edition-rerun runtime/field-edition-next \
  runtime/llama-b13368/llama-b13368/llama-server \
  runtime/local-weights/qwen3-4b.gguf runtime/local-weights/qwen3-8b.gguf
```

The run cross-checks the previously reviewed facts and uses 8B to draft the
practical exercises. Review the complete output before any editorial approval.
See the handoff and validation report for the actual Mac results.

## Draft, review and export through the newsletter CLI

Use a fresh job name from the project directory. The draft command uses the
configured Mac's cached release notes, reviewed fact baseline, standalone binary,
and local GGUFs. Run it with `--help` for path overrides.

```sh
python3 -B -m newsletter private-draft mac-private-example
```

In `runtime/private-editions/mac-private-example/`, read `raw-draft.md` against
`draft-ledger.json`, `evidence.json`, and the cached release notes. Copy
`review-template.json` to a separate owner-only file. The reviewer can revise the
exercises and set the status to `reviewed` after independently checking the copy.
Preserve the draft digest. Changes to facts or evidence require a new checked
baseline and draft.

```sh
python3 -B -m newsletter private-export mac-private-example \
  --review runtime/private-editions/mac-private-example/editor-review.json
python3 -B -m newsletter private-verify mac-private-example
```

Open the HTML, text or JSON in the exported version's `preview` folder under
`edition/outputs`. Evidence and QA are in `internal`. The private draft stays
on hold until the review file matches it, and export keeps publication disabled.

To test another approved batch, pass the matching `--cache` and `--baseline`
directories to both `private-draft` and `private-export`. The checked baseline
can include an `exercise_topic` on each story to guide 8B for a different
release. It is checked as part of the staged draft along with the locked claims.

## Collect, rank and review the approved release feeds

Run these explicit commands from the project directory. Each collection makes up
to one HTTPS request per approved GitHub repository, keeps only release metadata
and notes, and reuses cached pages on HTTP 304. The seven-day window is measured
from the batch's recorded collection time in UTC. See [source access](reports/SOURCE_ACCESS.md)
for the allowlist and its access rules.

```sh
python3 -B -m newsletter collect-releases example-batch
python3 -B -m newsletter rank-releases example-batch
python3 -B -m newsletter extract-releases example-intake --batch example-batch
```

Use `--since-batch` with ranking or extraction to skip unchanged notes from an
explicit earlier batch. This comparison does not treat collection as publication.
Use `--max-age-days` on ranking or extraction for an intentional retrospective.
The rank report includes the window, scores, reasons for rejection, and source
URLs. It ranks releases by recency and substantive change signals and keeps at
most one per project. Thin results stay eligible for research. A full private
edition requires at least five independently reviewed source stories.

The live edition prioritizes useful official news from Anthropic, DeepSeek,
OpenAI and ChatGPT, NVIDIA, and xAI and Grok. Lead with product changes students
can understand and use. Use short sentences, explain essential terms, and
preserve the source's scope and qualifiers.

Review the proposed 4B excerpts and the exact cached notes in
`runtime/release-intakes/example-intake/`. Copy the source review template to an
owner-only `source-review.json`. Fill in each reviewed headline, exercise topic,
and claim with the supporting zero-based passage indices from `intake.json`.
Remove stories you decline, preserve the intake digest, and change the status to
`reviewed` after checking the source material. Then run:

```sh
python3 -B -m newsletter review-sources example-intake \
  --review runtime/release-intakes/example-intake/source-review.json
python3 -B -m newsletter private-draft example-edition \
  --cache runtime/release-intakes/example-intake/cache \
  --baseline runtime/release-intakes/example-intake/baseline
```

The draft verifies the curated passages with 4B and uses 8B for the exercises.
Follow the private export instructions above, passing the same cache and
baseline paths to `private-export`. The separate final editorial review still
binds to that specific draft.

## Avoid repeating coverage

Ranking excludes release URLs in the owner-confirmed local publication history.
During extraction, 4B also compares promising suggested passages with
higher-ranked suggestions and recent publication summaries. It removes a
semantic match only when the model identifies the same specific change in
both comparison orders. Unclear results stay in review. The intake records
suppressed passages and the history revision it used. A history change requires
a fresh intake before review, drafting, or export. Coverage is conservative:
the shared-word shortlist can miss paraphrases, and an exact previously covered
release URL is excluded at release level.

Private drafts and exports never add publication history. After an edition has
actually been published externally, record its verified version and actual
timezone-qualified timestamp with:

```sh
python3 -B -m newsletter record-publication my-edition --version 1 \
  --published-at '2026-12-21T08:00:00+05:30'
```

This only writes local history. Use `--publication-history` to select a separate
history database for validation. Use the same path for ranking, intake, source
review, private drafting and private export when testing with a separate file.

## Private scheduling and rolling buffer on macOS

Generate the per-user launchd plist and inspect the current schedule state.

```sh
python3 -B -m newsletter schedule-config
python3 -B -m newsletter schedule-status
```

The agent runs at user-session load and checks hourly. The worker computes the
Monday and Thursday 08:00 deadlines in Asia/Kolkata. An awake Mac can run the
worker while on battery or in use, provided the existing 30% available-memory
check passes.
It refreshes about every twelve hours and checks again near a deadline. A
failed refresh or draft is held for retry. The SQLite publication history
continues to apply when the scheduler ranks sources.

The state shows the primary and reserve due dates, intake IDs, draft IDs, and
which reviews are pending. The reserve excludes primary releases and compares
its 4B suggestions against primary evidence. Slots with fewer than five
eligible stories are marked thin. A distant reserve can hold a preliminary
shortlist from the current freshness window. If any candidate ages out by
the reserve deadline, the intake stays blocked for source approval until a
fresh deadline-based check. Rollover into the primary slot also requires a
fresh check. Finish source review using the listed eligible intake ID. On a
later eligible tick the worker drafts with 4B and 8B. Submit the
separate editorial review through `private-export`, using the cache and
baseline from that slot's intake. The scheduler never exports or sends on
its own.

For a one-shot cached rehearsal, use the same arguments with either
`schedule-config` or `schedule-tick`:

```sh
python3 -B -m newsletter schedule-config --rehearsal my-test \
  --at 2026-12-21T20:00:00Z --batch mac-collection-one --max-age-days 60
python3 -B -m newsletter schedule-status --rehearsal my-test
```

Use a private project location that the background process can access. macOS
may block LaunchAgents from opening a project or its logs in Documents.
The reported plist can be bootstrapped with `launchctl bootstrap gui/$(id -u)`
and the reported path. Unload it with `launchctl bootout gui/$(id -u)/LABEL`,
substituting the reported label. A rehearsal uses a distinct label, recorded
clock, cached batch, and isolated state. It bypasses resource probes only in
that cached test mode. No sleep or power settings are changed.

### Installed worker on the owner's Mac

Use the Application Support copy for scheduled work and the reviews associated
with it. That copy owns the active scheduler state, intake directories,
publication history and prepared editions.

```sh
cd "$HOME/Library/Application Support/AI Newsletter"
python3 -B -m newsletter schedule-status
launchctl print "gui/$(id -u)/com.shabdsinghal.ai-newsletter-private"
```

The installed plist is
`~/Library/LaunchAgents/com.shabdsinghal.ai-newsletter-private.plist`.
The user agent checks at login and at minute 05 of each hour. On an
eligible check it proceeds to the same explicit source and editorial
review gates described above. Its `runtime/schedule/live/state.json`
shows whether it prepared an intake or deferred for memory. The weekly
deadlines remain Monday and Thursday at 08:00
Asia/Kolkata.

From the Documents checkout, run `python3 -B live_review.py` to check the
last completed batch, distinct release links, and approval holds. Add
`--qwen` on an eligible Mac to generate source-bound claim proposals.
The tool leaves source and editorial decisions pending.

The GitHub project remains the source of reviewed code. Deploy reviewed
changes to the worker's `newsletter/` package before asking launchd to
run the new version. Keep the worker's private `runtime/` directory,
which contains its checkpoints, review history, and model files.
