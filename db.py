import sqlite3
from pathlib import Path

SLOZKA = Path(__file__).resolve().parent


def pripoj(cesta=SLOZKA / "eshop.db"):
    # Spojení otevíráme jednou pro všechny karty.
    db = sqlite3.connect(cesta)
    try:
        db.execute("PRAGMA foreign_keys = ON")
        # Verze 0 znamená novou databázi. Ukázkové objednávky vložíme pouze jednou.
        if db.execute("PRAGMA user_version").fetchone()[0] == 0:
            schema = (SLOZKA / "sql/schema.sql").read_text(encoding="utf-8")
            data = (SLOZKA / "sql/seed.sql").read_text(encoding="utf-8")
            # Tabulky i data uložíme společně v jedné transakci.
            db.executescript(f"BEGIN;\n{schema}\n{data}\nPRAGMA user_version=1; COMMIT;")
        return db
    except (sqlite3.Error, OSError):
        db.close()
        raise
