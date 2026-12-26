<?php

declare(strict_types=1);

if (!function_exists('frankenphp_handle_request')) {
    throw new LogicException('Run this entry point as a FrankenPHP worker.');
}

$_SERVER['FRANKENPHP_LOOP_MAX'] = '250';

return require dirname(__DIR__).'/bootstrap.php';
