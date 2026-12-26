<?php

declare(strict_types=1);

namespace App;

use App\Controller\BenchController;
use Symfony\Bundle\FrameworkBundle\Kernel\MicroKernelTrait;
use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;
use Symfony\Component\HttpKernel\Kernel as BaseKernel;
use Symfony\Component\Routing\Loader\Configurator\RoutingConfigurator;

final class Kernel extends BaseKernel
{
    use MicroKernelTrait;

    private function configureContainer(ContainerConfigurator $container): void
    {
        $container->extension('framework', [
            'http_method_override' => false,
            'session' => ['enabled' => false],
        ]);

        $container->services()->set(BenchController::class)->tag('controller.service_arguments');
    }

    private function configureRoutes(RoutingConfigurator $routes): void
    {
        $routes->add('bench_json', '/bench/json')->methods(['GET'])->controller([BenchController::class, 'json']);
        $routes->add('bench_html', '/bench/html')->methods(['GET'])->controller([BenchController::class, 'html']);
        $routes->add('bench_db', '/bench/db')->methods(['GET'])->controller([BenchController::class, 'db']);
    }
}
