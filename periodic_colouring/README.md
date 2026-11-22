# Fællesforløb: nedarvede farvninger

1. Udfyld `create_periodic_graph` i `periodic_graph_constructor.py`.
2. Udfyld `verify_colouring` i `inherited_colouring.py`.
3. Kør `python -m periodic_colouring.execute_periodic_colouring`.
4. Udfyld `inherit_colouring`, og brug eksempelbygningen til at anvende farvetabellen.
5. Til opgaven om begrænsninger: udfyld `finite_inherited_colouring_builder`.

Grafens knuder skal være klodstupler. Farver er strenge som i det eksisterende
`colour_graph`. Kørselsscriptet skriver en JSON-tabel med rod, retning og farve.
Det udleverede farvningsværktøj øger selv antallet af farver. Løkkekontrollen
i kørslen forhindrer, at værktøjet søger uendeligt; den sletter ingen kanter.
Den eksisterende farvepalette i `config.py` rummer otte farver.

`unit_cubes.json` inkluderer en bygning; fjern feltet `building` fra en kopi,
hvis I først kun vil arbejde med den periodiske tabel.
`dimers_xy.json` er det større forsøg med periode 10x10x2.

Ekstra testidéer: periode 1x1x1, kontakter over randen, negative rødder,
flere retninger og overlappende repræsentanter.
Bemærk: den endelige universelle graf er ikke en lovlig bygning.
Skabelonen til denne opgave tager kun gridstørrelse, retninger og dimension;
den har ikke den ældre builders ubrugte antal- og tilfældighedsparametre.
