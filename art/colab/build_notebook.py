"""Rebuild the self-contained Colab notebook after editing art/blender/hero.py.

Run from any directory with Python 3; no notebook dependencies required.
"""

import hashlib
import json
import textwrap
from pathlib import Path


ART = Path(__file__).resolve().parents[1]
SCRIPT = (ART / "blender" / "hero.py").read_text(encoding="utf-8")
CELLS = []


def cell(kind, text):
    content = textwrap.dedent(text).strip() + "\n"
    entry = {"cell_type": kind, "metadata": {}, "source": content.splitlines(keepends=True)}
    if kind == "code":
        entry.update(execution_count=None, outputs=[])
    CELLS.append(entry)


cell("markdown", """
    # Jebena Quest · helten, ny tegning

    Åpne denne notatboken i din vanlige, eksterne nettleser. Hvis Codex åpner
    lenken internt, bruk appens valg for å åpne lenken eksternt, eller kopier
    adressen til nettleseren. En notatboklenke kan ikke styre dette appvalget.

    **Velg Kjøretid → Kjør alle (Runtime → Run all). Du trenger ikke endre koden.**
    Vanlig CPU-kjøretid er nok; ingen GPU, skjerm eller GitHub-innlogging trengs.

    Notatboken installerer Blender fra Linux-distribusjonens signerte pakkearkiv ved behov,
    bygger figuren kun med Python og viser først en liten test (384 × 576), deretter
    ferdig PNG (2048 × 3072). Begge har ekte gjennomsiktig bakgrunn. En lys flate
    brukes bare ved visning her, og blir ikke en del av PNG-filene.

    Til slutt får du en nedlastbar ZIP med bildene, Blender-skriptet, en redigerbar
    Blender-scene og kjørelogger. Nettleseren kan be om tillatelse til nedlasting.
    En egen nedlastingsknapp lar deg prøve igjen ved behov.

    Ingen AI-genererte bilder eller eksterne teksturer brukes. Figuren er tegnet
    på nytt med varierende tusjkonturer, flettede lokker, pigmentvask og vevdetaljer.
    Kjøkkenet venter på Eyobs godkjenning av helten.
""")
cell("code", """
    import hashlib
    import importlib.util
    import json
    import os
    from pathlib import Path
    import shutil
    import subprocess
    import sys
    import zipfile

    try:
        IN_COLAB = importlib.util.find_spec("google.colab") is not None
    except ModuleNotFoundError:
        IN_COLAB = False

    ROOT = Path("/content/jebena-quest") if IN_COLAB else Path.cwd() / "jebena-colab-output"
    SCRIPT_PATH = ROOT / "art" / "blender" / "hero.py"
    RENDERS = ROOT / "art" / "renders"
    SCRIPT_PATH.parent.mkdir(parents=True, exist_ok=True)
    RENDERS.mkdir(parents=True, exist_ok=True)

    def command(args):
        result = subprocess.run(args, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        if result.returncode:
            print(result.stdout[-10000:])
            result.check_returncode()
        return result.stdout

    BLENDER = shutil.which("blender")
    if BLENDER is None:
        if not IN_COLAB or os.geteuid() != 0:
            raise RuntimeError("Åpne notatboken i Google Colab og velg Kjør alle.")
        # Keep package signatures, checksums and the system's TLS trust enabled.
        print("Installerer Blender fra det signerte systemarkivet …")
        command(["apt-get", "update", "-qq"])
        result = subprocess.run(["apt-get", "install", "-y", "--no-remove", "blender"],
                                env={**os.environ, "DEBIAN_FRONTEND": "noninteractive"},
                                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                stdin=subprocess.DEVNULL)
        if result.returncode:
            print(result.stdout[-10000:])
            result.check_returncode()
        BLENDER = shutil.which("blender")
        if BLENDER is None:
            raise RuntimeError("Blender ble ikke funnet etter installasjon. Send hele feilen.")
    if importlib.util.find_spec("PIL") is None:
        command([sys.executable, "-m", "pip", "install", "Pillow"])
    if IN_COLAB and importlib.util.find_spec("ipywidgets") is None:
        command([sys.executable, "-m", "pip", "install", "ipywidgets"])
    BLENDER_VERSION = command([BLENDER, "--version"]).splitlines()[0]
    print(BLENDER_VERSION)
    print("Klar: CPU-rendering uten skjermvindu.")
""")
cell("markdown", """
    ## Skriptet følger med

    Her ligger en full kopi av Blender-skriptet. Du trenger ikke laste opp noen filer.
    Eksisterende, forskjellig skript får en sikkerhetskopi før denne kopien skrives.
""")
cell("code", "SOURCE = " + repr(SCRIPT) + "\nEXPECTED_SHA256 = " + repr(hashlib.sha256(SCRIPT.encode()).hexdigest()) + """
assert hashlib.sha256(SOURCE.encode("utf-8")).hexdigest() == EXPECTED_SHA256
if SCRIPT_PATH.exists() and SCRIPT_PATH.read_text(encoding="utf-8") != SOURCE:
    previous = SCRIPT_PATH.read_bytes()
    suffix = hashlib.sha256(previous).hexdigest()[:12]
    backup = SCRIPT_PATH.with_name(f"hero.before-{suffix}.py")
    if not backup.exists():
        backup.write_bytes(previous)
SCRIPT_PATH.write_text(SOURCE, encoding="utf-8")
print("Blender-skriptet er på plass og kontrollert.")
""")
cell("code", """
    from PIL import Image
    from IPython.display import display, FileLink

    def check_png(path, size):
        with Image.open(path) as image:
            image.load()
            if image.mode != "RGBA" or image.size != size:
                raise RuntimeError(f"Uventet PNG-format: {image.mode}, {image.size}")
            alpha = image.getchannel("A")
            if alpha.getextrema() != (0, 255):
                raise RuntimeError("Bildet mangler synlig figur eller gjennomsiktig bakgrunn.")
            bounds = alpha.getbbox()
            if not bounds or not (0 < bounds[0] < bounds[2] < size[0] and
                                  0 < bounds[1] < bounds[3] < size[1]):
                raise RuntimeError("Figuren eller gløden er klippet av ved bildekanten.")
            # The display background is never saved into the transparent PNG.
            preview = Image.new("RGBA", size, (235, 230, 219, 255))
            preview.alpha_composite(image)
            preview.thumbnail((768, 1152))
            if size == (2048, 3072):
                preview.convert("RGB").save(RENDERS / "hero_preview.jpg", quality=95)
            display(preview.convert("RGB"))
        print(f"Kontrollert: {size[0]} × {size[1]}, RGBA, gjennomsiktig bakgrunn, fri marg.")

    def render(quality):
        output = RENDERS / f"hero_{quality}.png"
        # A failed rerun must not accidentally pass using an older PNG.
        if output.exists():
            output.unlink()
        args = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1",
                "--python", str(SCRIPT_PATH), "--", "--quality", quality,
                "--output-dir", str(RENDERS)]
        if quality == "final":
            # Avoid Blender's .blend1 backup accumulating on repeated Run all.
            blend = RENDERS / "hero.blend"
            if blend.exists():
                blend.unlink()
            args.append("--save-blend")
        print("Rendrer", quality, "…")
        result = subprocess.run(args, cwd=ROOT, text=True, stdout=subprocess.PIPE,
                                stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
        (RENDERS / f"hero_{quality}.log").write_text(result.stdout, encoding="utf-8")
        if result.returncode or not output.is_file():
            print(result.stdout[-12000:])
            result.check_returncode()
            raise RuntimeError("Blender lagret ikke PNG-filen. Send loggen over.")
        check_png(output, (384, 576) if quality == "test" else (2048, 3072))
        return output
""")
cell("markdown", """
    ## 1 · Rask test

    Først kontrolleres figuren og gjennomsiktigheten i lav oppløsning.
    Dersom noe feiler, stopper notatboken med feilen og Blender-loggen.
""")
cell("code", 'TEST_IMAGE = render("test")')
cell("markdown", """
    ## 2 · Ferdig versjon

    Samme figur og utsnitt, med høyere oppløsning og jevnere kanter.
    Den redigerbare Blender-scenen lagres også.
""")
cell("code", 'FINAL_IMAGE = render("final")')
cell("markdown", """
    ## 3 · Last ned resultatet

    ZIP-en inneholder PNG-ene med gjennomsiktig bakgrunn, skriptet, Blender-scenen,
    begge loggene og informasjon om Blender-versjonen som faktisk ble brukt.
    Hvis automatisk nedlasting blokkeres, trykk nedlastingsknappen under.

    Send det ferdige bildet eller en feilmelding tilbake, så kan figuren justeres.
""")
cell("code", """
    report = {"blender": BLENDER_VERSION, "script_sha256": EXPECTED_SHA256,
              "test": [384, 576], "final": [2048, 3072], "background": "transparent",
              "art_revision": 2}
    (RENDERS / "render_info.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    ZIP_PATH = Path.cwd() / "jebena_quest_helten.zip"
    with zipfile.ZipFile(ZIP_PATH, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for item in [SCRIPT_PATH, TEST_IMAGE, FINAL_IMAGE, RENDERS / "hero.blend", RENDERS / "hero_preview.jpg",
                     RENDERS / "hero_test.log", RENDERS / "hero_final.log", RENDERS / "render_info.json"]:
            archive.write(item, str(item.relative_to(ROOT)))
    print("ZIP-en er klar. PNG-filene har ingen visningsbakgrunn.")
    if IN_COLAB:
        from google.colab import files
        import ipywidgets as widgets
        download_button = widgets.Button(description="Last ned helten (ZIP)",
                                         layout=widgets.Layout(width="240px"))
        download_status = widgets.Output()
        def download_zip(_):
            with download_status:
                try:
                    files.download(str(ZIP_PATH))
                except Exception as error:
                    print("Tillat nedlasting i nettleseren og prøv knappen igjen.", type(error).__name__)
        download_button.on_click(download_zip)
        display(download_button, download_status)
        download_zip(None)
    else:
        display(FileLink(ZIP_PATH.name, result_html_prefix="Last ned helten: "))
""")


notebook = {
    "cells": CELLS,
    "metadata": {
        "colab": {"name": "Jebena_Quest_Helten.ipynb", "provenance": []},
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3"},
    },
    "nbformat": 4,
    "nbformat_minor": 4,
}
destination = ART / "colab" / "Jebena_Quest_Helten.ipynb"
destination.write_text(json.dumps(notebook, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print(destination)
