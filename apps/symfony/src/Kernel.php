<?php

declare(strict_types=1);

namespace App;

use App\Controller\BenchController;
use Symfony\Bundle\FrameworkBundle\Kernel\MicroKernelTrait;
use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;
use Symfony\Component\HttpFoundation\Request;
use Symfony\Component\HttpFoundation\Response;
use Symfony\Component\HttpKernel\Kernel as BaseKernel;
use Symfony\Component\Routing\Loader\Configurator\RoutingConfigurator;

final class Kernel extends BaseKernel
{
    use MicroKernelTrait;

    public function handle(Request $request, int $type = self::MAIN_REQUEST, bool $catch = true): Response
    {
        $response = parent::handle($request, $type, $catch);
        if (($_SERVER['FRANKENPHP_WORKER'] ?? false) && ($marker = getenv('BENCH_WORKER_MARKER')) !== false) {
            $response->headers->set('X-Bench-Worker', $marker);
        }
        return $response;
    }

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
