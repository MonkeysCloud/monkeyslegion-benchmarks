<?php declare(strict_types=1); ?>
<!doctype html>
<html lang="en"><title>Benchmark items</title><h1>Benchmark items</h1>
<ul>
<?php for ($id = 17; $id <= 20; ++$id): ?>
<li><?= htmlspecialchars(sprintf('Item %04d', $id), ENT_QUOTES, 'UTF-8') ?></li>
<?php endfor; ?>
</ul></html>
