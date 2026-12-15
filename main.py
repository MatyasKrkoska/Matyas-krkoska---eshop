import sys
import sqlite3
from PySide6.QtWidgets import QApplication, QMainWindow, QTabWidget, QMessageBox
from db import pripoj
from moduly.prodeje import ProdejePanel


class HlavniOkno(QMainWindow):
    def __init__(self, spojeni, dalsi_panely=()):
        super().__init__()
        self.setWindowTitle("Fitness centrum • skupina 6")
        self.resize(880, 530)
        self.karty = QTabWidget()
        self.setCentralWidget(self.karty)
        for nazev, panel in dalsi_panely:
            self.karty.addTab(panel(spojeni), nazev)
        self.karty.addTab(ProdejePanel(spojeni), "Prodeje")
        self.karty.currentChanged.connect(self.obnov_kartu)
        self.obnov_kartu(self.karty.currentIndex())

    def obnov_kartu(self, index):
        if index >= 0:
            self.karty.widget(index).obnov()


def main():
    aplikace = QApplication(sys.argv)
    aplikace.setStyle("Fusion")
    try:
        spojeni = pripoj()
    except (sqlite3.Error, OSError) as chyba:
        QMessageBox.critical(None, "Databáze", str(chyba))
        return 1
    try:
        # Zde přidejte dvojice jako ("Členové", ClenovePanel) po importu třídy.
        okno = HlavniOkno(spojeni, [])
        okno.show()
        return aplikace.exec()
    finally:
        spojeni.close()


if __name__ == "__main__":
    sys.exit(main())
