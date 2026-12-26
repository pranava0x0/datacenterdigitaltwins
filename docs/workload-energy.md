# Workload GPU energy and facility energy

PowerX can inform the GPU component of a workload model. It cannot by itself calibrate the facility model, establish a site's electricity consumption, or convert permitted MW into energy. The current RD110 utilization slider remains an illustrative linear load model. No PowerX coefficient has been applied to any twin.

## Three distinct quantities

| Quantity | Boundary | Intended use |
|---|---|---|
| PowerX `joules_per_output_token`, strict schema v2 | GPU energy across the benchmark deployment divided by generated output tokens | Workload-dependent GPU energy, after matching configuration and reviewing telemetry |
| Provisioned MW | Planned capacity and the planning source's stated equipment boundary | Sizing/capacity scenarios; never a measured kWh series |
| Facility kWh | Electricity measured at a declared site meter over a stated interval | Energy balance, bills, matched IT/facility PUE and validation |

`avg_power_w` is per GPU; `avg_total_gpu_power_w` is deployment total. Shared prefill/decode roles must not have their GPU counts added twice. Output-token energy includes the measured workload's prefill and other GPU activity in that window; it is not a marginal decode-token coefficient. AgentX total tokens can include cached input tokens and cannot replace this output-token denominator.

For a matched workload, GPU energy in kWh is `J_per_output_token × generated_output_tokens / 3,600,000`. That is a conditional estimate when applied beyond the measured run. Establish idle periods and workload mix separately. Do not add idle energy already inside a measurement window twice. Keep CPU/DRAM, network/storage, conversion losses and cooling as separate measured or supported model terms. Only apply PUE to complete, boundary-matched IT energy; multiplying GPU-only kWh by PUE omits other IT. CPU socket/module/rail readings can overlap, and CPU validity is independent of GPU validity.

The [Rubin/GB300 comparison](https://inferencex.semianalysis.com/hardware/vera-rubin-nvl72-vs-gb300-nvl72-agentx-results), Method section, uses assumed all-in provisioned **3.3 kW/GPU for Rubin and 2.12 kW/GPU for GB300**, including CPUs, networking and cooling. These are comparison inputs, not metered electricity and not standalone GPU TDP. Do not add cooling/PUE again to those all-in planning figures. The comparison's workload, denominator and Pareto interpolation differ from the single-turn extracts below.

## Frozen evidence, December 1, 2026

Read the [API export guide](https://github.com/SemiAnalysisAI/InferenceX-app/blob/f0e5a0168d60523f2b2a37c0fd1bbfa9bfd5525e/docs/inferencex-api-examples.md#export-measured-powerx-data) and [live contract](https://inferencex.semianalysis.com/api/openapi.json) before acquiring another version. Our importer is independently implemented with Python's standard library and stores the complete response, current contract and served PowerX page. It requests `powerValid=strictV2`, then independently checks numeric validity/schema flags and exact raw model, single-turn type, 8,192 input and 1,024 output tokens. An as-of query can return older measurements; row dates and curve snapshot dates remain separate.

| Exact raw model | Selected observations | Hardware coverage | GPU count/power scope flags |
|---|---:|---|---:|
| `dsv4` / DeepSeek-V4-Pro | 64 | B200 37; MI355X 27 | 14 |
| `dsr1` / DeepSeek-R1-0528 | 77 | B200 9; H200 22; MI300X 5; MI325X 10; MI355X 31 | 15 |

These are two separate workload selections, not an exhaustive inventory of PowerX. Neither contains GB300, Rubin or MI455X. Neither supplies `total_generation_tokens` or `duration_seconds` for the selected observations, so those extracts cannot independently close the reported energy/token ratio or measurement duration. Preserve the values as upstream-reported measurements, with missingness intact.

For example, observation `440994` reports eight times its per-GPU power as total GPU power, while its mirrored role counts each say 64. The importer flags such differences at greater than 5% or 1 W (whichever is larger), without rewriting the numbers or claiming the upstream measurement is invalid. This threshold is a diagnostic, not metrology uncertainty. Reconcile physical GPU count, collection coverage and aggregation window before fitting.

The retrieved `/pwx` page displays an **Unofficial Deployment** notice, whose official-results link points back to the same hostname. Both the HTML and its hash are frozen. Publisher authenticity therefore remains unresolved despite the supplied domain; do not silently remove this caveat or label the extracts independently validated. API data reuse terms are not established by the app repository's GPL code license. The dataset preserves source links and this status.

## Repeatable workflow and file ownership

```sh
python3 tools/research/powerx.py fetch research/raw/powerx/NEW-SNAPSHOT \
  --model DeepSeek-V4-Pro --raw-model dsv4 --isl 8192 --osl 1024 --as-of 2026-12-01
python3 tools/research/powerx.py replay research/raw/powerx/NEW-SNAPSHOT \
  --output research/datasets/powerx-NEW-SNAPSHOT.json
```

Use a new directory for every acquisition. Fetches are live evidence acquisition; replay is offline and deterministic. A completed bundle has a manifest written last, with request/resolved URLs, actual retrieval timestamps, byte counts and SHA-256 hashes. Failed acquisition leaves an incomplete directory; retain it for diagnosis and retry in a new directory. Replay checks all source hashes and the stored result before publishing a copy. Export destinations inside the evidence bundle (including symlink aliases) are refused. It rejects malformed responses and duplicate selected IDs, preserves full selected rows (including producer/image/configuration/audit metadata), reports metric availability and retains valid empty selections. Never broaden an empty scope silently.

`research/raw/powerx/` owns immutable evidence bundles; `research/datasets/powerx-*.json` owns replayed public extracts; `tools/research/` owns independent research transformations. The existing site builder copies extracts to `downloads/research/`; the existing research queue links them in R4. This keeps research tools outside the physical-model build chain. If a future twin consumes these inputs, explicitly add those inputs and transformations to its build-receipt dependencies before using them.

## Research pilot and acceptance

1. **Source and telemetry review:** resolve the served deployment notice, data reuse terms and flagged count/window mismatches. Obtain producer power audit, sample coverage, integration method, sensor boundary and uncertainty. Strict upstream validity alone does not satisfy these checks.
2. **Matched hardware/workload:** acquire GB300 for RD110/Vertiv 027 or Rubin for RD115 explicitly. Keep model release, token distribution, precision, software image, concurrency, topology, cache/offload and latency SLO fixed. Report unsupported domains instead of transferring a chip-family coefficient. Preserve single-turn versus AgentX distinction.
3. **Calibration experiment:** operators/OEMs can repeat selected configurations with synchronized GPU, rack-PDU and facility meters; nonprofit benchmark maintainers can curate portable workload and provenance records; a public HPC center or government lab can independently repeat the experiment. Add low-load/idle intervals, transitions and realistic workload mixes.
4. **Acceptance:** reserve entire runs/days before fitting; validate GPU energy and total IT/facility closure separately on held-out data. Report residuals, meter uncertainty and coverage against a predeclared tolerance based on sensor accuracy. Publish interpolation limits and unknown terms. Only then replace supported parts of the linear model; do not tune cooling or PUE to absorb unexplained GPU discrepancies.

This pilot advances R4; it does not close R3 cooling maps, R5 electrical topology, or R11 operating-state gaps. No external research assignments or outreach have been sent.
