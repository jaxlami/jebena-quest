# Demoen

Et lite plattformspill i nettleseren, laget med [Three.js](https://threejs.org) (ligger i `lib/`). Ingen installasjon og ingen byggesteg.

## Kjør den selv

```sh
python3 -m http.server 8000 -d game
```

Åpne så http://localhost:8000. Filen må åpnes gjennom en slik server, ikke ved å dobbeltklikke på den.

| Tast | Handling |
|---|---|
| ← → eller A og D | Gå |
| Mellomrom, ↑ eller W | Hopp. Hold inne som liten for å sveve på sjalet eller klatre |
| Q eller Shift | Bli liten eller stor |
| E | Dra, løft, ta med jebenaen og hell kaffe (bare som stor) |
| F | Dans eskista. Danser hun nær skjæra, får hun en fjær med et ordtak |
| C | Bytt sjal, når hun har fått flere |
| ↓ eller S | Hopp ned fra en flate |
| H, R og M | Hint, start på nytt, lyd |

På mobil vises det knapper på skjermen.

## Filer

- `game.js`: motoren, altså bevegelsen, kameraet, lyden og styringen
- `hero.js`: alt helten gjør med kroppen og ansiktet. Prøv bevegelsene i `test/hero.html`
- `music.js`: musikk og lyder, laget mens spillet går. Notene står i `SONGS`, én liste for hvert rom
- `extras.js`: skjæra, englenes øyne, ordtakene, sjalene og det som lagres i nettleseren
- `rooms.js`: kjøkkenet, stua, gangen og verandaen, med flatene, gåten og det som beveger seg i hvert rom
- `paint.js`: midlertidige former, tegnet med kode
- `build_art.py`: gjør ferdige bilder fra `art/renders` klare for spillet
- `test/playthrough.js`: spiller gjennom alle rommene automatisk (krever Playwright). Ett rom: `node game/test/playthrough.js /tmp/bilder veranda`

## Bytt ut de midlertidige formene

1. Lagre bildet som `art/renders/kitchen/<navn>.png` med navnet fra tabellen.
2. Kjør `python3 game/build_art.py` fra roten av repoet.

Bildet tar da plassen til formen med samme navn. Ett bilde kan byttes om gangen.

**Mål:** 1 enhet er 10 cm. Jenta er 13 enheter høy som stor og 2,4 som liten. Rommet er 80 enheter bredt.

**Regler for alle bildene**

- PNG med gjennomsiktig bakgrunn, unntatt bakgrunnen og de to flatene, som dekker hele bildet.
- Motivet fyller bildet helt ut til kantene, uten luft rundt. Bildet strekkes til målet i tabellen.
- Sett rett forfra, uten perspektiv. Spillet lager dybden selv.
- På ting hun kan stå på, er den øverste bildekanten flaten hun går på.
- Ingen skygge på bakken og ingen tekst.

Lagene står bakerst til forrest. Dybden er avstanden mot kameraet.

| Navn | Mål i enheter | Piksler | Dybde | Hva |
|---|---|---|---|---|
| `kitchen_background` | 100 × 46 | 4000 × 1840 | -7 | Vegg med dør og vindu mot blå vinterkveld, uten møbler |
| `kitchen_mitad` | 6,4 × 6,4 | 640 × 640 | -5,4 | Rund mitad som står mot veggen |
| `kitchen_floor` | 100 × 33 | 2400 × 792 | vannrett | Gulvet sett rett ovenfra |
| `kitchen_counter_top` | 52 × 6,9 | 2496 × 332 | vannrett | Benkeplaten sett rett ovenfra |
| `kitchen_injera` | 5 × 1,6 | 640 × 204 | -2,5 | Stabel med injera, hun spretter på toppen |
| `kitchen_mesob_lid` | 5,8 × 5 | 696 × 600 | -2,4 | Flettet lokk som dekker injeraen |
| `kitchen_berbere_jar` | 1,7 × 1,8 | 408 × 432 | -2,4 | Glass med berbere, flat topp |
| `kitchen_cup` | 1,7 × 1,3 | 408 × 312 | -2,4 | Liten kaffekopp uten hank, flat topp |
| `kitchen_beans` | 2,2 × 2,3 | 440 × 460 | -2,4 | Posen med kaffebønner, målet i rommet |
| `kitchen_shelf` | 7 × 0,8 | 840 × 96 | -0,4 | Hylle sett forfra |
| `kitchen_spice_rack` | 8 × 2,1 | 960 × 252 | -0,4 | Hylle øverst (0,8 enheter), krydder henger under |
| `kitchen_counter` | 52 × 9 | 4056 × 702 | 0 | Benken forfra. Fra 1,4 til 13,4 enheter fra venstre er det et mørkt felt der de to skuffene står |
| `kitchen_cupboard` | 15 × 10 | 1500 × 1000 | 0 | Overskap med to dører |
| `kitchen_drawer` | 5,4 × 2,4 | 648 × 288 | 0 til 4 | Skuffefront. Samme bilde brukes to ganger |
| `kitchen_foreground_left` | 12 × 4 | 960 × 320 | 11 | Mørk mesobkant, delvis utenfor bildet |
| `kitchen_foreground_right` | 7 × 6,5 | 560 × 520 | 11 | Mørk silhuett av en jebena |

Veggen har et ekte hull der vinduet er, så utsikten ligger i et eget lag langt bak.

**Pynt uten kollisjon.** `art/renders/kitchen/layers.json` sier hvor resten av bildene står: utsikt, gardiner, lampe, gryte og så videre. Spillet setter dem inn selv. Filen lages av `art/rooms/kitchen.py`, der plasseringen står i listen `LAYERS`. `kitchen_side` er en grå vask som spillet farger og legger på sidene av skap, skuffer og hyller.

`build_art.py` lagrer kjøkkenbildene som WebP, så hele rommet er på rundt 2 MB.

## Lag et nytt rom

1. Legg bildene i `art/renders/<rom>/` sammen med `layers.json`. Alle navn begynner med navnet på rommet.
2. Kjør `python3 game/build_art.py`.
3. Legg til `ROOMS.<rom>` i `rooms.js`: `ledges` (flater), `solids` (hindringer), `nearby` og `use` (det hun kan gjøre med E), `step` (regler) og `draw` (ting som beveger seg).
4. Spill det gjennom i `test/playthrough.js`.

## Skjæra og verandaen

`python3 art/rooms/veranda.py` maler verandaen, gjestene, skjæra, fjæra og ilden. Skjæra er satt sammen av deler i `extras.js` (`makeBird`). `perches` i hvert rom er stedene hun sitter, som `[x, y, dybde]`.

På verandaen er vindens takt (`PERIOD`), lyplassene (`BOXES`) og lengden på dansene (`LENGTHS`) øverst i `ROOMS.veranda`.

## Helten og jebenaen

`build_art.py` henter dem fra `art/renders/hero/` når mappen finnes: `rig.json`, en PNG for hver kroppsdel, `jebena.png`, `jebena_glow.png` og `jebena.json`. Delene kan tegnes på nytt uten å endre koden, så lenge navnene og lerretet er de samme. Bevegelsene ligger i `hero.js`.
