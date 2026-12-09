# Benchmarks

Run:

```bash
python qyrenith.py benchmark --project .
```

The suite contains two classes of public benchmarks:

- **control-plane structural fixtures**: tiny projects, dependency-heavy projects,
  networking, datagen, resources, multi-loader structure, intentionally broken /
  recovery scenarios, and semantic migration scenarios;
- **a real NeoForge golden migration**: `neoforge-1.21-to-1.21.1`, a small
  NeoForge-shaped Java mod using the verified 1.21 / 21.0.167 baseline and
  1.21.1 / 21.1.235 target. Its bounded external porter changes only the
  declared Minecraft/NeoForge version properties. The benchmark executes that
  worker in a temporary copy and checks the exact changed/unchanged files,
  target properties, and `verified_by_doctor=false` contract.

The golden benchmark intentionally does not claim a successful Gradle build in
an offline development environment. Build and final Doctor verification remain
mandatory gates in a real migration.

## Failure-quality / adversarial benchmarks

The v1.1.0 failure-quality report lists these intended fail-closed cases:

- unknown API / missing verified route
- tampered trusted worker
- dirty Git state
- missing migration evidence
- critical feature/integration disappearance
- fake worker SUCCESS claim
- stale build artifact
- unsafe path / project-root escape

In v1.1.0 these eight records use fixed expected and observed STOP values.
They are declarative expectations, not executed adversarial scenarios. Do not
treat their reported PASS as runtime security evidence.

`python qyrenith.py failure-quality` emits the records.
`python qyrenith.py benchmark` includes them alongside the structural fixtures.

## Deterministic replay

`python qyrenith.py replay` verifies both the recorded plan hash and the recorded
plan-context fingerprint. It also recomputes the current decision context from
live audit, version-graph, dependency-lock, and adapter-trust inputs. If the
live context differs, replay is blocked rather than silently continuing from a
stale plan.

## Measured performance baseline

See the [December 8, 2026 v1.1.0 local baseline](benchmark-results/v1.1.0-2026-12-08/README.md) for timings, peak RSS, correctness checks, provenance, and reproduction instructions.
