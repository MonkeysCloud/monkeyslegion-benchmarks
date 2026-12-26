<?php

declare(strict_types=1);

function bench_json(): string
{
    return json_encode(['id' => 17, 'name' => 'Item 0017', 'active' => true], JSON_THROW_ON_ERROR);
}

function bench_html(): string
{
    ob_start();
    require __DIR__ . '/page.php';
    return ob_get_clean();
}

function bench_db(): string
{
    $pdo = new PDO('sqlite:' . __DIR__ . '/fixture.sqlite', options: [PDO::SQLITE_ATTR_OPEN_FLAGS => PDO::SQLITE_OPEN_READONLY]);
    return json_encode($pdo->query('SELECT id, name FROM items WHERE id BETWEEN 17 AND 20 ORDER BY id')
        ->fetchAll(PDO::FETCH_ASSOC), JSON_THROW_ON_ERROR);
}
