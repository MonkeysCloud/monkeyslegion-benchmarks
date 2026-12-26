# Symfony benchmark fixture

Install from this directory with `composer install --no-dev --prefer-dist --no-interaction --optimize-autoloader`. The Symfony 7.4 LTS lockfile targets PHP 8.4. Use PHP 8.4 with `pdo_sqlite`, `xml`, and `iconv`; run `composer check-platform-reqs --no-dev` in each image. Mount the shared workload at `/bench/shared.php` and its SQLite fixture at the path expected by that workload, both read-only. Make `/app/var/cache` writable to PHP for Symfony's compiled service container and router cache. The shared comparison uses `APP_ENV=testing` and `APP_DEBUG=false` in both runtimes. No dotenv file, app secret, migrations, or external runtime services are needed.

- **FPM:** Use `/app/public` as the document root and route requests through `public/index.php`, preserving the URI. Symfony creates a kernel per request and runs `handle()`, `send()`, and `terminate()`. This entrypoint does not emit `X-Bench-Worker`, even if the marker is in the environment.
- **FrankenPHP:** Use the harness's HTTP-only Caddy site with one worker at `/app/bin/worker.php`. Dispatch `/bench/*` to the worker script while retaining the original request URI. Provide a non-empty `BENCH_WORKER_MARKER` in the worker's environment; the worker sets `X-Bench-Worker` from it inside the request callback, not through Caddy.

A site-local worker can be configured as follows (no changes are needed if the harness already dispatches to the worker):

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

Both entrypoints use the same bootstrap and FrameworkBundle micro-kernel. FrankenPHP boots one kernel and reuses its container; each callback builds a fresh Symfony request, handles it, sends the response, and dispatches `kernel.terminate`. Calling `Kernel::boot()` again after termination invokes Symfony's pending `kernel.reset` service resets on the already-booted container. After at most 250 requests the worker shuts the kernel down and returns so FrankenPHP can restart it. Each boot logs a fixed message without environment values.

Symfony routes `GET /bench/json`, `GET /bench/html`, and `GET /bench/db` to a stateless controller. It returns the shared functions' strings without encoding or rendering them again, with media types `application/json`, `text/html`, and `application/json`, respectively (HttpFoundation adds the default UTF-8 charset for HTML). The database route uses the shared read-only PDO SQLite workload, not an ORM.
