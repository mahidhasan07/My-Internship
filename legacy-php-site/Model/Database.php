<?php
/** Opens the SQLite database and creates the tables on first use. */
class Database
{
    private static ?PDO $pdo = null;

    public static function connect(array $config): PDO
    {
        if (self::$pdo === null) {
            $dir = dirname($config['db_path']);
            if (!is_dir($dir)) {
                mkdir($dir, 0775, true);
            }
            self::$pdo = new PDO('sqlite:' . $config['db_path']);
            self::$pdo->setAttribute(PDO::ATTR_ERRMODE, PDO::ERRMODE_EXCEPTION);
            self::$pdo->setAttribute(PDO::ATTR_DEFAULT_FETCH_MODE, PDO::FETCH_ASSOC);
            self::migrate(self::$pdo, $config);
        }
        return self::$pdo;
    }

    private static function migrate(PDO $pdo, array $config): void
    {
        $pdo->exec('CREATE TABLE IF NOT EXISTS chat_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            question TEXT NOT NULL,
            answer TEXT NOT NULL,
            intent TEXT NOT NULL,
            confidence REAL NOT NULL,
            latency_ms REAL NOT NULL,
            created_at TEXT NOT NULL DEFAULT (datetime(\'now\', \'localtime\'))
        )');
        $pdo->exec('CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL, name TEXT NOT NULL, city TEXT NOT NULL,
            area TEXT NOT NULL, address TEXT NOT NULL
        )');
        if ((int) $pdo->query('SELECT COUNT(*) FROM locations')->fetchColumn() === 0) {
            LocationModel::importCsv($pdo, $config['locations_csv']);
        }
    }
}
