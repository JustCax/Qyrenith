# Qyrenith v1.1.0 - local benchmark baseline

Date: 2026-12-08. Status: measured, limited-scope baseline; not release certification.

## Provenance
Public tag: `v1.1.0`; tag commit `1bb94e4f12e01a13a83b446c7cb7a480613dd7fa`.
Source: https://github.com/JustCax/Qyrenith/tree/v1.1.0

The direct GitHub and PyPI archive downloads were unavailable. The library's Nov 3 archive labeled 1.1.0 was an older pre-release snapshot, so it was not used as the release baseline. The saved Git archive at `d042002ba02736b255a381aee872ee7663f4bf28` was used as the starting point. The five runtime files were reconstructed from exact tag source/diffs and verified against the public Git blob identities in `runtime-verification.json`. The benchmark, worker and engineering engine directory Git tree identities also match the tag, as recorded in `tree-verification.json`. The seven selected regression modules match the public tag by Git blob identity. The version and citation metadata were restored to their exact tag bytes after the initial release-identity test detected an old archive value. This is a verified runtime and selected fixture reconstruction, not a byte-for-byte reconstruction of the entire tag or installed PyPI distribution.

## Environment
Linux x86_64, AMD EPYC 9V74, CPU quota equivalent to 4 CPUs, 4 GiB cgroup memory limit. Python 3.13.5, Node 22.16.0. No hosted CI or GitHub Actions, no network-dependent builds. No external repository mutations.

## Method
Three sequential independent CLI invocations for each case, using deterministic generated fixtures consisting of 100, 1,000 or 10,000 simple Python modules with a chain of absolute imports. The timing includes CLI startup, process execution and JSON output writing. Memory is GNU time peak resident set size, not summed process-tree memory. Cache state was not controlled; the host is shared and the workload is synthetic. No warmup subtraction. The source-analysis assertion verifies the exact file count and no project execution. Impact validates every transitive dependent against the generated graph. Boundary check verifies entry count and expected status. No claims about real-world complex projects or other environments.

| Workload | Median wall time (s) | Median peak RSS (MiB) | Passing repetitions |
|---|---:|---:|---:|
| builtin | 1.6735 | 117.77 | 3/3 |
| source-100 | 0.7686 | 115.65 | 3/3 |
| impact-100 | 0.7199 | 115.65 | 3/3 |
| boundary-100 | 0.6699 | 115.64 | 3/3 |
| source-1000 | 0.8193 | 115.89 | 3/3 |
| impact-1000 | 0.8199 | 115.64 | 3/3 |
| boundary-1000 | 0.7287 | 115.64 | 3/3 |
| source-10000 | 1.9723 | 135.21 | 3/3 |
| impact-10000 | 1.8706 | 127.21 | 3/3 |
| boundary-10000 | 0.8187 | 121.26 | 3/3 |

## Independent correctness
100-file syntax classification: 50 true positives, 50 true negatives, 0 false positives, 0 false negatives for five repeated syntax-error patterns; not general defect detection.

| Case | Expected | Observed | Result |
|---|---|---|---|
| syntax-classification-100 | `{"FN": 0, "FP": 0, "TN": 50, "TP": 50, "status": "FAIL"}` | `{"FN": 0, "FP": 0, "TN": 50, "TP": 50, "status": "FAIL"}` | PASS |
| clean-source | `"PASS"` | `"PASS"` | PASS |
| transitive-impact | `["b.py", "c.py"]` | `["b.py", "c.py"]` | PASS |
| missing-changed-file | `"UNKNOWN"` | `"UNKNOWN"` | PASS |
| parent-traversal-input | `"UNKNOWN"` | `"UNKNOWN"` | PASS |
| source-file-limit | `"BLOCKED"` | `"BLOCKED"` | PASS |
| boundary-entry-limit | `"BLOCKED"` | `"BLOCKED"` | PASS |
| baseline-syntax-regression | `["a.py"]` | `["a.py"]` | PASS |
| empty-inventory | `"UNKNOWN"` | `"UNKNOWN"` | PASS |
| external-symlink | `["REVIEW_REQUIRED", "FS001"]` | `["REVIEW_REQUIRED", "FS001"]` | PASS |
| source-symlink | `"BLOCKED"` | `"BLOCKED"` | PASS |
| static-analysis-does-not-execute | `["PASS", false, false]` | `["PASS", false, false]` | PASS |
| bounded-success | `"PASS"` | `"PASS"` | PASS |
| bounded-nonzero | `"FAIL"` | `"FAIL"` | PASS |
| bounded-timeout | `"BLOCKED"` | `"BLOCKED"` | PASS |
| bounded-output-limit | `"BLOCKED"` | `"BLOCKED"` | PASS |
| bounded-stdin-closed | `"PASS"` | `"PASS"` | PASS |
| environment-allowlist | `"REJECTED"` | `"REJECTED"` | PASS |

