# Gangen

Rommet mellom stua og verandaen: vinterklær, store støvler og smeltet snø. Alt er malt med kode, med penslene i `brush.py` og `motifs.py`.

```sh
python3 art/rooms/hallway.py                  # alle bildene, til art/renders/hallway/
python3 art/rooms/hallway.py puffer boot_red  # bare disse
python3 -m http.server 8000                   # og åpne http://localhost:8000/art/rooms/hallway.html
```

`hallway.html` viser rommet i 2,5D med samme kamera og mål som kjøkkendemoen. Det er en visning, ikke spillkode. Jenta vises når `art/renders/hero/hero_still.png` finnes.

## Til den som bygger nivået

`art/renders/hallway/layers.json` har navn, plass, mål, dybde og rolle for hvert bilde. x og y er nederste venstre hjørne i spillenheter, bortsett fra `gulv`, der z er bakkanten og h er dybden framover. `top` er høyden på flaten hun kan stå på. Ellers er formatet det samme som i kjøkkenet, med `flat`, `swing`, `foreground` og `glows`. `role` og `top` er nytt for gangen.

| Rolle | Betyr |
|---|---|
| `vegg` | Bakgrunn. Veggen har ekte hull i døråpningen, vinduet og ytterdøra, så stua og snøen ligger i egne lag bak |
| `gulv` | Vannrett flate: gulv, rye, dørmatte og smeltevann |
| `klær`, `klatre` | Henger fra overkanten og kan svaie. `klatre` er skjerfet opp til hattehylla |
| `støvel` | Fire støvler som egne bilder, så de kan flyttes. Skaftet er omtrent 2,4 bredt og begynner 0,3 inn fra venstre |
| `stå` | Overkanten er en flate: kommoden og hattehylla. Esken bak bildet lages av spillet |
| `foran` | Mørke ting nær kameraet, som tones ned når hun er liten |
| `løs` | Snøfnugg og løs kaffebønne, plasseres av spillet |

## Forslag til bane, ikke bestemt

1. Hun kommer inn fra stua, der det er varmt.
2. Smeltevannet ligger fra 33 til 56. Hun går i ullsokker, så hun snur ved vannet i begge størrelser.
3. Som stor flytter hun støvlene ut i vannet. I `layers.json` står de der de skal ende, 5,4 enheter fra hverandre. Liten hopper hun 3,7 høyt, så den lave, røde støvelen (3) står først. De andre er 3,6 til 3,9.
4. Som liten hopper hun fra støvel til støvel. Bønnene ligger i den grønne.
5. Ved ytterdøra trekker det, så hun kan ikke vokse der. Trekkstopperen er dyttet til side, og åpningen under døra er 2,6 høy. Hun er 2,4.

Rya og dørmatta har ruter og roser, ikke kors, fordi man tråkker på dem.
