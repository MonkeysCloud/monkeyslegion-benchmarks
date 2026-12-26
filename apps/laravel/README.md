# Laravel benchmark fixture

Install the locked dependencies from this directory with `composer install --no-dev --prefer-dist --no-interaction --optimize-autoloader`. The lock resolves against PHP 8.4. Run both modes on PHP 8.4 with Laravel's required extensions and `pdo_sqlite`; run `composer check-platform-reqs --no-dev` in each image. Mount the common workload at `/bench/shared.php` and its SQLite fixture at the path expected by that workload, both read-only. Make `bootstrap/cache` writable by the PHP runtime on first boot so Laravel can generate its package and service manifests. No `.env`, Artisan setup, or database migrations are needed.

- **FPM:** Use `/app/public` as the document root and `public/index.php` as the front controller. Laravel boots for each request. This mode does not emit `X-Bench-Worker`.
- **FrankenPHP:** Use the harness's HTTP-only Caddy site with one worker at `/app/bin/worker.php`. Route `/bench/*` to that script while retaining the original request URI; do not forward those requests to `public/index.php`. No Octane CLI, generated Caddyfile, or Octane admin endpoint is needed. Supply a non-empty `BENCH_WORKER_MARKER` to the worker environment; the callback sets `X-Bench-Worker` from it on each response.

For a site-local worker (instead of a global worker with an explicit rewrite), the corresponding Caddy site is:

```caddyfile
http://:80 {
    root * /app/public
    php_server {
        worker {
            file /app/bin/worker.php
            num 1
            match /bench/*
        }
    }
}
```

The FrankenPHP entrypoint runs **Laravel Octane**: it boots a single base Laravel application, then uses Octane's request sandbox, normal HTTP kernel, and request teardown for each request. After 250 handled requests the script terminates the Octane worker and returns so FrankenPHP can restart it. Each successful boot logs a fixed message, without the marker or key.

The shared comparison uses `APP_ENV=testing` and `APP_DEBUG=false` in both modes. Laravel uses a public, Laravel-format fixture key for Octane's encryption service warmup rather than the harness's synthetic `APP_KEY`. Do not use this key outside the fixture. Cache and session storage are in-memory; the benchmark routes use neither and have no stateful web middleware group.

Both modes serve `GET /bench/json`, `GET /bench/html`, and `GET /bench/db` through Laravel's router. They return the shared workload's strings unchanged with JSON, HTML, and JSON content types, respectively. The database route calls the shared read-only PDO workload, not Eloquent.
