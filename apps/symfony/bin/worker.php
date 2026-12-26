<?php

declare(strict_types=1);

use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;

if (!function_exists('frankenphp_handle_request')) {
    error_log('Run this entrypoint as a FrankenPHP worker.');
    exit(1);
}

ignore_user_abort(true);
$_SERVER['APP_RUNTIME_MODE'] = 'web=1&worker=1';
$kernel = require dirname(__DIR__).'/bootstrap.php';
$kernel->boot();
$maxRequests = 250;
error_log('[bench/symfony] Symfony worker booted (250 requests per boot)');

$handleRequest = static function () use ($kernel): void {
    $_SERVER['APP_RUNTIME_MODE'] = 'web=1&worker=1';
    $request = Request::createFromGlobals();

    try {
        try {
            $response = $kernel->handle($request);
        } catch (Throwable $exception) {
            error_log('[bench/symfony] Request failed: '.$exception::class);
            $response = new Response('Internal Server Error', 500, ['Content-Type' => 'text/plain']);
        }

        $marker = getenv('BENCH_WORKER_MARKER');
        if ($marker !== false) {
            $response->headers->set('X-Bench-Worker', $marker);
        }

        try {
            $response->send();
        } finally {
            $kernel->terminate($request, $response);
        }
    } finally {
        // A booted kernel resets kernel.reset services without rebuilding the container.
        $kernel->boot();
    }
};

try {
    for ($count = 0; $count < $maxRequests && frankenphp_handle_request($handleRequest); ++$count) {
        gc_collect_cycles();
    }
} finally {
    $kernel->shutdown();
}
