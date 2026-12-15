# Fitness centrum • skupina 6
Recepce může zjistit počet prodejů a tržbu za jednotlivé typy členství. Pracovní verze pro Matyho část. V dodaném archivu je detail pouze pro E-shop, takže význam Prodejů a rozhraní databáze musí potvrdit tým.

## Členové a doklady práce
| Role | Jméno a @login | Modul a dvě třídy | Issues | Dva vlastní PR | Dvě cizí kontroly | Testy a AI_USAGE |
|---|---|---|---|---|---|---|
| A (návrh) | Matyáš Krkoška, doplnit login | main.py, ProdejePanel, ProdejeData | [návrhy](docs/ISSUE_PR.md) | doplnit | doplnit | [testy](testy/maty.md), [AI](docs/maty/AI_USAGE.md) |
| B | doplnit | | | | | |
| C | doplnit | | | | | |
| D | doplnit | | | | | |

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
Testováno na Linuxu s Pythonem 3.12.16 a PySide6 Essentials 6.12.1 bez displeje. Druhý počítač musí ověřit spolužák.

## Databáze
První spuštění vedle main.py vytvoří fitness_demo.db a naplní ji jednou. [Schéma](sql/schema.sql) používá id jako INTEGER PRIMARY KEY a vazby přes sloupce končící na _id. SQLite odmítne smazat používaný nadřazený řádek.
```mermaid
erDiagram
  clenove ||--o{ clenstvi : vlastni
  tarify ||--o{ clenstvi : urcuji
  clenstvi ||--o| platby : ma
```
Pro integraci ponechte týmové db.py a SQL. Hlavní okno očekává pripoj() vracející otevřené spojení. Do seznamu v main.py přidejte importované třídy spolužáků s rozhraním Panel(spojeni) a obnov(). V ProdejeData přizpůsobte názvy tabulek a sloupců. Demo počítá s jedinou platbou za členství, celými Kč a daty YYYY-MM-DD.

## Společná zkouška
Otevři Prodeje za prosinec 2026. Dvě měsíční členství za 800 a 700 Kč a vstup za 150 Kč dají 1 650 Kč. Čekající platba 800 Kč se ignoruje. Export CSV ulož na zvolené místo a porovnej dva řádky s tabulkou. [Výsledky](testy/maty.md).

## Omezení a známé chyby
Tato část je pouze přehled. Tým musí doplnit další moduly, platnost členství, kapacitu, společný scénář a finální schéma s nejméně 6 tabulkami a 5 vazbami. Do finálního README přidejte odkazy na skutečné Issues a PR.

## K obhajobě
QApplication řídí události. Změna data nebo návrat na kartu zavolá obnov(). Metoda přes self.data požádá o žebříček. JOIN propojí platbu s členstvím a tarifem. WHERE vyřadí čekající platby, BETWEEN zahrne obě mezní data. GROUP BY vytvoří skupinu pro každý tarif. COUNT spočítá platby a SUM sečte částky. Otazníky oddělují vstupy od SQL. Výsledek se uloží do self.radky, takže CSV odpovídá zobrazené tabulce.
Zkus změnit pořadí podle počtu prodejů a přidej test, kde nejčastější tarif nemá nejvyšší tržbu.
