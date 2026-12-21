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
