<?php
/** Branch and ATM directory (sample data from Model/chatbot/data/branches.csv). */
class LocationModel
{
    public function __construct(private PDO $db) {}

    public static function importCsv(PDO $db, string $csvPath): void
    {
        $fh = fopen($csvPath, 'r');
        $header = fgetcsv($fh, escape: '\\');
        $stmt = $db->prepare('INSERT INTO locations (type, name, city, area, address) VALUES (?, ?, ?, ?, ?)');
        while (($row = fgetcsv($fh, escape: '\\')) !== false) {
            $r = array_combine($header, $row);
            $stmt->execute([$r['type'], $r['name'], $r['city'], $r['area'], $r['address']]);
        }
        fclose($fh);
    }

    public function cities(): array
    {
        return $this->db->query('SELECT DISTINCT city FROM locations ORDER BY city')->fetchAll(PDO::FETCH_COLUMN);
    }

    public function search(string $query = '', string $type = '', string $city = ''): array
    {
        $sql = 'SELECT type, name, city, area, address FROM locations WHERE 1=1';
        $params = [];
        if ($type === 'branch' || $type === 'atm') {
            $sql .= ' AND type = ?';
            $params[] = $type;
        }
        if ($city !== '') {
            $sql .= ' AND city = ?';
            $params[] = $city;
        }
        if ($query !== '') {
            $sql .= ' AND (name LIKE ? OR area LIKE ? OR address LIKE ? OR city LIKE ?)';
            array_push($params, ...array_fill(0, 4, '%' . $query . '%'));
        }
        $stmt = $this->db->prepare($sql . ' ORDER BY city, type, name');
        $stmt->execute($params);
        return $stmt->fetchAll();
    }

    public function count(): array
    {
        return $this->db->query('SELECT type, COUNT(*) AS n FROM locations GROUP BY type')->fetchAll(PDO::FETCH_KEY_PAIR);
    }
}
