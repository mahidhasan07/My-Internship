<?php
/** Branch and ATM finder page and its search API. */
class LocatorController extends BaseController
{
    public function index(): void
    {
        $model = new LocationModel($this->db());
        $this->render('locator/index', [
            'cities'    => $model->cities(),
            'locations' => $model->search(),
        ], 'Branch & ATM finder');
    }

    public function search(): void
    {
        $model = new LocationModel($this->db());
        $this->json(['results' => $model->search(
            trim((string) ($_GET['q'] ?? '')),
            (string) ($_GET['type'] ?? ''),
            (string) ($_GET['city'] ?? '')
        )]);
    }
}
