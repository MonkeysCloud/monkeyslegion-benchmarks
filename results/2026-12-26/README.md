# December 26, 2026 — shared HTTP comparison

Both phases ran sequentially on the same macOS arm64 host and Docker VM (6 CPUs, 18.8 GB assigned). All six modes used PHP 8.4.19, HTTP/1.1, one PHP worker, the same 50 requests/second offered load, a 3-second warm-up and 8-second measurements. There were five trials per mode. The initial matrix included Symfony 7.4.27 LTS; the follow-up used Symfony 8.2.2 and Symfony Runtime 8.2.1. The raw data for the initial Symfony trials is retained, but the two Symfony versions are reported separately rather than pooled.

- [`initial/`](initial/): MonkeysLegion 2.3.0, Laravel 13.49.0 + Octane 2.28.0, and Symfony 7.4.27; runtime inputs from `f888f3f`.
- [`symfony82/`](symfony82/): Symfony 8.2.2 + Runtime 8.2.1; runtime inputs from `339c04a`.

All 40 trials passed: 16,031 verified responses with no HTTP errors, failed checks, or dropped iterations.

| Framework | FPM p50 / p95 / p99 (ms) | Worker p50 / p95 / p99 (ms) |
| --- | ---: | ---: |
| MonkeysLegion 2.3.0 | 5.314 / 6.555 / 7.182 | 3.232 / 5.017 / 7.061 |
| Laravel 13.49.0 + Octane | 4.284 / 6.720 / 8.093 | 3.125 / 4.653 / 7.113 |
| Symfony 8.2.2 + Runtime | 3.820 / 5.604 / 6.947 | 1.806 / 2.943 / 4.141 |
| Symfony 7.4.27 (initial comparison) | 3.819 / 5.620 / 7.113 | 1.904 / 3.226 / 4.912 |

Each directory contains the run manifest, individual k6 point files and summaries, container logs, and resource snapshots. To recalculate the tables:

```sh
python3 bench/summarize.py results/2026-12-26/initial
python3 bench/summarize.py results/2026-12-26/symfony82
```

For reproduction, check out the indicated fixture revision and run the commands in the root README. Use `--apps symfony` for the follow-up. Both runs used a fixed rate; achieved throughput is not a measurement of maximum capacity. Latencies represent medians of individual trial quantiles. Compare FPM and workers within each framework; these fixtures bypass many framework-specific features and results should not be generalized to production.
