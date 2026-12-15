"""Location database helper: loads the sample branch/ATM CSV into SQLite and searches it."""
import csv
import os
import sqlite3

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_FILE = os.path.join(BASE_DIR, "data", "branches.csv")
DB_FILE = os.path.join(BASE_DIR, "data", "locations.db")


def init_db(db_file=DB_FILE):
    con = sqlite3.connect(db_file)
    con.execute("DROP TABLE IF EXISTS locations")
    con.execute("CREATE TABLE locations (type TEXT, name TEXT, city TEXT, area TEXT, address TEXT)")
    with open(CSV_FILE, encoding="utf-8") as f:
        rows = [(r["type"], r["name"], r["city"], r["area"], r["address"]) for r in csv.DictReader(f)]
    con.executemany("INSERT INTO locations VALUES (?,?,?,?,?)", rows)
    con.commit()
    con.close()


def search(kind, text, db_file=DB_FILE, limit=3):
    """Return up to `limit` locations of `kind` whose city or area is named in `text`."""
    con = sqlite3.connect(db_file)
    rows = con.execute(
        "SELECT name, address, city, area FROM locations WHERE type=?", (kind,)
    ).fetchall()
    con.close()
    text = text.lower()
    area_hits = [r for r in rows if r[3].lower() in text]
    city_hits = [r for r in rows if r[2].lower() in text and r not in area_hits]
    return (area_hits + city_hits)[:limit]
