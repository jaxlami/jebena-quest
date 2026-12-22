# Stua

Rommet der kaffeseremonien dekkes opp. Alt er malt med kode og de samme penslene som helten (`art/ink/ink.py`). Ingen AI-bilder.

```sh
pip install numpy scipy pillow skia-python     # på Linux også: apt install libegl1 libgl1
python3 art/rooms/living.py                    # alle bildene, rundt to minutter
python3 art/rooms/living.py mesob sofa         # bare disse
python3 art/rooms/living.py --rask             # halv oppløsning
```

`living.html` viser rommet med ekte dybde. Den bruker `game/lib/three.min.js` fra demoen. Start `python3 -m http.server 8000` i roten av repoet og åpne http://localhost:8000/art/rooms/living.html.

## Slik brukes bildene i spillet

`art/renders/livingroom/layers.json` har samme format som kjøkkenet. 1 enhet er 10 cm, x går mot høyre, y opp fra gulvet og z mot kameraet.

| Felt | Betyr |
|---|---|
| `layers` | Alle bildene med plass, mål og dybde, også vegg, gulv og hver stråtust. `x` og `y` er nederste venstre hjørne |
| `flat` | Ligger på gulvet, sett rett ovenfra. `h` er dybden og `z` er bakkanten |
| `foreground` | Forgrunn som kan tones ned når hun er liten |
| `sway` | Strå som kan svaie litt |
| `glows` | Varmt lys: midtpunkt, diameter `d`, styrke `o`, farge og laget det følger |
| `level.surfaces` | Flater hun kan stå på |
| `level.push` | Den store jenta kan skyve røkelseskaret fra `from_x` til `to_x` |
| `level.smoke`, `level.hole`, `level.beans` | Der røyken stiger, hullet i mesoben og bønnene |
| `level.inside` | Hva som skjules og vises når hun er inne i mesoben |
| `parts` | Rådata for hvert bilde, også løse ting uten fast plass: kopp, bønne og røyk |

Jebenaen lages sammen med helten. `level.stand_for` viser hvor på kaffebordet den kan stå. Bildene er WebP for å holde repoet lite.

## Slik er rommet lagt opp (forslag)

1. Hun kommer fra kjøkkenet til venstre. Gangen ligger til høyre.
2. Som stor skyver hun røkelseskaret inntil mesoben, under kanten av kurven.
3. Som liten går hun gjennom strået og svever på røyken opp til hullet, 4,5 enheter over gulvet. Et vanlig hopp når 3,7.
4. Inne i foten byttes `mesob` med `mesob_inside`. Hun klatrer ned tre fletthyller til bønnene.

Krakker, kaffebord, kopper, panne og popkornkurven har flate topper hun kan hoppe på.
