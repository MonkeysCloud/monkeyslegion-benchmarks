<?php

declare(strict_types=1);

use Illuminate\Support\Facades\Route;
use Symfony\Component\HttpFoundation\Response;

require_once '/bench/shared.php';

Route::get('/bench/json', static fn (): Response => new Response(
    bench_json(), 200, ['Content-Type' => 'application/json'],
));

Route::get('/bench/html', static fn (): Response => new Response(
    bench_html(), 200, ['Content-Type' => 'text/html'],
));

Route::get('/bench/db', static fn (): Response => new Response(
    bench_db(), 200, ['Content-Type' => 'application/json'],
));
