<?php
/** Landing page with the four service areas. */
class HomeController extends BaseController
{
    public function index(): void
    {
        $this->render('home/index', [], 'Home');
    }

    public function notFound(): void
    {
        $this->render('errors/404', [], 'Page not found');
    }
}
