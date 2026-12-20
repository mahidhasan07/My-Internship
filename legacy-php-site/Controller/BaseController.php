<?php
/** Shared helpers for every controller: rendering views and sending JSON. */
abstract class BaseController
{
    public function __construct(protected array $config) {}

    protected function db(): PDO
    {
        return Database::connect($this->config);
    }

    protected function render(string $view, array $data = [], string $title = ''): void
    {
        $data['appName'] = $this->config['app_name'];
        $data['pageTitle'] = $title;
        $data['isAdmin'] = !empty($_SESSION['admin']);
        $data['active'] = explode('/', $view)[0];
        extract($data);
        require __DIR__ . '/../View/layouts/header.php';
        require __DIR__ . "/../View/$view.php";
        require __DIR__ . '/../View/layouts/footer.php';
    }

    protected function json(array $data, int $status = 200): void
    {
        http_response_code($status);
        header('Content-Type: application/json; charset=utf-8');
        echo json_encode($data, JSON_UNESCAPED_UNICODE);
    }

    protected function redirect(string $to): void
    {
        header("Location: $to");
    }

    protected function csrfToken(): string
    {
        return $_SESSION['csrf'] ??= bin2hex(random_bytes(16));
    }

    protected function checkCsrf(?string $token): bool
    {
        return is_string($token) && hash_equals($_SESSION['csrf'] ?? '', $token);
    }
}
