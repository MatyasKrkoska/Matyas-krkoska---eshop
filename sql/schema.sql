CREATE TABLE clenove(id INTEGER PRIMARY KEY, jmeno TEXT NOT NULL);
CREATE TABLE tarify(id INTEGER PRIMARY KEY, nazev TEXT UNIQUE NOT NULL);
CREATE TABLE clenstvi(
 id INTEGER PRIMARY KEY,
 clen_id INTEGER NOT NULL REFERENCES clenove(id),
 tarif_id INTEGER NOT NULL REFERENCES tarify(id),
 platnost_od TEXT NOT NULL, platnost_do TEXT NOT NULL,
 CHECK(platnost_od <= platnost_do)
);
CREATE TABLE platby(
 id INTEGER PRIMARY KEY,
 clenstvi_id INTEGER UNIQUE NOT NULL REFERENCES clenstvi(id),
 datum TEXT NOT NULL,
 castka_kc INTEGER NOT NULL CHECK(castka_kc >= 0),
 stav TEXT NOT NULL CHECK(stav IN ('uhrazeno','ceka'))
);
