# Habesha-huset: felles prosjektfil

Sist oppdatert: 22. desember 2026

## Kort fortalt

Vi lager et dataspill: et plattformeventyr med gåter, der spilleren styrer en liten jente som kan krympe og vokse.

Spillet foregår i et habesha-hjem i Norge om vinteren. Habesha er et felles ord for folk fra Etiopia og Eritrea. Familien venter gjester til kaffeseremoni, men kaffebønnene er stjålet. Jenta må finne dem før gjestene kommer.

Hun har bestemorens magiske jebena, en kaffekanne av leire. Med kraften fra den kan hun bli så liten at et vanlig kjøkken blir et helt landskap, og stor igjen når hun trenger det. Hvert rom er et nivå: kjøkkenet, stua og gangen. Finalen er på den snødekte verandaen.

Spillet skal se ut som et malt papirteater: flate, håndmalte figurer i et rom med ekte dybde (2,5D). Stilen blander japansk og kinesisk tusjmaling med etiopisk kirkekunst.

Figurene og rommene tegnes med kode. Claude skriver koden. Vi bruker ikke AI-genererte bilder. Vi er i starten: helten og kjøkkenet er tegnet, og kjøkkenet kan spilles som en demo.

## Til deg som leser (ChatGPT, Gemini, Codex eller andre)

- Filen forklarer hva prosjektet er, så du slipper å gjette. Den er ikke en bestilling. Vent til Eyob ber deg om noe.
- **Bestemt** ligger fast. **Forslag** er ikke godkjent av Eyob, så ikke behandle det som fakta.
- Sier Eyob noe annet enn filen, så følg Eyob og si fra om forskjellen.
- Ikke lag AI-genererte bilder til spillet. Grafikken skal lages med kode.
- Svar Eyob på norsk.

## Bestemt

- **Sjanger:** plattformeventyr med gåter.
- **Format:** alt er i 2,5D, altså flate, malte figurer og ting i et 3D-rom med lag i dybden. Verken ren 2D eller full 3D.
- **Tegnestil:** japansk og kinesisk tusjmaling blandet med etiopisk kirkekunst, med store øyne, kraftige omriss, oker, rødt og gull. Ikke for realistisk, og lett å kjøre på maskinen.
- **Grafikk:** figurer og rom tegnes fra bunnen av med kode (Python), og Claude skriver koden. Ingen AI-genererte bilder.
- **Helt:** en liten jente i habesha kemis og netela. Hun krymper og vokser med kraften fra bestemorens magiske jebena.
- **Mål:** finne de stjålne kaffebønnene før gjestene kommer til kaffeseremoni.
- **Sted:** ett habesha-hjem i Norge om vinteren. Rommene er nivåer: kjøkkenet, stua og gangen, med finale på den snødekte verandaen, der hun blir stor igjen.
- **Spillmotor:** Godot 4.8 (standardversjonen, ikke .NET). Prosjektet ligger i `godot/`, og det kan også kjøres i nettleseren. Den eldre Three.js-versjonen ligger i `game/`.
- **Omfang:** ett hus først. Flere hus kan komme senere.

## Forslag, ikke bestemt

