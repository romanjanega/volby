import csv
import sqlite3
from pathlib import Path

# ===== Cesty =====
CSV_PATH = Path("NRSR2023_SK_tab0a.csv")      # CSV so stranami
DB_PATH  = Path("volby.db")        # databáza

# ===== Pripojenie k databáze =====
con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

# ===== tabuľka strama, ak neexistuje =====
cur.executescript("""
CREATE TABLE IF NOT EXISTS strana
(
  id INT NOT NULL,
  nazov VARCHAR(200) NOT NULL,
  skratka VARCHAR(100) NOT NULL,
  PRIMARY KEY (id),
  UNIQUE (nazov)
);
""")

# ===== SQL INSERT =====
sql_insert = "INSERT OR IGNORE INTO strana (id, nazov, skratka) VALUES (?, ?, ?)"

# ===== Načítanie CSV a vloženie riadkov =====
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    for row in reader:
        id_strany = int(row["Číslo politického subjektu"])
        nazov     = row["Názov politického subjektu"].strip()
        skratka   = row["Skratka politického subjektu"].strip()
        cur.execute(sql_insert, (id_strany, nazov, skratka))

# ===== Uloženie a zatvorenie =====
con.commit()
con.close()

print(f"✅ Strany uložené v {DB_PATH.resolve()}")