<?php

declare(strict_types=1);

$db = new PDO('sqlite:' . __DIR__ . '/fixture.sqlite');
$db->exec('CREATE TABLE items (id INTEGER PRIMARY KEY, name TEXT NOT NULL)');
$db->beginTransaction();
$insert = $db->prepare('INSERT INTO items VALUES (?, ?)');
for ($id = 1; $id <= 1000; ++$id) {
    $insert->bindValue(1, $id, PDO::PARAM_INT);
    $insert->bindValue(2, sprintf('Item %04d', $id));
    $insert->execute();
}
$db->commit();
