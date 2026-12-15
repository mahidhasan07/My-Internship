<?php
/** Chat page and the chat API that forwards questions to the Python chatbot. */
class ChatController extends BaseController
{
    private const MAX_LENGTH = 500;
    private const RATE_LIMIT = 20; // messages per minute per visitor

    public function index(): void
    {
        $this->render('chat/index', ['csrf' => $this->csrfToken()], 'Chat');
    }

    public function send(): void
    {
        $input = json_decode(file_get_contents('php://input'), true) ?? [];
        if (!$this->checkCsrf($_SERVER['HTTP_X_CSRF_TOKEN'] ?? null)) {
            $this->json(['error' => 'Your session expired. Please reload the page.'], 419);
            return;
        }
        $message = trim((string) ($input['message'] ?? ''));
        if ($message === '') {
            $this->json(['error' => 'Please type a question.'], 422);
            return;
        }
        if (mb_strlen($message) > self::MAX_LENGTH) {
            $this->json(['error' => 'Please keep your question under 500 characters.'], 422);
            return;
        }
        if ($this->rateLimited()) {
            $this->json(['error' => 'Too many messages. Please wait a minute.'], 429);
            return;
        }

        $reply = (new ChatbotClient($this->config['chatbot_url']))->ask($message);
        (new ChatLogModel($this->db()))->add(session_id(), $message, $reply);
        $this->json($reply);
    }

    private function rateLimited(): bool
    {
        $now = time();
        $hits = array_filter($_SESSION['chat_hits'] ?? [], fn ($t) => $t > $now - 60);
        $hits[] = $now;
        $_SESSION['chat_hits'] = $hits;
        return count($hits) > self::RATE_LIMIT;
    }
}
