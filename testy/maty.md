# Moje tři testy
Prodeje, demo v1, sql/seed.sql. Automaticky ověřeno v Qt bez displeje, každý test má novou databázi.
| Případ | Vstup a kroky | Očekávám | Skutečný stav v GUI i DB | Oprava a opakovaný test |
|---|---|---|---|---|
| Běžný | 1.–31. 12. 2026, export | 3 prodeje, 1650 Kč | GUI 1650 Kč, CSV 2× měsíční za celkem 1500 a 1× vstup za 150. Čekající platba se nezapočítala. | Prošlo |
| Hraniční | Obě data 1. 12. 2026 | 2 platby za 1500 Kč | Jeden řádek s 1500 Kč, DB pouze čtena | Prošlo |
| Chybný | 1. 1. 2027 až 31. 12. 2026 | Hláška a prázdná tabulka | GUI upozornilo na pořadí dat, počet změn v DB se nezvýšil | Prošlo |

Navíc po změně platby č. 4 na uhrazenou a návratu na kartu GUI ukázalo 2450 Kč. Po znovuotevření DB zůstaly 4 platby za 2450 Kč.
