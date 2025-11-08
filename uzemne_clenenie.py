import csv
import sqlite3
from pathlib import Path

# ===== Nastavenia =====
CSV_PATH = Path("NRSR2023_SK_tab0c.csv")         # premenuj na svoju cestu k CSV
DB_PATH  = Path("volby.db")           # výstupná SQLite DB

# ===== Pripojenie k DB =====
con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

# ===== DB schéma   =====
cur.executescript("""
DROP TABLE IF EXISTS obec;
DROP TABLE IF EXISTS okres;
DROP TABLE IF EXISTS obvod;
DROP TABLE IF EXISTS kraj;

CREATE TABLE kraj
(
  id INT NOT NULL,
  nazov VARCHAR(100) NOT NULL, 
  PRIMARY KEY (id),
  UNIQUE (nazov)
);

CREATE TABLE obvod
(
  id INT NOT NULL,
  nazov VARCHAR(100) NOT NULL,
  kraj_id INT NOT NULL,
  PRIMARY KEY (id),
  FOREIGN KEY (kraj_id) REFERENCES kraj(id)
);

CREATE TABLE okres
(
  id INT NOT NULL,
  nazov VARCHAR(100) NOT NULL,
  obvod_id INT NOT NULL,
  PRIMARY KEY (id),
  FOREIGN KEY (obvod_id) REFERENCES obvod(id),
  UNIQUE (nazov)
);

CREATE TABLE obec
(
  id INT NOT NULL,
  nazov VARCHAR(100) NOT NULL,
  okrsky INT,
  okres_id INT NOT NULL,
  PRIMARY KEY (id),
  FOREIGN KEY (okres_id) REFERENCES okres(id)
);
""")

# ===== SQL INSERT-y =====
sql_ins_kraj  = "INSERT OR IGNORE INTO kraj (id, nazov) VALUES (?, ?)"
sql_ins_obvod = "INSERT OR IGNORE INTO obvod (id, nazov, kraj_id) VALUES (?, ?, ?)"
sql_ins_okres = "INSERT OR IGNORE INTO okres (id, nazov, obvod_id) VALUES (?, ?, ?)"
sql_ins_obec  = "INSERT OR IGNORE INTO Obec (id, nazov, okrsky, okres_id) VALUES (?, ?, ?, ?)"

# ===== Načítanie CSV a naplnenie =====
with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)
    # Očakávané hlavičky:
    # "Kód kraja","Názov kraja","Kód územného obvodu","Názov územného obvodu",
    # "Kód okresu","Názov okresu","Kód obce","Názov obce","Počet volebných okrskov"

    for row in reader:
        # Parsovanie a typy
        kod_kraja   = int(row["Kód kraja"])
        naz_kraja   = row["Názov kraja"].strip()

        kod_obvodu  = int(row["Kód územného obvodu"])
        naz_obvodu  = row["Názov územného obvodu"].strip()

        kod_okresu  = int(row["Kód okresu"])
        naz_okresu  = row["Názov okresu"].strip()

        kod_obce    = int(row["Kód obce"])
        naz_obce    = row["Názov obce"].strip()
        okrsky      = int(row["Počet volebných okrskov"])

        # Vkladanie so zachovaním poradia FK -> rodičia pred deťmi
        cur.execute(sql_ins_kraj,  (kod_kraja, naz_kraja))
        cur.execute(sql_ins_obvod, (kod_obvodu, naz_obvodu, kod_kraja))
        cur.execute(sql_ins_okres, (kod_okresu, naz_okresu, kod_obvodu))
        cur.execute(sql_ins_obec,  (kod_obce, naz_obce, okrsky, kod_okresu))

con.commit()
con.close()

print(f"✅ Uzemne clenenie uložene v: {DB_PATH.resolve()}")
