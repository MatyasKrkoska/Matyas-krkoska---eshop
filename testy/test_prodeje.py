import csv
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from main import QApplication, HlavniOkno, pripoj
from moduly.prodeje import ProdejePanel, QFileDialog

app = QApplication.instance() or QApplication([])


class TestProdeje(unittest.TestCase):
    def setUp(self):
        slozka = tempfile.TemporaryDirectory()
        self.addCleanup(slozka.cleanup)
        self.cesta = Path(slozka.name) / "test.db"
        self.db = pripoj(self.cesta)
        self.addCleanup(self.db.close)
        self.okno = HlavniOkno(self.db)
        self.panel = self.okno.karty.currentWidget()

    def test_export(self):
        p = self.panel
        self.assertEqual(p.radky, [("Měsíční", 2, 1500), ("Jednorázový vstup", 1, 150)])
        self.assertIn("1650 Kč", p.soucet.text())
        cesta = self.cesta.with_suffix(".csv")
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(cesta), "")):
            p.uloz()
        with cesta.open(encoding="utf-8-sig") as f:
            self.assertEqual(list(csv.reader(f, delimiter=";"))[1:],
                             [["Měsíční", "2", "1500"], ["Jednorázový vstup", "1", "150"]])

    def test_jeden_den(self):
        p = self.panel
        p.do.setDate(p.od.date())
        self.assertEqual(p.tabulka.rowCount(), 1)
        self.assertEqual(p.tabulka.item(0, 2).text(), "1500")

    def test_chyba(self):
        p = self.panel
        pred = self.db.total_changes
        p.od.setDate(p.do.date().addDays(1))
        self.assertIn("Datum Od", p.zprava.text())
        self.assertEqual(p.tabulka.rowCount(), 0)
        self.assertEqual(self.db.total_changes, pred)

    def test_obnova(self):
        self.okno.karty.addTab(ProdejePanel(self.db), "Test")
        self.okno.karty.setCurrentIndex(1)
        with self.db:
            self.db.execute("UPDATE platby SET stav='uhrazeno' WHERE id=4")
        self.okno.karty.setCurrentIndex(0)
        self.assertIn("2450 Kč", self.panel.soucet.text())
        self.db.close()
        db = pripoj(self.cesta)
        self.addCleanup(db.close)
        self.assertEqual(db.execute("SELECT COUNT(*), SUM(castka_kc) FROM platby").fetchone(), (4, 2450))
