<?php

declare(strict_types=1);

use Symfony\Component\HttpFoundation\Request;

$kernel = require dirname(__DIR__).'/bootstrap.php';
$request = Request::createFromGlobals();
$response = $kernel->handle($request);

try {
    $response->send();
} finally {
    $kernel->terminate($request, $response);
}
