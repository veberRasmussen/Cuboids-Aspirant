# Projekt 2 — dimere

- `builder.py`: tilpas jeres builder fra del I til n dimensioner.
- `contact.py`: kontakt og kontaktgraf med eksplicit dimension.
- `sign_vectors.py`: separation, kontrol, kandidater og udtømmende søgning.
- `run_builder.py` og `run_search.py`: kørselsindgange.
- `checks.py`: jeres tests.

Geometrien og vektorsøgningen er to forskellige dele.
En klods består af 2n heltal. En fortegnsvektor består af n værdier fra -1,0,+1.
Brug ikke det globale rotationsindeks CHI som dimension.

Start med `examples/small.json`. Når små eksempler virker, prøves
`examples/seven.json`. Resultatet `witness: null` må kun betyde, at en
udtømmende søgning er afsluttet uden fund. Det matematiske argument for
dimension syv skal stadig gives i opgavesættet.
