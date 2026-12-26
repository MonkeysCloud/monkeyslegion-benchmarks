#!/usr/bin/env python3
"""Summarize successful trials without hiding incomplete or failed comparisons."""

import argparse
import json
from pathlib import Path
from statistics import median


def summarize(root):
    settings = json.loads((root / 'manifest.json').read_text())['settings']
    if not json.loads((root / 'end.json').read_text())['allTrialsPassed']:
        raise ValueError('The comparison contains failed trials.')
    rows = []
    for rate in settings['rates']:
        for app in settings['apps']:
            for engine in ('fpm', 'worker'):
                results = []
                for rep in range(1, settings['trials'] + 1):
                    trial = root / f'{app}-{engine}-r{rate}-t{rep}'
                    report = json.loads((trial / 'trial.json').read_text())
                    metrics = json.loads((trial / 'k6-summary.json').read_text())['metrics']
                    requests = metrics['http_reqs']['count']
                    valid = metrics['valid_responses']['count']
                    if (report['measurementExit'] != 0 or valid != requests or not requests
                            or metrics['checks']['fails'] or metrics['http_req_failed']['value']
                            or metrics.get('dropped_iterations', {}).get('count', 0)
                            or not (trial / 'points.ndjson.gz').stat().st_size):
                        raise ValueError(f'Incomplete or failed measurement: {trial.name}')
                    durations = metrics['http_req_duration']
                    results.append((metrics['http_reqs']['rate'], durations['med'], durations['p(95)'], durations['p(99)']))
                rows.append((app, engine, rate, len(results), *(median(col) for col in zip(*results))))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    args = parser.parse_args()
    try:
        rows = summarize(args.run)
    except (OSError, ValueError, KeyError) as error:
        parser.exit(1, f'{error}\n')
    print('| App | Runtime | Offered req/s | Trials | Achieved req/s | p50 ms | p95 ms | p99 ms |')
    print('| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |')
    for app, engine, rate, trials, achieved, p50, p95, p99 in rows:
        print(f'| {app} | {engine} | {rate} | {trials} | {achieved:.2f} | {p50:.3f} | {p95:.3f} | {p99:.3f} |')


if __name__ == '__main__':
    main()
