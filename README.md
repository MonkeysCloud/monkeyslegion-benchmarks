# MonkeysLegion HTTP benchmarks

Reproduce a fixed-arrival-rate comparison of PHP-FPM and FrankenPHP worker mode on one Docker host. The fixtures use MonkeysLegion 2.3.0 + Runtime 0.1.0, Laravel 13.49.0 + Octane 2.28.0, and Symfony 7.4.27 LTS with a reused FrameworkBundle kernel. This is not the planned Symfony 8.2 + Runtime comparison.

## Run

Requires Docker Engine with Compose v2 and Python 3.9+. The harness builds six images from checked-in Composer lockfiles and digest-pinned base images and runs digest-pinned k6 in each stack's private network. The services bind random loopback ports for readiness checks. Run only on a disposable machine or development environment; the fixture uses public synthetic keys and no production data.

```sh
python3 bench/run.py .runs/pilot --trials 1 --rates 20 --warmup 2 --seconds 3
python3 bench/run.py .runs/comparison --trials 5 --rates 50 --warmup 3 --seconds 8
python3 bench/summarize.py .runs/comparison
```

## Methodology

Each framework serves the same JSON document, pre-rendered HTML (four rows), and a four-row indexed read from a generated read-only SQLite database. One request per iteration; equal route mix. Each response must have the expected status, content type, exact body, and, in worker mode only, the trial-specific worker marker. Each stack serves HTTP/1.1 with a single active PHP worker, a one-CPU limit for the application container, and 250 requests per PHP worker lifetime. FPM uses a separate Caddy proxy container. Each trial starts a fresh stack, runs a separate warm-up, and tears it down after measurement. Framework order and runtime order reverse on alternating repetitions. A trial fails on any failed check, HTTP error, or dropped iteration.

The runner saves the full k6 points, per-trial summaries, worker/container logs, PHP and SQLite versions, source and fixture hashes, and process/cgroup samples. The summary reports the median of individual trial quantiles, not pooled quantiles. Cgroup memory and process RSS samples are retained separately and should not be summed. The load generator shares the Docker host but has its own limits. This is a short low-rate fixture comparison, not a capacity test or guarantee about relative production performance. The shared workload deliberately does not exercise framework-specific ORM, view compiler, authentication, validation, or queues. The planned 20-read, 100-item template, authenticated, DTO-validation, and queue scenarios remain separate work.

See [`results/`](results/) for retained run artifacts. The same harness can use longer measurement windows or additional load levels; keep all failed and successful trial records when making comparisons.