The initial combined measurement command hit the tool wall-time limit after the bounded-nonzero case. Remaining bounded execution and environment-allowlist checks were separately rerun and recorded. This was not evidence of a Qyrenith timeout failure. `logs/bounded-timeout.json` records the successful timeout test, and the script contains the complete reproducible sequence.

## Existing benchmarks and regressions
- Built-in benchmark: 11/11 fixtures, 100/100 reported structural checks, exit 0 in all three measured repetitions. The NeoForge golden worker changed `gradle.properties` only, reported WORKED, and explicitly remained `verified_by_doctor=false`. No real Gradle build or gameplay validation was performed.
- Important limitation: `failure_quality_cases` in the exact v1.1.0 runtime constructs eight expected/observed STOP pairs as hardcoded values. It does not execute those eight adversarial scenarios. Do not count them as independently validated safety tests. The built-in benchmark's fixture-level statuses also include structural checks rather than actual builds for all domains.
- `security-test`: PASS, `recovery-test`: PASS, `git-test`: PASS, `fuzz-test`: PASS (512 generated inputs across reported surfaces; not 512 distinct vulnerabilities).
- Selected official regression group 1: 42 tests, 0 failures, 3.407 s. Group 2 initial run: 127 tests, 1 failure from unreconstructed VERSION.txt metadata; retained in raw logs. After restoring exact VERSION.txt and CITATION.cff (Git blobs `9084fa2f716a7117829f3f32a5f4cef400e02903` and `a153ba4605e9853909c5dfc053cca6c3544ac00a`), the same group ran 127 tests, 0 failures, 10.865 s. Total selected successful regression tests: 169. Not the complete release suite.
- Independent correctness assertions: 18/18 passed. These and the regression/fixture counts are separate and may overlap in functionality; do not aggregate into a single test-count claim.

## Reproduction (manual Linux run)
Obtain the exact public v1.1.0 source archive/tag. Run with GNU time, Python 3.11+ and adequate resources:

```sh
python run_benchmark.py --source /path/to/Qyrenith-v1.1.0 --output ./fresh-results
cd /path/to/Qyrenith-v1.1.0
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 python -m unittest -v tests.test_core_regressions tests.test_performance tests.test_single_walk tests.test_verification_invariants
PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0 python -m unittest -v tests.test_qyrenith tests.test_external_check tests.test_recovery_and_targets
python qyrenith.py security-test
python qyrenith.py recovery-test
python qyrenith.py git-test
python qyrenith.py fuzz-test
```

The performance driver deliberately rejects runtime files that do not match v1.1.0. For a future 1.2.0 comparison, create a separately reviewed harness pinned to the exact candidate runtime and retain the same workload, independent assertions, environment, methodology and raw evidence. Do not compare results across unequal environments without disclosure. For security, replace the hardcoded failure-quality checks with real independently evaluated adversarial fixtures. Add real-world migration, complete release tests, Windows/macOS/Termux testing and matched-agent experiments separately. No OS sandbox, universal migration or AI-agent reliability is certified by this baseline.

## Public evidence bundle

This publication includes the original benchmark driver, all 30 individual measurements, all 18 correctness assertions, the runtime and selected fixture identity records, and selected supporting logs. Absolute local paths in the published measurements and selected logs were replaced with explicit placeholders; numeric measurements and test outcomes were not changed. The complete original log archive is not included in this repository. `ORIGINAL_SHA256SUMS.txt` records the hashes of the original evidence files (including files omitted from this publication); `SHA256SUMS.txt` verifies the files actually published here. The original report is reproduced here with this publication note appended. Checksums establish content integrity relative to known digests, not independent authenticity.

Run `sha256sum -c SHA256SUMS.txt` from this directory to verify the public bundle. The reproduction driver requires Linux and GNU time; no Termux or other platform qualification is implied.
