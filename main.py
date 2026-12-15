import sqlite3
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget, QMessageBox
from db import pripoj
from moduly.prodeje import ProdejePanel


class HlavniOkno(QMainWindow):
    # __init__ se spustí při vytvoření okna. self označuje toto konkrétní okno.
    def __init__(self, spojeni):
        super().__init__()  # Připraví základní okno z knihovny PySide6.
        self.setWindowTitle("E-shop • skupina 2")
        self.resize(880, 530)

        # Karty umožní přepínat mezi částmi aplikace v jednom okně.
        self.karty = QTabWidget()
        self.setCentralWidget(self.karty)

        # Každá karta dostane stejné spojení s databází.
        prodeje = ProdejePanel(spojeni)
        self.karty.addTab(prodeje, "Prodeje")
        # Příklad po importu dalšího modulu od spolužáka:
        # self.karty.addTab(ZakazniciPanel(spojeni), "Zákazníci")

        # Data načteme při spuštění a potom při každém přepnutí karty.
        self.karty.currentChanged.connect(self.obnov_kartu)
        self.obnov_kartu()

    def obnov_kartu(self):
        karta = self.karty.currentWidget()
        if karta is not None:
            karta.obnov()


# Tato část se spustí při přímém spuštění main.py. Při importu v testech se přeskočí.
if __name__ == "__main__":
    aplikace = QApplication([])
    aplikace.setStyle("Fusion")

    try:
        spojeni = pripoj()
    except (sqlite3.Error, OSError) as chyba:
        QMessageBox.critical(None, "Databáze", str(chyba))
    else:
        okno = HlavniOkno(spojeni)
        okno.show()
        aplikace.exec()  # Zpracovává kliknutí a další události až do zavření okna.
        spojeni.close()
