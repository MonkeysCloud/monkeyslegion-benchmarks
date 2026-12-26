<?php

declare(strict_types=1);

return [
    // Octane warms the view factory, though the benchmark does not render Blade.
    'compiled' => dirname(__DIR__).'/bootstrap/cache',
];
