-- Stav po ukázkovém nákupu. Z původních 3 myší a 1 kabelu zbývá 1 myš.
INSERT INTO zakaznici VALUES (1,'Eva','eva@example.org'), (2,'Jan','jan@example.org');
INSERT INTO kategorie VALUES (1,'Příslušenství');
INSERT INTO produkty VALUES
    (1,1,'Myš',300,1), (2,1,'Kabel',100,0), (3,1,'Klávesnice',500,2);
INSERT INTO objednavky VALUES
    (1,1,'2026-12-01','uhrazena'), (2,2,'2026-12-15','neuhrazena');
INSERT INTO polozky VALUES
    (1,1,1,2,300), (2,1,2,1,100), (3,2,3,1,500);
INSERT INTO platby VALUES (1,1,700,'2026-12-01');
