<?php
/** Simple staff login for the dashboard (prototype only). */
class AuthController extends BaseController
{
    public function loginForm(?string $error = null): void
    {
        $this->render('auth/login', ['error' => $error, 'csrf' => $this->csrfToken()], 'Staff login');
    }

    public function login(): void
    {
        $user = (string) ($_POST['username'] ?? '');
        $pass = (string) ($_POST['password'] ?? '');
        $valid = $this->checkCsrf($_POST['csrf'] ?? null)
            && hash_equals($this->config['admin_user'], $user)
            && hash_equals($this->config['admin_pass'], $pass);

        if (!$valid) {
            http_response_code(401);
            $this->loginForm('Wrong username or password.');
            return;
        }
        session_regenerate_id(true);
        $_SESSION['admin'] = $user;
        $this->redirect('/dashboard');
    }

    public function logout(): void
    {
        $_SESSION = [];
        session_destroy();
        $this->redirect('/');
    }
}
