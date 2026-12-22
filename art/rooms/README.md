# Rommene: pensler, farger og lagregler

Kjøkkenet setter utseendet for de andre rommene. Alt males med kode, ingen AI-bilder og ingen bildefiler som kilde.

```sh
pip install numpy opencv-python-headless
python3 art/rooms/kitchen.py              # alle bildene, til art/renders/kitchen/
python3 art/rooms/kitchen.py cup shelf    # bare disse
```

- `brush.py`: arket (`Canvas`) og penslene. Samme farger og samme rekkefølge som figurene i `art/ink/ink.py`, men laget for store flater: hver strek regnes bare ut der den ligger.
- `motifs.py`: ting som går igjen: `tibeb`, `cross`, `face`, `basket_disc`, `jebena`, `cup`, `planks`, `hanging`.

```python
from motifs import *
c = Canvas(7, 5, 120, seed=3)              # bredde og høyde i enheter, piksler per enhet
c.shape(spline([...], True), RED)          # vask og omriss
c.wash(rect(1, 1, 3, .5), SHADE, glaze=True, soft=.2, alpha=.5)   # våt skygge oppå
c.ink([(0, 1), (7, 1)], .05, dry=.4)       # ett tusjstrøk
tibeb(c, 0, 0, 7, .8)                      # vevd bord
c.save("ting.png")
```

Målene er i spillenheter (1 enhet = 10 cm) med y oppover. `Canvas(..., x0, y0)` lar deg bruke rommets egne koordinater.

## Lagregler

Det som er nærmest spilleren har mest tusj og farge. Slik ser man med en gang hva som er bakgrunn og hva hun kan stå på.

| Lag | Dybde | Piksler per enhet | Strek | Farge |
|---|---|---|---|---|
| Ute, bak vinduet | -24 | 28 | ingen eller `SOFT` | kald blå og snø, dus i kantene |
| Vegg | -7 | 40 | `SOFT`, 0,04 til 0,07 | lys oker, blandet 35 til 55 % mot veggen |
| Pynt og ting bak | -6 til -5 | 80 | `INK`, 0,05 til 0,07 | litt dempet |
| Ting hun bruker | -2,5 til 4 | 80 til 240 | `INK`, 0,07 til 0,1 | full farge, rett og lys overkant |
| Forgrunn | 9 til 11 | 40 til 80 | brede strøk | nesten svart, med litt varm kant |

- Lyset er varmt og kommer ovenfra og fra høyre. Skygger er blågrå på hvitt, ellers en mørkere utgave av samme farge.
- Oker, dyp rød og gull bærer bildet. Grønn og blå brukes lite, og sterk blå bare ute.
- Veggen bak helten skal være rolig mellom 0 og 24 enheter over gulvet. Mønster og detaljer samles høyt oppe, lavt nede og ved siden av gangveien.
- Ingen tekst og ingen skygge på bakken i bildene.
