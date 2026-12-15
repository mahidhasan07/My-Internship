<?php
/** Staff dashboard: chatbot usage, unanswered questions and service health. */
class DashboardController extends BaseController
{
    public function index(): void
    {
        if (!$this->requireAdmin()) {
            return;
        }
        $db = $this->db();
        $this->render('dashboard/index', [
            'stats'     => (new ChatLogModel($db))->stats(),
            'locations' => (new LocationModel($db))->count(),
            'online'    => (new ChatbotClient($this->config['chatbot_url']))->isOnline(),
        ], 'Dashboard');
    }

    public function stats(): void
    {
        if (empty($_SESSION['admin'])) {
            $this->json(['error' => 'Login required'], 401);
            return;
        }
        $stats = (new ChatLogModel($this->db()))->stats();
        $stats['online'] = (new ChatbotClient($this->config['chatbot_url']))->isOnline();
        $this->json($stats);
    }

    private function requireAdmin(): bool
    {
        if (empty($_SESSION['admin'])) {
            $this->redirect('/login');
            return false;
        }
        return true;
    }
}
