<?php
/** Plain-PHP tests for the models. Run: php tests/ModelTest.php */
declare(strict_types=1);

require __DIR__ . '/../Model/Database.php';
require __DIR__ . '/../Model/LocationModel.php';
require __DIR__ . '/../Model/ChatLogModel.php';
require __DIR__ . '/../Model/ChatbotClient.php';

$failures = 0;
function check(string $name, bool $ok): void
{
    global $failures;
    echo ($ok ? 'PASS ' : 'FAIL ') . $name . PHP_EOL;
    if (!$ok) {
        $failures++;
    }
}

$config = require __DIR__ . '/../config.php';
$config['db_path'] = sys_get_temp_dir() . '/sb_test_' . getmypid() . '.sqlite';
$db = Database::connect($config);

$loc = new LocationModel($db);
check('locations imported from CSV', count($loc->search()) === 18);
check('filter ATMs in Dhaka', count($loc->search('', 'atm', 'Dhaka')) === 4);
check('search by area', $loc->search('gulshan', 'branch')[0]['name'] === 'Gulshan Branch (sample)');
check('SQL injection text is treated as text', $loc->search("' OR 1=1 --") === []);

$masked = ChatLogModel::mask('card 4111111111111111 phone 01712345678 otp 123456 mail a@b.com');
check('masks card, phone, code and email', !preg_match('/4111|01712345678|123456|a@b\.com/', $masked));

$logs = new ChatLogModel($db);
$logs->add('s1', 'What is DPS?', ['answer' => 'x', 'intent' => 'deposit', 'confidence' => 0.8, 'latency_ms' => 5]);
$logs->add('s1', 'weather', ['answer' => 'x', 'intent' => 'fallback', 'confidence' => 0.3, 'latency_ms' => 3]);
$stats = $logs->stats();
check('stats count questions', $stats['total'] === 2);
check('fallback rate is 50%', (float) $stats['fallback_rate'] === 50.0);
check('unanswered list has the fallback', $stats['unanswered'][0]['question'] === 'weather');

$offline = (new ChatbotClient('http://127.0.0.1:9'))->ask('hi');
check('offline chatbot gives a friendly message', $offline['online'] === false && $offline['intent'] === 'offline');

unlink($config['db_path']);
echo $failures ? "\n$failures test(s) failed\n" : "\nAll PHP tests passed\n";
exit($failures ? 1 : 0);
