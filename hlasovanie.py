import csv
import sqlite3
from pathlib import Path

CSV_PATH = Path("NRSR2023_SK_tab08d.csv")   # CSV s hlasovanim
DB_PATH  = Path("volby.db")         # databaza

HEADER_START = "Počet platných hlasov za Piráti"

con = sqlite3.connect(DB_PATH)
con.execute("PRAGMA foreign_keys = ON")
cur = con.cursor()

# Tabuľka na plnenie poctu hlasov
cur.executescript("""
CREATE TABLE IF NOT EXISTS pocet_hlasov
(
  hlasy INT NOT NULL,
  obec_id INT NOT NULL,
  strana_id INT NOT NULL,
  FOREIGN KEY (obec_id) REFERENCES obec(id),
  FOREIGN KEY (strana_id) REFERENCES strana(id)
);
""")

with open(CSV_PATH, newline="", encoding="utf-8") as f:
    reader = csv.DictReader(f)

    # stĺpec "Počet platných hlasov za Piráti" su hlasy prvej strany
    fns = reader.fieldnames
    start_idx = fns.index(HEADER_START)

    # kazdy druhy stlpec je pocet hlasov pre dalsiu stranu v poradi ako su indexovane
    party_cols = []
    strana_id = 1
    for i in range(start_idx, len(fns), 2):
        party_cols.append((fns[i], strana_id))
        strana_id += 1

    # hromadný import v transakcii
    cur.execute("BEGIN")
    insert_sql = "INSERT INTO pocet_hlasov (hlasy, obec_id, strana_id) VALUES (?, ?, ?)"

    for row in reader:
        obec_id = int(row["Kód obce"])
        for col, sid in party_cols:
            val = row.get(col, "").strip()
            if val:
                hlasy = int(val)
                cur.execute(insert_sql, (hlasy, obec_id, sid))
    con.commit()

con.close()
print(f"✅ Hlasovanie uložené v {DB_PATH.resolve()}")
