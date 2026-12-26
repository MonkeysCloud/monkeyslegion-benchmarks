# Symfony benchmark fixture

Symfony FrameworkBundle 8.2.2 and Symfony Runtime 8.2.1 use the checked-in Composer lockfile. The build enables only the Symfony Runtime Composer plugin for this fixture, which generates `vendor/autoload_runtime.php`. Both modes use the same micro-kernel, routes, synthetic database and response bodies. The shared comparison sets `APP_ENV=testing` and `APP_DEBUG=false`.

- **FPM:** `public/index.php` uses Symfony Runtime's standard HTTP kernel runner. The Caddy proxy preserves the request URI when sending requests to FPM.
- **FrankenPHP:** Caddy sends `/bench/*` to `bin/worker.php`. Symfony Runtime detects FrankenPHP and uses its built-in worker runner. The fixture sets `FRANKENPHP_LOOP_MAX=250` and attaches `X-Bench-Worker` from the trial environment inside the Symfony kernel response path.

The HTML fixture is pre-rendered and the database route uses the shared read-only PDO SQLite workload, not Doctrine ORM. The comparison is not a Symfony production configuration or a capacity test.
