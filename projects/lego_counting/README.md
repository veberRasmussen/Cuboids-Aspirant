# Projekt 3 — LEGO-tælling

Arbejd i rækkefølgen `geometry.py`, `canonical.py`, `enumeration.py`.
Funktionerne er skabeloner; reglerne og algoritmen findes i opgavesættet.

En klods er `(x,y,z,dx,dy,dz)`, hvor sidste del er (4,2,1) eller (2,4,1).
En bygning er en tuple af klodser. En kanonisk nøgle har samme datatype,
så den kan gemmes i et set. Brug heltal og ingen klodsfarver i nøglen.

`examples/expected_counts.json` indeholder de offentligt kendte kontroltal
fra opgavesættet. De er testdata, ikke en implementering af optællingen.
`run_count.py` kan gemme bygningerne til visualisering.
Vælg selv plot eller LDraw i `visualisation.py`; I behøver kun én af dem.

Sidste opgave: omskriv **hele** optællingsprogrammet i et selvvalgt sprog.
Brug `compiled/` og dokumentér build, kørsel og tidsmålinger.
