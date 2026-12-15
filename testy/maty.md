# E-shop – Prodeje, verze 1
Automatické testy v Qt bez displeje. Každý případ používá novou databázi z sql/seed.sql.

| Případ | Vstup a kroky | Očekávám | Skutečný stav v GUI i DB | Oprava a opakovaný test |
|---|---|---|---|---|
| Běžný | Prosinec 2026, export CSV | 3 kusy za 700 Kč | GUI 700 Kč, CSV Myš 2 ks za 600 Kč a Kabel 1 ks za 100 Kč. Neuhrazená objednávka vynechána. | Prošlo |
| Hraniční | Od i Do 1. 12. 2026 | Zahrnout celý den | Dva řádky, tržba za myši 600 Kč, DB pouze čtena | Prošlo |
| Chybný | Od 1. 1. 2027 do 31. 12. 2026 | Chybová zpráva | Prázdná tabulka, upozornění na datum, žádná změna DB | Prošlo |

Další čtyři kontroly prošly. Období pouze s neuhrazenou objednávkou dalo 0 Kč. Změna katalogové ceny zachovala 700 Kč. Dvě objednávky myší daly 3 kusy za 950 Kč. Po úhradě klávesnice a návratu na kartu bylo vidět 1200 Kč a po restartu databáze zůstaly dvě platby za 1200 Kč.
