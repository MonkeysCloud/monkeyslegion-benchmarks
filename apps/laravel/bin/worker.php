<?php

declare(strict_types=1);

use Laravel\Octane\ApplicationFactory;
use Laravel\Octane\FrankenPhp\FrankenPhpClient;
use Laravel\Octane\RequestContext;
use Laravel\Octane\Worker;
use Symfony\Component\HttpFoundation\Response;

if (! function_exists('frankenphp_handle_request')) {
    error_log('Run this entrypoint as a FrankenPHP worker.');
    exit(1);
}

ignore_user_abort(true);
$_ENV['APP_RUNNING_IN_CONSOLE'] = false;

$basePath = dirname(__DIR__);
require $basePath.'/vendor/autoload.php';

$client = new FrankenPhpClient();
$worker = new Worker(new ApplicationFactory($basePath), $client);
$maxRequests = 250;
$worker->boot();
error_log('[bench/laravel] Octane worker booted (250 requests per boot)');

$handleRequest = static function () use ($client, $worker): void {
    // Set it inside the callback: FrankenPHP resets headers between requests.
    $marker = getenv('BENCH_WORKER_MARKER');
    if ($marker !== false && $marker !== '') {
        header('X-Bench-Worker: '.$marker);
    }

    try {
        [$request, $context] = $client->marshalRequest(new RequestContext());
        $worker->handle($request, $context);
    } catch (Throwable $exception) {
        error_log('[bench/laravel] Octane request failed: '.$exception::class);
        if (! headers_sent()) {
            (new Response('Internal Server Error', 500, ['Content-Type' => 'text/plain']))->send();
        }
    }
};

try {
    for ($count = 0; $count < $maxRequests && frankenphp_handle_request($handleRequest); ++$count) {
        $worker->operationReleased();
    }
} finally {
    $worker->terminate();
    gc_collect_cycles();
}
