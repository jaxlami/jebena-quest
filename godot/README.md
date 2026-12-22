# Jebena Quest i Godot

Hele spillet, laget for **Godot 4.8** (standardversjonen, ikke .NET). Nettleserversjonen med Three.js ligger fortsatt i `game/`.

## Åpne det på Mac

1. Åpne Godot. Se nederst eller øverst i vinduet at det står 4.8. Er versjonen eldre, hent 4.8 fra [godotengine.org](https://godotengine.org/download/macos/).
2. Trykk **Import**, og velg filen `project.godot` i denne mappen.
3. Vent til bildene er hentet inn. Det skjer bare første gang.
4. Trykk ▶ øverst til høyre, eller Cmd + B.

Vil du se et rom uten å spille, dobbeltklikk på en fil i `rooms/`, for eksempel `kitchen.tscn`. Der kan du flytte på ting, lamper og lys. Jenta og skjæra dukker først opp når spillet kjører.

Pass på: flatene hun kan stå på, står i skriptet til rommet. Flytter du et skap, må tallene i `kitchen.gd` følge med.

## Styring

| Tast | Håndkontroll | Handling |
|---|---|---|
| ← → eller A og D | Styrekors eller venstre stikke | Gå |
| Mellomrom, ↑ eller W | A | Hopp. Hold inne som liten for å sveve på sjalet eller klatre |
| Q eller Shift | Y | Bli liten eller stor |
| E | X | Dra, løft, ta med jebenaen og hell kaffe |
| F | B | Dans eskista |
| ↓ eller S | Styrekors ned | Hopp ned fra en flate |
| C | Høyre skulderknapp | Bytt sjal |
| H, R og M | Tilbake og start | Hint, start på nytt, lyd |

## Filer

- `main.tscn`: kameraet, scenelyset og miljøet
- `scripts/game.gd`: bevegelsen, kameraet og styringen
- `scripts/hero.gd`: alt helten gjør med kroppen og ansiktet
- `scripts/magpie.gd`, `eyes.gd`: skjæra og englene som følger med
- `scripts/fx.gd`: gnister, damp, støv og snø
- `scripts/hud.gd`: startsiden, knappene og meldingene
- `scripts/sound.gd`, `save.gd`: lyden og det som huskes
- `rooms/`: en scene med det som synes, og et skript med gåten, for hvert rom
- `scripts/paint.gd`: ett malt utklipp. Velg bilde, størrelse og rekkefølge i Godot
- `shaders/`: papiret, lyset på penselstrøkene, skyggene og stoffet som bøyer seg

## Endre noe

- **Nye bilder:** kjør `python3 game/build_art.py` og så `python3 godot/tools/build_rooms.py <rom>`. Det siste skriver over scenen til rommet.
- **Musikk og lyder:** notene står i `tools/build_sound.py`.
- **Test:** `godot --headless --path godot -s test/playthrough.gd -- kitchen` spiller gjennom kjøkkenet. Bytt ut med `living_room`, `hallway`, `veranda` eller `magpie`.
- **Til nettleseren:** `godot --headless --path godot --export-release Web`. Resultatet havner i `build/web`.

Skriftene er Grenze, Grenze Gotisch, Noto Serif Ethiopic og piler fra Noto Sans Math, alle med åpen lisens (se `fonts/`).
