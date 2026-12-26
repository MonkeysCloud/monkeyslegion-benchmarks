<?php

declare(strict_types=1);

use Illuminate\Foundation\Application;
use Illuminate\Foundation\Configuration\Middleware;

return Application::configure(basePath: dirname(__DIR__))
    ->withRouting(using: static function (): void {
        require __DIR__.'/../routes/bench.php';
    })
    ->withMiddleware(static function (Middleware $middleware): void {
        // Keep Laravel's global stack but attach no stateful web route group.
    })
    ->withExceptions()
    ->create();
