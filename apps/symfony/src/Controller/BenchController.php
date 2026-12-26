<?php

declare(strict_types=1);

namespace App\Controller;

use Symfony\Component\HttpFoundation\Response;

final class BenchController
{
    public function __construct()
    {
        require_once '/bench/shared.php';
    }

    public function json(): Response
    {
        return new Response(\bench_json(), 200, ['Content-Type' => 'application/json']);
    }

    public function html(): Response
    {
        return new Response(\bench_html(), 200, ['Content-Type' => 'text/html']);
    }

    public function db(): Response
    {
        return new Response(\bench_db(), 200, ['Content-Type' => 'application/json']);
    }
}