- **Tyven** er en skjære. Andre muligheter er en mus i veggen eller en lillebror som ville leke.
- **Slik lages grafikken:** Python-skript bygger figurene og rommene og lagrer dem som flate utklipp med gjennomsiktig bakgrunn.
- **Mapper i repoet:** tegnekoden i `art/ink`, de ferdige bildene i `art/renders` og spillet i `game`.
- **Barnerommet** venter til de tre andre rommene fungerer.
- **Bevegelse:** hun går bare til sidene, opp og ned, i ett spillag. Kameraet går tett på når hun krymper.
- **Stor** kan hun dra ut skuffer, flytte ting og løfte lokk. **Liten** kan hun klatre, krype inn i sprekker, sprette på injera og sveve på røkelsesrøyk med netelaen.
- **Plass:** hun kan bare vokse der det er plass til henne.
- **Varme:** jebenaen damper ikke i kulda, så hun kan ikke vokse i trekken eller i snøen.
- **Kjøkkenet (slik det er i demoen):** hun drar ut to skuffer som en trapp, krymper for å komme under skapet, vokser og løfter lokket av injeraen, krymper igjen og spretter opp til hyllene. Bønnene ligger oppå skapet.
- **Stua:** hun svever på røkelsesrøyken opp til et hull i mesoben og klatrer ned til bønnene.
- **Gangen:** hun setter støvler på rekke over smeltevannet, hopper over dem som liten og kryper ut under døra.
- **Verandaen:** varmen fra en lykt får jebenaen til å dampe igjen. Hun vokser og tar tilbake posen med bønner.
- **Slutten:** bønnene brennes, gjestene kommer, og kaffen serveres i tre runder: abol, tona og baraka.

**Helt åpent:** hva helten heter.

## Ordliste

- **Habesha kemis:** hvit, tradisjonell kjole med vevd bord
- **Tibeb:** den fargerike, vevde borden
- **Netela:** tynt, hvitt sjal
- **Jebena:** kaffekanne av leire
- **Mesob:** flettet kurvbord til injera
- **Injera:** mykt, flatt surdeigsbrød
- **Mitad:** rund stekeplate til injera
- **Berbere:** rød krydderblanding

## Hvor vi er nå

| Steg | Status |
|---|---|
| Spillkonsept | Første versjon er skrevet |
| 1. Finn stilen: lag helten og kjøkkenet med kode | **Her er vi.** Ny helt er tegnet og er med i demoen. Kjøkkenet er tegnet og venter på at Eyob ser det |
| 2. Test kjøkkenet med enkle former i 2,5D | **Her er vi.** Spillbar demo er laget og venter på at Eyob prøver den. Koden ligger i `game/` |
| 3. Sett inn grafikken i kjøkkenet | Gjort. Venter på at Eyob ser det |
| 4. Lag stua og gangen | Første versjon kan spilles i demoen |
| 5. Lag verandaen og slutten | Første versjon kan spilles i demoen. Venter på at Eyob prøver den |
| 6. Planlegg hus nummer 2 | Senere |

Rekkefølgen på stegene er et forslag.

### Neste steg

Eyob prøver demoen av kjøkkenet. Steg 1 er ferdig når Eyob er fornøyd og helten og kjøkkenet ser ut som de hører til samme spill.

### Grafikk

| Nr. | Hva | Status |
|---|---|---|
| 1 | Helten | Tegnet på nytt fra bunnen av, uten jebenaen i hendene. Eyob er fornøyd, og hun er med i demoen |
| 2 | Kjøkkenet | Tegnet med kode i `art/rooms/`. Venter på at Eyob ser det |

## Hvem gjør hva

- **Eyob** bestemmer og godkjenner.
- **Claude** tegner figurene og rommene med kode, lager spillkoden og oppdaterer denne filen.
- **ChatGPT** (også gjennom Codex) er reserve og kan svare på spørsmål om prosjektet.
- **Gemini** kjenner prosjektet og kan svare på spørsmål, men lager ikke grafikken.

## Slik skal det se ut

Dette beskriver utseendet for den som lager grafikken med kode. Det er ikke prompter til en bildegenerator.

### Felles stil

- Flate utklipp i et 3D-rom, som et papirteater. Kameraet ser scenen fra siden, med tydelig forgrunn, mellomgrunn og bakgrunn.
- Myke penselstrøk, kraftige mørke omriss, store mandelformede øyne og enkle former.
- Oker, dypt rødt og gull sammen med svart tusj.
- Ikke realistisk, ikke anime og ikke blank 3D. Ingen tekst i grafikken.

### 1. Helten

