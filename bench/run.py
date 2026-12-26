#!/usr/bin/env python3
"""Run one stack at a time, retaining k6 points and service evidence even on failure."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import secrets
import signal
import subprocess
import threading
import time
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
K6 = 'grafana/k6:2.1.0@sha256:65c920dc067d5e2e00befbf982af6ad6ad0117034e8b1c65817c7975c52d4669'
PROC = (ROOT / 'bench/proc.sh').read_text()


def stamp():
    return datetime.now(timezone.utc).isoformat()


def out(cmd, **kw):
    return subprocess.check_output(cmd, cwd=ROOT, text=True, timeout=30, **kw).strip()


def dump(path, value):
    path.write_text(json.dumps(value, indent=2) + '\n')


def trial(root, args, app, engine, rep, rate, image_project):
    dest = root / f'{app}-{engine}-r{rate}-t{rep}'
    dest.mkdir()
    # Use a unique project so cleanup cannot remove unrelated benchmarks.
    project = 'mlbench-' + secrets.token_hex(6)
    marker = secrets.token_hex(16) if engine == 'worker' else ''
    env = dict(os.environ, BENCH_APP=app, BENCH_WORKER_MARKER=marker, BENCH_IMAGE_PROJECT=image_project)
    front = 'proxy' if engine == 'fpm' else 'worker'
    services = ['php', 'proxy'] if engine == 'fpm' else ['worker']
    compose = ['docker', 'compose', '-p', project, '--profile', engine]
    stop = threading.Event()
    sampler = None
    load_name = project + '-k6'
    record = dict(app=app, engine=engine, repetition=rep, rate=rate, marker=marker, started=stamp())

    def capture(service, *cmd):
        return out(compose + ['exec', '-T', service, *cmd], env=env)

    def sample():
        with (dest / 'resources.ndjson').open('w') as stream:
            while not stop.is_set():
                for service in services:
                    at = stamp()
                    try:
                        value = capture(service, 'sh', '-c', PROC)
                    except (subprocess.SubprocessError, OSError) as exc:
                        value = f'ERROR: {exc}'
                    stream.write(json.dumps(dict(at=at, service=service, snapshot=value)) + '\n')
                stream.flush()
                stop.wait(args.sample_interval)

    def load(stage, duration):
        command = ['docker', 'run', '--rm', '--name', load_name, '--network', project + '_default',
                   '--cpus', '2', '--memory', '768m', '--user', f'{os.getuid()}:{os.getgid()}',
                   '--mount', f'type=bind,source={ROOT / "bench"},target=/scripts,readonly',
                   '--mount', f'type=bind,source={dest},target=/evidence',
                   '-e', 'K6_NO_USAGE_REPORT=true', '-e', f'BASE_URL=http://{front}:8080',
                   '-e', f'PROFILE={args.profile}', '-e', f'MARKER={marker}',
                   '-e', f'DURATION={duration}s', '-e', f'RATE={rate}', K6, 'run', '--quiet', '--no-color']
        if stage == 'measurement':
            command += ['--out', 'json=/evidence/points.ndjson.gz', '--summary-export=/evidence/k6-summary.json']
        with (dest / f'{stage}.log').open('w') as log:
            return subprocess.run(command + ['/scripts/load.js'], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=duration + 60).returncode

    print(f'{stamp()} {dest.name}', flush=True)
    try:
        subprocess.run(compose + ['up', '-d', '--no-build'], cwd=ROOT, env=env, check=True, timeout=60)
        binding = out(compose + ['port', front, '8080'], env=env)
        path = '/' if args.profile == 'pages' else '/bench/json'
        for attempt in range(60):
            try:
                with urlopen(f'http://{binding}{path}', timeout=2) as res:
                    if res.status != 200 or res.headers.get('X-Bench-Worker', '') != marker:
                        raise ValueError('Unexpected response or runtime marker during readiness')
                break
            except (OSError, ValueError):
                if attempt == 59:
                    raise
                time.sleep(0.25)
        service_ids = {service: out(compose + ['ps', '-q', service], env=env) for service in services}
        record['images'] = {s: out(['docker', 'inspect', '--format', '{{.Image}}', cid])
                            for s, cid in service_ids.items()}
        backend = services[0]
        (dest / 'platform.txt').write_text(capture(backend, 'php', '-v') + '\n' + capture(backend, 'php', '-m') + '\n' +
            capture(backend, 'php', '-r', 'echo "PDO SQLite ".(new PDO("sqlite::memory:"))->query("SELECT sqlite_version()")->fetchColumn(), PHP_EOL;') + '\n' +
            (capture(front, 'frankenphp', 'version') if engine == 'worker' else capture(front, 'caddy', 'version')) + '\n' +
            capture(backend, 'sha256sum', '/bench/fixture.sqlite', '/app/composer.lock') + '\n')
        record['warmupExit'] = load('warmup', args.warmup)
        if record['warmupExit']:
            raise RuntimeError('Warm-up checks failed')
        record['measurementStarted'] = stamp()
        sampler = threading.Thread(target=sample, daemon=True)
        sampler.start()
        record['measurementExit'] = load('measurement', args.seconds)
        record['measurementEnded'] = stamp()
    except (subprocess.SubprocessError, OSError, RuntimeError, ValueError) as exc:
        record['error'] = str(exc)
    finally:
        stop.set()
        if sampler:
            sampler.join()
        subprocess.run(['docker', 'rm', '-f', load_name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)
        with (dest / 'server.log').open('w') as log:
            subprocess.run(compose + ['logs', '--no-color', '--timestamps'], env=env, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, timeout=30)
        subprocess.run(compose + ['down', '--timeout', '3'], env=env, cwd=ROOT, timeout=30)
        record['ended'] = stamp()
        dump(dest / 'trial.json', record)
    return record.get('measurementExit', -1) == 0


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('output', type=Path, help='new output directory')
    p.add_argument('--apps', nargs='+', default=['ml', 'laravel', 'symfony'], choices=['ml', 'laravel', 'symfony'])
    p.add_argument('--profile', default='shared', choices=['shared', 'pages'])
    p.add_argument('--rates', default=[50], nargs='+', type=int)
    p.add_argument('--trials', default=3, type=int)
    p.add_argument('--warmup', default=5, type=int, help='seconds of warm-up per stack')
    p.add_argument('--seconds', default=20, type=int, help='seconds of measurement per stack')
    p.add_argument('--sample-interval', default=2, type=int, help='seconds between resource snapshot batches')
    p.add_argument('--skip-build', action='store_true', help='reuse bench-APP images; rebuild after source changes')
    args = p.parse_args()
    if args.profile == 'pages' and args.apps != ['ml']:
        p.error('pages is ML only; specify --apps ml')
    if min(*args.rates, args.trials, args.warmup, args.seconds, args.sample_interval) <= 0 or len(set(args.apps)) != len(args.apps) or len(set(args.rates)) != len(args.rates):
        p.error('schedules must be positive and apps/rates must be unique')
    root = args.output.resolve()
    root.mkdir(parents=True, exist_ok=False)
    sources = [f for f in ROOT.iterdir() if f.is_file()] + [f for d in ['apps', 'bench', 'docker'] for f in (ROOT / d).rglob('*') if f.is_file() and 'vendor' not in f.parts and '__pycache__' not in f.parts]
    manifest = dict(started=stamp(), host=platform.platform(), logicalCPUs=os.cpu_count(), python=platform.python_version(),
                    docker=json.loads(out(['docker', 'version', '--format', '{{json .}}'])),
                    dockerResources=out(['docker', 'info', '--format', '{{.Architecture}} {{.NCPU}} {{.MemTotal}}']),
                    compose=out(['docker', 'compose', 'version']), k6Image=K6,
                    settings={k: v for k, v in vars(args).items() if k != 'output'},
                    sha256={str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest() for f in sorted(sources)})
    dump(root / 'manifest.json', manifest)
    subprocess.run(['docker', 'pull', K6], check=True, timeout=180)
    if not args.skip_build:
        for app in args.apps:
            with (root / f'{app}-build.log').open('w') as log:
                subprocess.run(['docker', 'compose', '-p', 'bench-' + app, '--profile', 'fpm', '--profile', 'worker', 'build'],
                               cwd=ROOT, env=dict(os.environ, BENCH_APP=app), stdout=log, stderr=subprocess.STDOUT, check=True, timeout=600)
    ok = True
    for rate in args.rates:
        for rep in range(1, args.trials + 1):
            apps = args.apps if rep % 2 else list(reversed(args.apps))
            for app in apps:
                for engine in (('fpm', 'worker') if rep % 2 else ('worker', 'fpm')):
                    ok = trial(root, args, app, engine, rep, rate, 'bench-' + app) and ok
    dump(root / 'end.json', dict(ended=stamp(), allTrialsPassed=ok))
    return 0 if ok else 1


if __name__ == '__main__':
    def interrupt(*_):
        raise KeyboardInterrupt
    signal.signal(signal.SIGTERM, interrupt)
    raise SystemExit(main())
