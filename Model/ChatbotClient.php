<?php
/** Talks to the Python chatbot service (Model/chatbot/main.py). */
class ChatbotClient
{
    public function __construct(private string $baseUrl) {}

    /** @return array{intent:string,confidence:float,answer:string,latency_ms:float,online:bool} */
    public function ask(string $message): array
    {
        $started = microtime(true);
        $ch = curl_init(rtrim($this->baseUrl, '/') . '/chat');
        curl_setopt_array($ch, [
            CURLOPT_POST           => true,
            CURLOPT_POSTFIELDS     => json_encode(['message' => $message]),
            CURLOPT_HTTPHEADER     => ['Content-Type: application/json'],
            CURLOPT_RETURNTRANSFER => true,
            CURLOPT_CONNECTTIMEOUT => 2,
            CURLOPT_TIMEOUT        => 5,
        ]);
        $body = curl_exec($ch);
        $status = curl_getinfo($ch, CURLINFO_HTTP_CODE);
        curl_close($ch);
        $latency = round((microtime(true) - $started) * 1000, 1);

        $data = is_string($body) ? json_decode($body, true) : null;
        if ($status !== 200 || !is_array($data) || !isset($data['answer'])) {
            return [
                'intent'     => 'offline',
                'confidence' => 0.0,
                'answer'     => 'The assistant is offline right now. Please start the Python chatbot service and try again.',
                'latency_ms' => $latency,
                'online'     => false,
            ];
        }
        return [
            'intent'     => (string) $data['intent'],
            'confidence' => (float) $data['confidence'],
            'answer'     => (string) $data['answer'],
            'latency_ms' => $latency,
            'online'     => true,
        ];
    }

    public function isOnline(): bool
    {
        $ch = curl_init(rtrim($this->baseUrl, '/') . '/health');
        curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_CONNECTTIMEOUT => 1, CURLOPT_TIMEOUT => 2]);
        curl_exec($ch);
        $ok = curl_getinfo($ch, CURLINFO_HTTP_CODE) === 200;
        curl_close($ch);
        return $ok;
    }
}
