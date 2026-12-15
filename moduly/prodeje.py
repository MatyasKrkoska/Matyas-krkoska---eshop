import csv
import sqlite3
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QDateEdit,
    QTableWidget, QTableWidgetItem, QFileDialog, QHeaderView, QAbstractItemView
)

HLAVICKA = ["Produkt", "Prodáno (ks)", "Tržba (Kč)"]


# První třída načítá data z databáze a ukládá je do souboru.
class ProdejeData:
    def __init__(self, spojeni):
        # Spojení si uložíme, aby ho mohla použít i metoda zebricek.
        self.db = spojeni

    def zebricek(self, zacatek, konec):
        # Data mají formát rok-měsíc-den, takže je můžeme porovnat jako text.
        if zacatek > konec:
            raise ValueError("Datum Od musí být stejné nebo dřívější než datum Do.")

        # Objednávka obsahuje datum a stav. Z produktu získáme název.
        # Tržba = počet kusů krát cena při nákupu. Dnešní cenu z katalogu nepoužíváme.
        dotaz = """
            SELECT produkty.nazev, SUM(polozky.kusy),
                   SUM(polozky.kusy * polozky.cena_kus) AS trzba
            FROM polozky
            JOIN objednavky ON objednavky.id = polozky.objednavka_id
            JOIN produkty ON produkty.id = polozky.produkt_id
            WHERE objednavky.stav = 'uhrazena'
              AND objednavky.datum BETWEEN ? AND ?
            GROUP BY produkty.id, produkty.nazev
            ORDER BY trzba DESC, produkty.nazev
        """
        # GROUP BY spojí prodeje stejného produktu. DESC řadí od nejvyšší tržby.
        # SQLite dosadí obě data za otazníky. BETWEEN zahrne i první a poslední den.
        vysledek = self.db.execute(dotaz, (zacatek, konec))
        return vysledek.fetchall()  # Vrátí všechny řádky výsledku.

    def exportuj(self, cesta, radky):
        # První řádek obsahuje názvy sloupců, další řádky obsahují prodeje.
        with open(cesta, "w", encoding="utf-8-sig", newline="") as soubor:
            zapis = csv.writer(soubor, delimiter=";")
            zapis.writerow(HLAVICKA)
            zapis.writerows(radky)


# Druhá třída zobrazuje kartu a reaguje na uživatele.
class ProdejePanel(QWidget):
    def __init__(self, spojeni):
        super().__init__()
        self.data = ProdejeData(spojeni)
        self.radky = []

        # Svisle pod sebe umístíme nadpis, filtr, tabulku a součet.
        obsah = QVBoxLayout(self)
        obsah.setContentsMargins(24, 20, 24, 20)
        obsah.setSpacing(16)
        obsah.addWidget(QLabel("<h2>Prodeje produktů</h2>Jen uhrazené objednávky podle data objednání"))

        # Ukázkové objednávky jsou z prosince 2026.
        self.od = QDateEdit(QDate(2026, 12, 1))
        self.do = QDateEdit(QDate(2026, 12, 31))
        for pole in [self.od, self.do]:
            pole.setCalendarPopup(True)
            pole.setDisplayFormat("dd.MM.yyyy")
            pole.dateChanged.connect(self.obnov)

        # connect určuje, která metoda se zavolá po kliknutí.
        obnovit = QPushButton("Obnovit")
        obnovit.clicked.connect(self.obnov)
        export = QPushButton("Export CSV")
        export.clicked.connect(self.uloz)

        # Obě data i tlačítka budou vedle sebe.
        filtr = QHBoxLayout()
        filtr.addWidget(QLabel("Od"))
        filtr.addWidget(self.od)
        filtr.addWidget(QLabel("Do"))
        filtr.addWidget(self.do)
        filtr.addStretch()
        filtr.addWidget(obnovit)
        filtr.addWidget(export)
        obsah.addLayout(filtr)

        # Tabulka má na začátku 0 řádků a 3 sloupce. Slouží jen ke čtení.
        self.tabulka = QTableWidget(0, 3)
        self.tabulka.setHorizontalHeaderLabels(HLAVICKA)
        self.tabulka.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.tabulka.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabulka.setAlternatingRowColors(True)
        obsah.addWidget(self.tabulka)
        self.soucet = QLabel()
        self.zprava = QLabel()
        obsah.addWidget(self.soucet)
        obsah.addWidget(self.zprava)

    def obnov(self):
        # Smažeme staré výsledky, aby po chybě nešlo vyexportovat jiné období.
        self.radky = []
        self.tabulka.setRowCount(0)
        self.soucet.clear()
        self.zprava.clear()

        zacatek = self.od.date().toString("yyyy-MM-dd")
        konec = self.do.date().toString("yyyy-MM-dd")
        try:
            self.radky = self.data.zebricek(zacatek, konec)
        except (ValueError, sqlite3.Error) as chyba:
            self.zprava.setText(str(chyba))
            return

        self.tabulka.setRowCount(len(self.radky))
        celkem_kusu = 0
        celkem_kc = 0

        # Každý řádek obsahuje například ("Myš", 2, 600).
        # Čísla sloupců začínají nulou. Do buněk vkládáme text.
        for cislo, radek in enumerate(self.radky):
            nazev, pocet, trzba = radek
            self.tabulka.setItem(cislo, 0, QTableWidgetItem(nazev))
            self.tabulka.setItem(cislo, 1, QTableWidgetItem(str(pocet)))
            self.tabulka.setItem(cislo, 2, QTableWidgetItem(str(trzba)))

            # K průběžnému součtu přičteme právě zobrazený produkt.
            celkem_kusu += pocet
            celkem_kc += trzba

        self.soucet.setText(f"Prodáno (ks) {celkem_kusu}   •   Celková tržba {celkem_kc} Kč")
        if not self.radky:
            self.zprava.setText("V tomto období nejsou žádné uhrazené objednávky.")

    def uloz(self):
        # Ukládáme stejné řádky, které uživatel vidí v tabulce.
        if not self.radky:
            return
        cesta, _ = QFileDialog.getSaveFileName(self, "Uložit přehled", "prodeje.csv", "CSV (*.csv)")
        if cesta:  # Po stisku Zrušit je cesta prázdná.
            try:
                self.data.exportuj(cesta, self.radky)
                self.zprava.setText(f"Uloženo do {cesta}")
            except OSError as chyba:
                self.zprava.setText(f"Soubor nelze uložit. {chyba}")