- En modig og nysgjerrig jente på rundt 9 år, med brun hud og mørkt, flettet hår.
- Hvit habesha kemis med fargerik, vevd tibeb-bord, og hvit netela over skuldrene.
- Hun holder en liten, svart jebena av leire med et svakt, gyllent skinn.
- Hele kroppen vises, vendt mot høyre og litt på skrå mot kameraet, i en avslappet positur.
- Tydelig silhuett, gjennomsiktig bakgrunn, ingen skygge på bakken.

### 2. Kjøkkenet

Kjøkkenet ses av en som er liten som en kaffekopp, så alt virker gigantisk. Bredt format, sett fra siden, uten mennesker eller dyr. Varmt lys inne og kaldt lys ute.

- **Forgrunn:** den mørke kanten av en mesob og en liten kaffekopp uten hank, delvis utenfor bildekanten.
- **Mellomgrunn:** en kjøkkenbenk med glass med rød berbere, en rund mitad, stablet injera og en svart jebena. De flate toppene er i ulik høyde, så en figur kan hoppe mellom dem.
- **Bakgrunn:** en lys, enkel kjøkkenvegg og et vindu mot en blå, snødekt norsk vinterkveld.

## Logg

- **22.12.2026:** Konseptet er skrevet. Tegnestilen og 2,5D er bestemt. Promptene for stilen, helten og kjøkkenet er klare. Denne filen er opprettet.
- **22.12.2026:** Filen er flyttet til GitHub-repoet jaxlami/jebena-quest. Det er utgaven der som gjelder og holdes oppdatert.
- **22.12.2026:** Filen starter nå med en enkel beskrivelse av spillet, skrevet for både ChatGPT og Gemini.
- **22.12.2026:** Eyob har bestemt at grafikken lages med kode, i Blender eller noe lignende, og ikke med AI-genererte bilder. Bildepromptene er tatt ut og erstattet med beskrivelser av utseendet.
- **22.12.2026:** Eyob har bestemt at ChatGPT skriver Blender-koden, og at den kjøres i Google Colab. Gemini lager ikke grafikken.
- **22.12.2026:** Eyob har godkjent første versjon av helten. En spillbar demo av kjøkkenet er laget med midlertidige former.
- **22.12.2026:** Helten er tegnet på nytt fra bunnen av, og hun holder ikke lenger jebenaen hele tiden. Den nye helten er satt inn i demoen, og jebenaen står på benken.
- **22.12.2026:** Claude tegner nå grafikken fra bunnen av med kode, i stedet for at ChatGPT skriver Blender-kode. Eyob har godkjent den nye helten. Kjøkkenet, stua og gangen tegnes videre.
- **22.12.2026:** Kjøkkenet er tegnet med kode og satt inn i demoen, med utsikt, pynt og lys i egne lag. Felles pensler og lagregler for rommene ligger i `art/rooms/`.
- **22.12.2026:** Stua og gangen kan spilles. I stua løfter røkelsesrøyken henne inn i mesoben, og i gangen hopper hun på støvler over smeltevannet. Som liten kan hun sveve på sjalet og klatre. Eyob liker rommene og vil nå ha mer liv i jenta.
- **22.12.2026:** Verandaen kan spilles, så hele huset har en slutt. Hun bærer en glo gjennom vinden, tenner bålet og danser om kapp med skjæra, som gir fra seg bønnene og blir med på kaffen. Skjæra dukker opp i alle rommene og gir bort fjær med etiopiske ordtak når hun danser. Hver fjær gir et nytt sjal. Spillet har fått musikk i etiopiske skalaer, og det husker hva som er funnet. Dette er Claudes forslag, laget etter at Eyob ba om flere kreative ideer.
- **22.12.2026:** Eyob har bestemt at spillet flyttes til Godot.
- **22.12.2026:** Hele spillet kjører i Godot, med alle fire rommene, gåtene og musikken fra Three.js-versjonen. Nytt er ekte lys og skygger, partikler, mykere bevegelser og støtte for håndkontroll.
