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
        self.assertEqual(p.radky, [("Myš", 2, 600), ("Kabel", 1, 100)])
        self.assertIn("700 Kč", p.soucet.text())
        cesta = self.cesta.with_suffix(".csv")
        with patch.object(QFileDialog, "getSaveFileName", return_value=(str(cesta), "")):
            p.uloz()
        with cesta.open(encoding="utf-8-sig") as f:
            self.assertEqual(list(csv.reader(f, delimiter=";"))[1:],
                             [["Myš", "2", "600"], ["Kabel", "1", "100"]])

    def test_jeden_den(self):
        p = self.panel
        p.do.setDate(p.od.date())
        self.assertEqual(p.tabulka.rowCount(), 2)
        self.assertEqual(p.tabulka.item(0, 2).text(), "600")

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
            self.db.execute("INSERT INTO platby VALUES (2,2,500,'2026-12-15')")
            self.db.execute("UPDATE objednavky SET stav='uhrazena' WHERE id=2")
        self.okno.karty.setCurrentIndex(0)
        self.assertIn("1200 Kč", self.panel.soucet.text())
        self.db.close()
        db = pripoj(self.cesta)
        self.addCleanup(db.close)
        self.assertEqual(db.execute("SELECT COUNT(*), SUM(castka) FROM platby").fetchone(), (2, 1200))

    def test_neuhrazena(self):
        p = self.panel
        p.od.setDate(p.od.date().addDays(14))
        self.assertEqual(p.radky, [])
        self.assertIn("0 Kč", p.soucet.text())

    def test_zmena_ceny(self):
        self.db.execute("UPDATE produkty SET cena=900 WHERE id=1")
        self.panel.obnov()
        self.assertIn("700 Kč", self.panel.soucet.text())

    def test_dve_objednavky(self):
        with self.db:
            self.db.execute("INSERT INTO objednavky VALUES (3,1,'2026-12-31','uhrazena')")
            self.db.execute("INSERT INTO polozky VALUES (4,3,1,1,350)")
            self.db.execute("UPDATE produkty SET sklad=0 WHERE id=1")
            self.db.execute("INSERT INTO platby VALUES (3,3,350,'2026-12-31')")
        self.panel.obnov()
        self.assertEqual(self.panel.radky[0], ("Myš", 3, 950))
