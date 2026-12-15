<?php
/** Stores chat history (with personal data masked) and builds dashboard statistics. */
class ChatLogModel
{
    public function __construct(private PDO $db) {}

    public static function mask(string $text): string
    {
        $rules = [
            '/\b\d{12,19}\b/'             => '[NUMBER]',
            '/(\+?88)?01[3-9]\d{8}\b/'    => '[PHONE]',
            '/[\w.+-]+@[\w-]+\.[\w.]+/'   => '[EMAIL]',
            '/\b\d{4,6}\b/'               => '[CODE]',
        ];
        return preg_replace(array_keys($rules), array_values($rules), $text);
    }

    public function add(string $sessionId, string $question, array $reply): void
    {
        $stmt = $this->db->prepare('INSERT INTO chat_logs (session_id, question, answer, intent, confidence, latency_ms)
                                    VALUES (?, ?, ?, ?, ?, ?)');
        $stmt->execute([$sessionId, self::mask($question), $reply['answer'], $reply['intent'], $reply['confidence'], $reply['latency_ms']]);
    }

    public function stats(): array
    {
        $total = (int) $this->db->query('SELECT COUNT(*) FROM chat_logs')->fetchColumn();
        $fallback = (int) $this->db->query("SELECT COUNT(*) FROM chat_logs WHERE intent IN ('fallback','offline')")->fetchColumn();
        $row = $this->db->query('SELECT AVG(latency_ms) AS lat, AVG(confidence) AS conf, COUNT(DISTINCT session_id) AS users FROM chat_logs')->fetch();

        return [
            'total'          => $total,
            'sessions'       => (int) $row['users'],
            'fallback_rate'  => $total ? round($fallback / $total * 100, 1) : 0,
            'avg_latency'    => round((float) $row['lat'], 1),
            'avg_confidence' => round((float) $row['conf'] * 100, 1),
            'by_intent'      => $this->db->query('SELECT intent, COUNT(*) AS n FROM chat_logs GROUP BY intent ORDER BY n DESC')->fetchAll(),
            'by_day'         => $this->db->query("SELECT substr(created_at,1,10) AS day, COUNT(*) AS n FROM chat_logs
                                                  GROUP BY day ORDER BY day DESC LIMIT 7")->fetchAll(),
            'recent'         => $this->recent(10),
            'unanswered'     => $this->db->query("SELECT question, created_at FROM chat_logs WHERE intent = 'fallback'
                                                  ORDER BY id DESC LIMIT 10")->fetchAll(),
        ];
    }

    public function recent(int $limit): array
    {
        $stmt = $this->db->prepare('SELECT question, intent, confidence, latency_ms, created_at FROM chat_logs ORDER BY id DESC LIMIT ?');
        $stmt->bindValue(1, $limit, PDO::PARAM_INT);
        $stmt->execute();
        return $stmt->fetchAll();
    }
}
