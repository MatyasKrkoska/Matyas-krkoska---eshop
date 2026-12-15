import csv
import sqlite3
from PySide6.QtCore import QDate
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QDateEdit,
    QTableWidget, QTableWidgetItem, QFileDialog, QHeaderView, QAbstractItemView
)

HLAVICKA = ["Typ členství", "Počet prodejů", "Tržba (Kč)"]


class ProdejeData:
    def __init__(self, spojeni):
        self.db = spojeni

    def zebricek(self, zacatek, konec):
        if zacatek > konec:
            raise ValueError("Datum Od musí být stejné nebo dřívější než datum Do.")
        # Počítáme jen přijaté platby a používáme skutečně zaplacenou částku.
        return self.db.execute("""
            SELECT t.nazev, COUNT(*), SUM(p.castka_kc) AS trzba
            FROM platby p
            JOIN clenstvi c ON c.id = p.clenstvi_id
            JOIN tarify t ON t.id = c.tarif_id
            WHERE p.stav = 'uhrazeno' AND p.datum BETWEEN ? AND ?
            GROUP BY t.id, t.nazev
            ORDER BY trzba DESC, t.nazev
        """, (zacatek, konec)).fetchall()

    def exportuj(self, cesta, radky):
        with open(cesta, "w", encoding="utf-8-sig", newline="") as soubor:
            zapis = csv.writer(soubor, delimiter=";")
            zapis.writerow(HLAVICKA)
            zapis.writerows(radky)


class ProdejePanel(QWidget):
    def __init__(self, spojeni):
        super().__init__()
        self.data = ProdejeData(spojeni)
        self.radky = []
        obsah = QVBoxLayout(self)
        obsah.setContentsMargins(24, 20, 24, 20)
        obsah.setSpacing(16)
        obsah.addWidget(QLabel("<h2>Prodeje členství</h2>Jen uhrazené platby podle data úhrady"))
        filtr = QHBoxLayout()
        obsah.addLayout(filtr)
        self.od = QDateEdit(QDate(2026, 12, 1))
        self.do = QDateEdit(QDate(2026, 12, 31))
        for nazev, pole in [("Od", self.od), ("Do", self.do)]:
            filtr.addWidget(QLabel(nazev))
            pole.setCalendarPopup(True)
            pole.setDisplayFormat("dd.MM.yyyy")
            filtr.addWidget(pole)
            pole.dateChanged.connect(self.obnov)
        filtr.addStretch()
        for text, akce in [("Obnovit", self.obnov), ("Export CSV", self.uloz)]:
            tlacitko = QPushButton(text)
            tlacitko.clicked.connect(akce)
            filtr.addWidget(tlacitko)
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
        self.radky = []
        self.tabulka.setRowCount(0)
        self.soucet.clear()
        self.zprava.clear()
        try:
            self.radky = self.data.zebricek(
                self.od.date().toString("yyyy-MM-dd"),
                self.do.date().toString("yyyy-MM-dd"))
        except (ValueError, sqlite3.Error) as chyba:
            self.zprava.setText(str(chyba))
            return
        self.tabulka.setRowCount(len(self.radky))
        for i, radek in enumerate(self.radky):
            for j, hodnota in enumerate(radek):
                self.tabulka.setItem(i, j, QTableWidgetItem(str(hodnota)))
        pocet = sum(r[1] for r in self.radky)
        trzba = sum(r[2] for r in self.radky)
        self.soucet.setText(f"<b>Počet prodejů {pocet}　 •　 Celková tržba {trzba} Kč</b>")
        if not self.radky:
            self.zprava.setText("V tomto období nejsou žádné uhrazené platby.")

    def uloz(self):
        if not self.radky:
            return
        cesta, _ = QFileDialog.getSaveFileName(self, "Uložit přehled", "prodeje.csv", "CSV (*.csv)")
        if cesta:
            try:
                self.data.exportuj(cesta, self.radky)
                self.zprava.setText(f"Uloženo do {cesta}")
            except OSError as chyba:
                self.zprava.setText(f"Soubor nelze uložit. {chyba}")
