# Tusj og pigment med kode

Alt som males til spillet bruker `ink.py`, så figurer og rom hører sammen. Ingen AI-bilder.

```sh
pip install numpy scipy pillow skia-python   # på Linux også: apt install libegl1 libgl1 libgles2
python3 art/ink/hero.py          # helten, i deler, til art/renders/hero/
python3 art/ink/hero.py --rask   # rask prøve
```

## Slik males noe

```python
from ink import Sheet, smooth, oval
s = Sheet((0, 0, 400, 300), scale=2, seed=7)          # ark i tegningens egne mål
form = smooth([(40, 40), (360, 60), (340, 260, 1), (50, 250, 1)], True)   # tredje tall = skarpt hjørne
m = s.wash(form, 'cloth')                              # pigment som samler seg i kantene
s.glaze([...], 'cloth_blue', .7, 8, within=m)          # våt skygge oppå, innenfor formen
s.light([...], 'skin_hi', .5, 12, m)                   # lys
s.ink([...], 7, taper=(.1, .1), dry=.4)                # penselstrek med trykk og tørr pensel
s.tibeb([(0, 200), (400, 210)], 40, 9)                 # vevd bord langs en kurve
s.image().save('ting.png')
```

## Felles stil

- **Strek:** farge `ink` (#1f1719), aldri helt svart. Helten er 1400 px høy (13 spillenheter). Omrisset hennes er 6 til 9 px, altså rundt 0,5 % av høyden eller 0,06 til 0,08 enheter. Folder og detaljer er 2 til 4,5 px.
- **Rekkefølge:** vask, våte skygger, lys, mønster, og tusj til slutt. Omrisset har avsmalnede ender og kan være litt tørt.
- **Skygger** er blågrå på hvitt stoff (`cloth_blue`) og mørkere av samme farge ellers. Lyset kommer ovenfra og fra høyre.
- **Farger:** ordlisten `C` øverst i `ink.py`. Oker, dyp rød og gull bærer bildet, mørk grønn og blå brukes lite.
- **Tibeb-bord:** ytterst grønt, så gull, rød bunn og ruter i gull, grønt og hvitt.

## Helten i spillet

- `rig.json` lister delene bakerst til forrest med forelder, leddpunkt og boksen de dekker (piksler i 1000 × 1500), og dybde `z` i spillenheter. `nodes` er ledd uten bilde. Sålene står på `ground_y`.
- `game/hero.js` beveger henne: gange, hopp, sveving, klatring, handlinger, uttrykk og små vaner. Bruken står øverst i filen.
- `game/test/hero.html` er et prøverom med en knapp for hver bevegelse. Åpne det gjennom samme server som spillet.
- Jebenaen, skinnet, brettet med tre kopper (`tray.json` sier hvor åpningene er) og kaffen lages av `jebena.py`.
- Etter en endring: kjør `python3 game/build_art.py`.
