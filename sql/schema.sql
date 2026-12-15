-- Ceny v ukázce ukládáme v celých korunách.
CREATE TABLE zakaznici (
    id INTEGER PRIMARY KEY,
    jmeno TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE
);
CREATE TABLE kategorie (
    id INTEGER PRIMARY KEY,
    nazev TEXT NOT NULL UNIQUE
);
CREATE TABLE produkty (
    id INTEGER PRIMARY KEY,
    kategorie_id INTEGER NOT NULL REFERENCES kategorie(id),
    nazev TEXT NOT NULL,
    cena INTEGER NOT NULL CHECK(cena >= 0),
    sklad INTEGER NOT NULL CHECK(sklad >= 0)
);
CREATE TABLE objednavky (
    id INTEGER PRIMARY KEY,
    zakaznik_id INTEGER NOT NULL REFERENCES zakaznici(id),
    datum TEXT NOT NULL,
    stav TEXT NOT NULL CHECK(stav IN ('neuhrazena', 'uhrazena'))
);
-- Cena v okamžiku nákupu se uchová i po zdražení produktu.
CREATE TABLE polozky (
    id INTEGER PRIMARY KEY,
    objednavka_id INTEGER NOT NULL REFERENCES objednavky(id),
    produkt_id INTEGER NOT NULL REFERENCES produkty(id),
    kusy INTEGER NOT NULL CHECK(kusy > 0),
    cena_kus INTEGER NOT NULL CHECK(cena_kus >= 0),
    UNIQUE(objednavka_id, produkt_id)
);
-- Každá objednávka smí mít nejvýše jednu platbu.
CREATE TABLE platby (
    id INTEGER PRIMARY KEY,
    objednavka_id INTEGER NOT NULL UNIQUE REFERENCES objednavky(id),
    castka INTEGER NOT NULL CHECK(castka >= 0),
    datum TEXT NOT NULL
);
