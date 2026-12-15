<?php
/**
 * Front controller: every request comes here and is sent to a controller.
 * Start locally with:  php -S 127.0.0.1:8080 index.php
 */
declare(strict_types=1);

// When run with PHP's built-in server, let it serve real files (CSS, JS) directly.
if (PHP_SAPI === 'cli-server') {
    $file = __DIR__ . parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH);
    if (is_file($file) && str_starts_with(realpath($file), __DIR__ . DIRECTORY_SEPARATOR . 'Asset')) {
        return false;
    }
}

session_start();
$config = require __DIR__ . '/config.php';

spl_autoload_register(function (string $class): void {
    foreach (['Controller', 'Model'] as $dir) {
        $path = __DIR__ . "/$dir/$class.php";
        if (is_file($path)) {
            require $path;
            return;
        }
    }
});

/** Escape text for safe HTML output in views. */
function e(mixed $value): string
{
    return htmlspecialchars((string) $value, ENT_QUOTES, 'UTF-8');
}

$routes = [
    'GET /'                 => [HomeController::class, 'index'],
    'GET /chat'             => [ChatController::class, 'index'],
    'POST /api/chat'        => [ChatController::class, 'send'],
    'GET /locator'          => [LocatorController::class, 'index'],
    'GET /api/locations'    => [LocatorController::class, 'search'],
    'GET /login'            => [AuthController::class, 'loginForm'],
    'POST /login'           => [AuthController::class, 'login'],
    'GET /logout'           => [AuthController::class, 'logout'],
    'GET /dashboard'        => [DashboardController::class, 'index'],
    'GET /api/dashboard'    => [DashboardController::class, 'stats'],
];

$path = rtrim(parse_url($_SERVER['REQUEST_URI'], PHP_URL_PATH), '/') ?: '/';
$key = $_SERVER['REQUEST_METHOD'] . ' ' . $path;

if (!isset($routes[$key])) {
    http_response_code(404);
    (new HomeController($config))->notFound();
    exit;
}

[$class, $method] = $routes[$key];
(new $class($config))->$method();
