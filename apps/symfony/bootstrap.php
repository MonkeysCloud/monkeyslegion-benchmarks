<?php

declare(strict_types=1);

use App\Kernel;

require __DIR__.'/vendor/autoload.php';

return new Kernel(
    getenv('APP_ENV') ?: 'production',
    filter_var(getenv('APP_DEBUG'), FILTER_VALIDATE_BOOLEAN),
);
