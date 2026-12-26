<?php

declare(strict_types=1);

namespace App\Controller;

use MonkeysLegion\Http\Message\Response;
use MonkeysLegion\Router\Attributes\Route;

require_once '/bench/shared.php';

final class BenchController
{
    #[Route('GET', '/bench/json', name: 'bench.json')]
    public function json(): Response
    {
        return Response::text(bench_json())->withHeader('Content-Type', 'application/json');
    }

    #[Route('GET', '/bench/html', name: 'bench.html')]
    public function html(): Response
    {
        return Response::html(bench_html());
    }

    #[Route('GET', '/bench/db', name: 'bench.db')]
    public function db(): Response
    {
        return Response::text(bench_db())->withHeader('Content-Type', 'application/json');
    }
}
