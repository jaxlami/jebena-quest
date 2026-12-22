# Helten · ny tegning

En original figur bygget med Python i Blender: flate former, trykkvarierte
tusjkonturer med svak pigmentblødning, vevd tibeb, sammenflettede hårlokker,
lag med pigmentvask og svak gyllen glød. Ingen AI-genererte bilder eller
eksterne teksturer. PNG-ene viser hele figuren mot høyre i et ortografisk
sideutsnitt. Bakgrunnen er gjennomsiktig, uten gulv eller bakkeskygge.

## I Google Colab

1. Åpne `art/colab/Jebena_Quest_Helten.ipynb` i Google Colab i din vanlige,
   eksterne nettleser, enten fra GitHub eller ved å laste opp notatbokfilen.
   Hvis Codex åpner lenken internt, velg å åpne eksternt i appen eller kopier
   adressen til nettleseren. Lenken kan ikke selv styre Codex-appens nettleservalg.
2. Velg **Kjøretid → Kjør alle**. Vanlig CPU er nok; koden trenger ingen endringer.
3. Se først testen på 384 × 576, så versjonen på 2048 × 3072.
4. Last ned ZIP-en. Den inneholder begge PNG-ene, skriptet, den redigerbare
   Blender-scenen, en JPG-forhåndsvisning med lys bakgrunn, kjørelogger og faktisk
   Blender-versjon.

Notatboken inneholder hele skriptet og krever derfor ingen GitHub-innlogging.
Den installerer Blender ved behov via systemets signerte pakkearkiv. Blender-
versjonen i Colab avhenger av Colabs Linux-distribusjon og skrives ut ved kjøring.
Visningsbakgrunnen i notatboken lagres aldri i PNG-filene. Ved feil: send
feilmeldingen og loggen tilbake.

## Direkte med Blender

Kjør fra roten av repoet:

```sh
blender -b --factory-startup --python-exit-code 1 --python art/blender/hero.py -- --quality test
blender -b --factory-startup --python-exit-code 1 --python art/blender/hero.py -- --quality final
```

Resultatene skrives til `art/renders/hero_test.png` og `art/renders/hero_final.png`.
`art/renders/hero_preview.jpg` er kun en forhåndsvisning med lys bakgrunn,
laget av notatboken; de to PNG-filene beholder gjennomsiktigheten.
Bruk `--output-dir /valgfri/mappe` etter `--` for en annen målmappe, og
`--save-blend` for å lagre scenen. CPU brukes; skjermvindu og GPU er ikke nødvendig.

Ved endringer i skriptet: kjør `python3 art/colab/build_notebook.py` for å oppdatere
den innebygde kopien i notatboken. Generatoren bruker bare Python-standardbiblioteket.

## Validering

Skriptet og hele notatbokens Python-flyt er kjørt i Codex-skymiljøet med
Blender 4.3.2. Test- og fulloppløst PNG er rendret, visuelt kontrollert og sjekket
for RGBA, gjennomsiktighet og fri marg. Selve Google Colab-tjenesten og installasjon
av Blender i en ny Colab-kjøretid er ikke testet her.

Den nye tegningen erstatter det første stilforsøket og venter på Eyobs godkjenning.
Kjøkkenet er ikke påbegynt.
