# CSE 220 Final Project — HYBRID Prefetcher

Built on top of [Scarab](https://github.com/litz-lab/scarab) (`lab4b-prefetch`) with no changes to the simulator C/C++ source.

## Method

**HYBRID** combines Scarab's existing `STREAM` and `STRIDEPC` prefetchers on the **Golden Cove** baseline (`src/PARAMS.golden_cove`), retaining its stock LLC stream prefetcher:

- **L1D (`DCACHE`):** `STREAM` -> fills `DCACHE` (default stream settings: 16 buffers, length 16, degree 2, start distance 1, train count 4)
- **L2 (`MLC`):** `STRIDEPC` -> fills `MLC` (256-entry table, cache-line-indexed, degree 2, distance 16, start distance 4)
- **LLC (`L1`):** `STREAM` -> fills `LLC` (unchanged from Golden Cove)

This configuration achieves **+4.70% geometric-mean IPC** (`1.0470×`) over Golden Cove across 36 SPEC17 benchmarks (106 Top3 SimPoints) within a **164 KiB** hardware metadata budget.

## Build

Clone with submodules and build the memtrace simulator (no Intel PIN required):

```bash
git clone --recurse-submodules https://github.com/URRealHero/CSE220-Final-Project.git
cd CSE220-Final-Project
./project/build.sh 4
```

Or build inside the provided Ubuntu 20.04 Docker environment:

```bash
docker build -t cse220-prefetch .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/work" -w /work \
  cse220-prefetch ./project/build.sh 4
```

(If you already have the standard Scarab environment with Intel PIN, `cd src && make` also works as usual.)

## Run

### Reproduce full SPEC17 results (`scarab-infra`)

Copy [`lab4exp.json`](lab4exp.json) into `scarab-infra/json/`, update `root_dir`, `scarab_path`, and `traces_dir` for your machine, then run:

```bash
./sci --build-scarab lab4exp
./sci --sim lab4exp
```

### Run a single trace

```bash
python3 project/run.py \
  --trace /path/to/trace.zip \
  --output results/hybrid-example
```

Defaults: `--config hybrid`, `--inst-limit 60000000`, `--warmup 50000000`.
Use `--config baseline` for the Golden Cove baseline, or `--inst-limit 100000 --warmup 0` for a quick smoke test.

Or run Scarab directly (copy `src/PARAMS.golden_cove` to `PARAMS.in` in your run directory):

```bash
src/build/opt/scarab \
  --frontend memtrace \
  --cbp_trace_r0 /path/to/trace.zip \
  --inst_limit 60000000 --full_warmup 50000000 --warmup 0 --use_fetched_count 1 \
  --pref_num_dcache_prefetchers 1 \
  --pref_dcache_prefetchers TYPE_STREAM,DEST_DCACHE \
  --pref_dl0_fill_dcache 1 \
  --pref_num_mlc_prefetchers 1 \
  --pref_mlc_prefetchers TYPE_STRIDEPC,DEST_MLC \
  --pref_stridepc_table_n 256 \
  --pref_stridepc_degree 2 \
  --pref_stridepc_distance 16 \
  --pref_stridepc_startdis 4 \
  --pref_stridepc_useloadaddr 0
```

Experiment descriptor: [`lab4exp.json`](lab4exp.json). Standalone flags: [`project/hybrid.json`](project/hybrid.json).
