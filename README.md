# E-shop • skupina 2
Obsluha vybere období, porovná počty prodaných kusů a tržby podle produktu a uloží žebříček do CSV. Balíček obsahuje společné okno a modul Prodeje se zkušební databází.

## Členové a doklady práce
| Role | Jméno a @login | Modul a dvě třídy | Issues | Dva vlastní PR | Dvě cizí kontroly | Testy a AI_USAGE |
|---|---|---|---|---|---|---|
| A | doplnit | Zákazníci | | | | |
| B | doplnit | Katalog | | | | |
| C | doplnit | Košík | | | | |
| D | doplnit | Platby | | | | |
| E | Matyáš Krkoška, doplnit login | main.py, ProdejePanel, ProdejeData | [návrhy](docs/ISSUE_PR.md) | doplnit | doplnit | [testy](testy/maty.md), [AI](docs/maty/AI_USAGE.md) |

Přejmenuj maty podle svého GitHub loginu a uprav odkazy. Do repozitáře nejprve vložte návrh a Issues. Kód začleňujte postupně podle 07_GitHub.pdf.

## Instalace z čisté kopie
V rozbalené složce s main.py na Windows
```
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe main.py
.venv\Scripts\python.exe -m unittest discover -s testy
```
Linux a macOS
```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python main.py
.venv/bin/python -m unittest discover -s testy
```
Automaticky ověřeno na Linuxu bez displeje s Pythonem 3.12.16 a PySide6 Essentials 6.12.1. Druhý počítač musí ověřit spolužák.

## Databáze
První spuštění vedle main.py vytvoří eshop.db a jednou vloží [ukázková data](sql/seed.sql). V [SQL schématu](sql/schema.sql) je u každé tabulky primární klíč id. Cizí klíče končí na _id. SQLite odmítne smazat záznam, na který se odkazuje jiný řádek.

```mermaid
erDiagram
  zakaznici ||--o{ objednavky : vytvari
  kategorie ||--o{ produkty : obsahuje
  objednavky ||--o{ polozky : obsahuje
  produkty ||--o{ polozky : urcuji
  objednavky ||--o| platby : ma
```

## Zkouška prodejů
Demo začíná po nákupu dvou myší po 300 Kč a kabelu za 100 Kč. Zbývá jedna myš a žádný kabel. Za prosinec 2026 přehled ukáže 3 kusy za 700 Kč. Neuhrazená klávesnice za 500 Kč se nezapočítá. Klikni na Export CSV a vyber umístění souboru. [Výsledky](testy/maty.md).

## Zapojení do týmu a omezení
Další čtyři panely dodají spolužáci. Jejich třídy importujte v main.py a přidejte pomocí addTab podle komentáře. Každý panel přijme spojení a poskytne metodu obnov(). S týmem sjednoťte datum objednání ve formátu YYYY-MM-DD, částky v celých Kč a stav uhrazena. Modul Platby musí uložit platbu i změnit stav objednávky v jedné transakci.

Po spojení modulů ověřte celý scénář od původní zásoby 3 myší a 1 kabelu. Po prvním nákupu musí košík odmítnout další objednávku myši s vyprodaným kabelem bez odečtení myši. Tento krok vyžaduje modul Košík.

## Jak vysvětlit kód
main.py vytvoří aplikaci a předá spojení s databází kartě Prodeje. Po změně data zavolá ProdejePanel metodu obnov(). Ta předá dvě data metodě zebricek ve třídě ProdejeData. JOIN propojí položky s objednávkou a názvem produktu. WHERE propustí jen uhrazené objednávky v období. GROUP BY seskupí položky podle produktu. SUM(kusy) počítá kusy, protože jediný řádek může obsahovat více kusů. SUM(kusy * cena_kus) sečte tržby podle ceny při nákupu. Výsledek se uloží do self.radky pro tabulku i CSV.
