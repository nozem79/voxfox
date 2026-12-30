# VoxFox

Een schermlezer en dicteerprogramma voor Linux met een grafische (GTK4)
interface, stemkeuze en snelheidsregeling. Gebouwd op
[Piper](https://github.com/rhasspy/piper) (tekst-naar-spraak) en
[faster-whisper](https://github.com/SYSTRAN/faster-whisper) (spraak-naar-tekst).

VoxFox is bedoeld voor wie de computer met stem en oren wil *gebruiken* — een
lang artikel laten voorlezen tijdens de afwas, een e-mail dicteren zonder het
toetsenbord aan te raken, of een stuk code laten terugvoorlezen om een fout te
horen.

> De huidige versie is de GTK4-build, verpakt als `.deb` en `.rpm`. De oudere
> Tkinter-versie wordt niet meer onderhouden.

## Installatie

Download het pakket voor jouw systeem van de
[Releases-pagina](https://github.com/nozem79/voxfox/releases): bij elke versie
staan een `.deb` (Debian, Ubuntu, Mint) en een `.rpm` (Fedora).

**Debian, Ubuntu, Linux Mint** (en andere Debian-gebaseerde distributies):

```bash
sudo apt install ./voxfox_*_all.deb
```

**Fedora** (en andere RPM-gebaseerde distributies):

```bash
sudo dnf install ./voxfox-*.noarch.rpm
```

**Nix / NixOS:**

```bash
nix run github:nozem79/voxfox
```

Zie `packaging/nix/NIXOS.md` voor systeembrede installatie en een paar
dingen die de moeite waard zijn om bij eerste gebruik te controleren.

`apt` haalt de runtime-afhankelijkheden binnen (`python3-gi`,
`gir1.2-gtk-4.0`, `python3-pyatspi`, `at-spi2-core`) en beveelt de optionele
hulpmiddelen aan die sommige functies gebruiken (`tesseract-ocr`,
`poppler-utils`, `xdotool`, `wmctrl`, `gnome-screenshot`, `spectacle`,
`wl-clipboard`, `wtype`, `python3-pip`,
audiobibliotheken). Start via het programmamenu (onder *Toegankelijkheid*) of
met `voxfox`.

De `.deb` installeert alleen het programma. De Piper-engine, de standaardstemmen,
faster-whisper (dicteren) en de OCR-extra's worden **per gebruiker** bij het
eerste gebruik gedownload — klik op *Nu installeren* in de melding die de app
toont als Piper ontbreekt, of draai het headless:

```bash
voxfox --setup      # Piper-engine + standaardstemmen + faster-whisper + OCR-extra's
```

Terwijl een model of stem downloadt, verschijnt er onder de statusregel een
voortgangsbalk zodat je ziet hoe ver de download is.

## Eerste keer

Bij de eerste start merkt VoxFox dat Piper nog niet is geïnstalleerd en biedt
aan alles in te stellen. De setup downloadt:

- de Piper-binary naar `~/.piper/`
- twee standaardstemmen: Brits-Engels (`en_GB-alba-medium`) en Nederlands
  (`nl_NL-pim-medium`)
- `faster-whisper` (voor lokaal dicteren), via `pip --user`

Bij de eerste start wordt ook `~/.config/voxfox/state.json` aangemaakt (je
instellingen) en wordt er gelogd naar `~/.cache/voxfox/voxfox.log`.

Voor hover-voorlezen moet de toegankelijkheidsbus aanstaan. Het venster
*Installatiehulp…* in het menu kan die voor je aanzetten (het zet de
GNOME-instelling `toolkit-accessibility` om); herstart daarna het
betreffende programma (en start Chromium-browsers met
`--force-renderer-accessibility`).

## Het venster

Het hoofdvenster is bewust klein en omsluit zijn inhoud. Standaard zijn de
knoppen **Voorlezen**, **Stop**, **Dicteren**, **Muis**, **Scherm** en
**Bestand**, plus de taalwisselknop. **Pauze**, **Vertaal** en **Typen** zijn er
ook, maar staan standaard uit. Je kunt elke knop tonen of verbergen, de volgorde
wijzigen en de hele interface schalen naar 75 %, 100 % of 125 % — allemaal onder
**Instellingen → Weergave** (zie hieronder).

Tijdens het voorlezen wordt de knop **Voorlezen** de knop **Pauze** (en daarna
**Verder**), zodat een aparte pauzeknop zelden nodig is. Bij een langere tekst
laat een dunne balk onder de knoppen zien hoe ver VoxFox is. Tijdens het
dicteren wordt de knop Dicteren rood, heet hij **Stop** en knippert het
pictogram.

De titelbalk heeft één **Menu**-knop (drie streepjes) met: *Instellingen*,
*Typen en uitspreken*, *Bibliotheek*, *Geschiedenis*, *Live transcriptie*,
*Installatiehulp…*, *Over VoxFox* en *Afsluiten* (Ctrl+Q). Houd de muis even
stil op een knop om in één zin te zien wat hij doet en welke sneltoets erbij
hoort.

Onder de knoppen verschijnt een statusregel zolang er iets gebeurt; daarna
verbergt die zich weer. De statusregel is een live-gebied, zodat een schermlezer
meldingen als "Aan het voorlezen…" automatisch voorleest. Net daaronder toont
een voortgangsbalk de voortgang van een lopende download.

| Knop      | Functie                                                        |
|-----------|----------------------------------------------------------------|
| Voorlezen | Lees de geselecteerde tekst voor; tijdens het voorlezen: Pauze / Verder |
| Stop      | Stop direct met voorlezen                                     |
| Pauze     | Pauzeer / ga verder (staat standaard uit)                     |
| Dicteren  | Neem je stem op; Whisper zet het om en typt het               |
| Muis      | Zweefvoorlezen aan/uit (werkt ook in VoxFox zelf)             |
| Scherm    | Trek een vak om een stuk scherm en lees de tekst voor (OCR)   |
| Bestand   | Open een document, pdf of afbeelding en lees het voor         |
| Vertaal   | Vertaal de selectie en lees die voor (staat standaard uit)    |
| Typen     | Open Typen en uitspreken (staat standaard uit; ook in het menu) |
| Taal      | Wissel tussen Taal 1 en Taal 2                                |

Instellingen is een lijst met onderdelen aan de linkerkant: *Talen*,
*Uitspraak*, *Dicteren*, *Vertalen en AI*, *Sneltoetsen*, *Weergave*,
*Aanraakknop* en *Algemeen*. Wijzigingen worden meteen bewaard.

## Tekst voorlezen

Selecteer tekst in een willekeurig programma en druk op **Voorlezen** (of je
sneltoets). De tekst wordt voorgelezen met de stem van het actieve slot. Lange
stukken worden in delen geknipt en achter elkaar voorgelezen, zodat je onderweg
kunt **Pauzeren** en **Stoppen**.

Wanneer de tekst uit OCR komt of uit een selectie die alleen is afgebroken
(bijvoorbeeld gekopieerd uit een pdf), voegt VoxFox die afgebroken regels eerst
samen tot echte alinea's, zodat hij niet middenin een zin pauzeert. Dat kun je
uitzetten onder *Instellingen → Algemeen* (zie hieronder).

## Twee taalslots

VoxFox houdt twee onafhankelijke stemslots bij — *Taal 1* en *Taal 2* — elk met
een eigen taal, stem en snelheid. De taalwisselknop schakelt er in één klik
tussen, veel sneller dan een keuzelijst heropenen als je regelmatig in twee
talen leest. De interfacetaal volgt slot 1. Verander je de taal van een slot,
dan kiest VoxFox zelf de beste stem voor die taal.
Je stelt beide slots in onder Instellingen, Talen, elk op een eigen tabblad.

Elk slot heeft een **spraakmotor**:

- **Piper** (ingebouwd, de standaard) — snelle, natuurlijke offline stemmen die
  VoxFox voor je downloadt.
- **Speech-dispatcher** — gebruik de stemmen van andere programma's op je
  computer, zoals espeak-ng, RHVoice of het betaalde Voxin. Kies een *module*
  en daarna een *stem*. Deze keuze zie je alleen als speech-dispatcher is
  geïnstalleerd (met het Python-deel, `python3-speechd`). Heeft een programma
  als Pied modules verborgen, dan meldt VoxFox dat en biedt het **Beschikbaar
  maken** aan.

Elk slot heeft ook een **voorbeeld**: typ een zin (standaard "Dit is een
voorbeeldstem, klinkt dit goed?" in de taal van het slot) en druk op
**Afspelen** om de stem te horen met de huidige snelheid en toonhoogte.

### Taal automatisch herkennen

Zet **Taal automatisch herkennen** aan onder Instellingen, Talen, en VoxFox
leest elke tekst voor met het slot waarvan de taal bij de tekst past. Alleen de twee slottalen komen
in aanmerking: met Engels in slot 1 en Nederlands in slot 2 gebruikt een
Engelse tekst slot 1 en een Nederlandse tekst slot 2. Een tekst in een derde
taal, een heel korte tekst of een onduidelijk geval gebruikt het slot dat nu
actief is. Voorlezen met de muis en voorlezen tijdens het typen blijven zoals
ze waren. Hiervoor is het kleine pakket `python3-langdetect` nodig. De deb en rpm
bevelen het aan, dus meestal staat het er al; zo niet, dan installeert VoxFox
het zodra je de optie aanzet.

## Uitspraakwoordenboek

VoxFox kan woorden herschrijven voordat ze worden uitgesproken — handig voor
namen, afkortingen en leenwoorden die de stem verkeerd uitspreekt. Twee lagen
werken samen:

![Hoe de twee uitspraaklagen samenwerken](docs/img/pronunciation-layers-nl.svg)

- **Ingebouwd** — een community-woordenboek (`dicts/*.json`) dat met VoxFox
  meekomt en altijd actief is. Het staat nergens in Instellingen, zodat het
  kan blijven groeien zonder je lijst vol te zetten.
- **Van jou** — open *Instellingen → Uitspraak* om het woordenboek voor de
  taal van slot 1 te bewerken. Voeg regels toe als *woord → uitspreken als*
  (bijv. `VoxFox → Voks-foks`, `GUI → goe-wie`), en gebruik de ▶-knop bij
  elke regel om dat ene woord te beluisteren. Een regel die jij toevoegt,
  wint altijd van de ingebouwde versie voor dat woord.

Matching gebeurt op hele woorden en hoofdletterongevoelig, en de regels
gelden voor alles wat in die taal wordt voorgelezen (Voorlezen, Zweven,
OCR). Jouw regels worden per taal opgeslagen in je instellingenbestand.

## Geschiedenis

VoxFox onthoudt je laatste 20 voorgelezen en gedicteerde items. Open *Menu →
Geschiedenis* om ze te zien: elk item kun je opnieuw laten voorlezen (▶) of naar
het klembord kopiëren om het te plakken waar je wilt. **Alles wissen** leegt de
lijst. Opgeslagen in `~/.config/voxfox/history.json`.

(Kopiëren in plaats van opnieuw typen: VoxFox staat altijd-bovenop en houdt
focus, dus getypte tekst zou in het verkeerde venster belanden — met kopiëren
plak je het waar je het echt wilt.)

## Typen en uitspreken

*Menu → Typen en uitspreken* (of de knop **Typen**, als je die hebt aangezet)
opent een venster waarin je een tekst typt en VoxFox hem uitspreekt: voor
mensen die niet (of even niet) kunnen praten, en om te horen hoe een tekst
klinkt.

- Typ en druk op **Enter** om de tekst uit te spreken; **Shift+Enter** begint
  een nieuwe regel, **Escape** stopt. Selecteer een stuk tekst om alleen dat
  stuk uit te spreken.
- Na het uitspreken blijft de tekst geselecteerd: typen begint een nieuwe
  tekst, Enter zegt dezelfde tekst nog eens. Of zet een vinkje bij
  *Tekstvak leegmaken na uitspreken*.
- *Elk woord voorlezen tijdens het typen* zegt elk woord zodra het af is.
- *Eerder gezegd* toont de laatste 10 zinnen; klik op een zin om hem opnieuw
  te laten zeggen, of op het potloodje om hem terug in het tekstvak te zetten.
  De zinnen staan ook in Geschiedenis; **Lijst wissen** haalt ze uit allebei
  weg.
- **A− / A+** (of Ctrl+plus / Ctrl+min) veranderen de tekstgrootte; de
  taalknop wisselt tussen Taal 1 en 2.
- **Volledig scherm** (rechtsboven, of F11). Zolang het venster volledig scherm
  of gemaximaliseerd is, wordt het kleine hoofdvenster van VoxFox
  geminimaliseerd, zodat het er niet overheen staat; daarna komt het terug.
- Ook `voxfox --type-speak`, en een sneltoets die je kunt instellen bij
  *Instellingen → Sneltoetsen* (standaard geen).

### Tegels

Zet **Tegels** aan, dan wordt het tekstvak ongeveer twee regels hoog en wordt
de rest van het venster een bord met tegels. Druk op *Ik*, *heb* en *dorst*
en je hebt "Ik heb dorst"; **Uitspreken** (of Enter) zegt de zin. Elke tegel
wordt uitgesproken als je erop drukt (*Tegel uitspreken bij aantikken*),
**Woord weg** haalt het laatste woord weg, en na het uitspreken begint de
volgende tegel een nieuwe zin.

- Kant-en-klare tegels voor Nederlands, Engels, Duits, Frans en Spaans (andere
  talen krijgen de Engelse), met voorbeeldzinnen bovenaan.
- Elke kant-en-klare tegel heeft een pictogram links van de tekst (50
  SVG-plaatjes in `icons/tiles/`, voor alle vijf de talen). Een bord dat je
  in 6.1 hebt aangepast krijgt ze één keer, op de tegels die nog hun
  kant-en-klare tekst hebben en geen eigen afbeelding.
- Kleuren per soort woord, zoals op veel communicatieborden: personen geel,
  doe-woorden groen, beschrijvingen blauw, dingen en gevoelens oranje,
  sociale woorden roze, vragen paars, zinnen grijs.
- **Tegels aanpassen**: klik op een tegel om de tekst of soort te veranderen,
  hem naar voren of achteren te verplaatsen, of weg te halen (na een vraag);
  sleep een tegel naar een andere tegel om hem daarheen te verplaatsen;
  **Nieuwe tegel** voegt er een toe; **Standaardtegels** zet de kant-en-klare tegels terug (na
  een vraag). Elke taal heeft zijn eigen tegels.

### Afbeeldingen op tegels

In het venster van een tegel voeg je met **Afbeelding kiezen…** een icoon of
foto toe (PNG, JPEG, SVG, WebP of GIF). Met **Plaats** zet je hem links
(standaard), rechts of in het midden boven de tekst; de tekst wordt dan iets
kleiner zodat alles past.

- Afbeeldingen zijn hooguit 50 kB; een grotere wordt vanzelf verkleind
  (iconen blijven waar mogelijk PNG, foto's worden JPEG).
- De eerste keer vraagt VoxFox waar de map voor tegelafbeeldingen moet komen
  (standaard: in de VoxFox-documentenmap) en maakt hem aan. Later verander je
  dat bij *Instellingen → Algemeen*; de afbeeldingen gaan mee.
- Het kiesvenster opent in de map waar de vorige afbeelding vandaan kwam.

## Instellingen → Algemeen

Het onderdeel *Algemeen* bevat:

- **Afgebroken regels samenvoegen tot alinea's** (standaard aan) — het
  samenvoeggedrag beschreven onder *Tekst voorlezen*. Zet het uit om elke regel
  apart voor te lezen, wat je wilt bij lijsten, code of adressen.
- **Instellingen importeren/exporteren** — sla de huidige configuratie op als
  JSON-bestand en zet 'm terug op een andere machine. Stemmen waarnaar een
  geïmporteerd bestand verwijst, worden bij het eerste gebruik automatisch
  gedownload.
- **Documenten** — de map van de bibliotheek, en de **map voor
  tegelafbeeldingen** van Typen en uitspreken, elk met **Wijzigen…**.

```bash
# Op de bronmachine: Instellingen → Algemeen → Exporteren naar voxfox-settings.json
scp voxfox-settings.json andere-machine:~/
# Op de andere machine: open VoxFox, Instellingen → Algemeen → Importeren
```

## Instellingen → Weergave

Met het onderdeel *Weergave* pas je de knoppenbalk en het uiterlijk aan:

- **Interfacegrootte** — schaal het hele venster naar 75 %, 100 % of 125 %.
  Handig op high-DPI-schermen of als je grotere klikdoelen wilt.
- **Licht of donker** — *Zoals het systeem* (standaard), *Licht* of *Donker*.
  VoxFox gebruikt de lichte of donkere variant van je bureaubladthema als die
  er is.
- **Knopweergave** — toon de knoppen als *alleen icoon*, *icoon en tekst* of
  *alleen tekst*. Bij alleen-icoon blijft de tekst beschikbaar als tooltip, en
  schermlezers blijven in elke stand de knopnamen aankondigen.
- **Oriëntatie** — zet de knoppen *horizontaal* (rijen, de standaard) of
  *verticaal* (een smalle kolom die je aan de rand van je scherm kunt
  parkeren). Verticaal met alleen-icoon geeft de smalste vorm: de titelbalk
  krimpt tot alleen een sluitknop en de menuknop verhuist naar onderin de
  kolom.
- **Venster** — *Boven andere vensters blijven*.
- **Knoppen** — toon of verberg elke knop met een vinkje en wijzig de volgorde
  met de pijltjes omhoog/omlaag. *Pauze*, *Vertaal* en *Typen* staan standaard
  uit; zet ze hier aan. De indeling wordt onthouden.

Het onderdeel *Sneltoetsen* wordt behandeld onder **Sneltoetsen** hieronder.

## Spraak-naar-tekst (Whisper)

Klik op **Dicteren** om de opname te starten, klik nogmaals om te stoppen. De
omgezette tekst wordt dan getypt waar je cursor staat. Lange dictaten (meer dan
~200 tekens) worden via het klembord geplakt in plaats van getypt, zodat ze
direct verschijnen.

De instellingen staan op het tabblad *Dicteren*:

- **Model** — groter = nauwkeuriger maar trager en meer geheugen:
  - `tiny` — snelst, zwakke nauwkeurigheid
  - `base` — snel, prima voor Engels
  - `small` — aanbevolen standaard; goed meertalig
  - `medium` — beter, ~1,5 GB
  - `large-v3` — best, ~3 GB en traag op de CPU
  - `parakeet-v3` — NVIDIA Parakeet (sinds 6.3): bijna zo nauwkeurig als
    `large-v3` en snel op een gewone processor, zonder videokaart. 25
    Europese talen (Nederlands, Engels, Duits, Frans, Spaans en meer); voor
    andere talen gebruikt VoxFox Whisper `small`. Ongeveer 670 MB. De knop
    **Spraakherkenning installeren** installeert hiervoor `onnx-asr`.
- **Spraakherkenning** — alleen zichtbaar als Myna geïnstalleerd is: *VoxFox
  (eigen model)* of *Myna* (zie onder)
- **Compute** — *Auto* gebruikt een NVIDIA-GPU als die wordt gevonden (CUDA +
  cuDNN), anders de CPU, en valt terug op de CPU als de GPU niet start
- **Microfoon** — kies een specifiek invoerapparaat of laat op *Standaard*
- **Transcriptie bevestigen voor het typen** — toon eerst een voorbeeldvenster met de transcriptie, zodat je die kunt nakijken en bewerken, en kopieer die daarna naar het klembord om zelf te plakken met Ctrl+V (in plaats van dat VoxFox het typt)
- **Max. opnameduur** — opnemen stopt automatisch na dit aantal seconden (standaard 120), ook als Spreken/Stop nooit meer wordt ingedrukt; een vangnet als dictatie per ongeluk aan blijft staan. Wordt zowel door VoxFox zelf afgedwongen als, een paar seconden later, door het OS, zodat een vergeten opname niet kan doorlopen zelfs als VoxFox niet meer reageert
- **Backend** — *Lokaal* (draait faster-whisper hier) of *Remote API* (zie onder)

De taal van het actieve slot wordt als hint aan Whisper meegegeven, wat veel
betrouwbaarder is dan automatisch detecteren. Modellen worden bij het eerste
gebruik gedownload en gecachet onder `~/.cache/huggingface/`; gebruik de
downloadknop naast de modellijst om er vooraf één op te halen (met
voortgangsbalk). Het Parakeet-model staat in plaats daarvan in
`~/.local/share/voxfox/models/`, zodat je het makkelijk vindt en weghaalt.

### Myna (het dicteren van Ubuntu zelf)

Ubuntu 26.10 heeft [Myna](https://github.com/canonical/myna), een offline
dicteerprogramma. Als Myna draait, kun je op het tabblad *Dicteren* bij
**Spraakherkenning** kiezen. Met *Myna* start en stopt de knop Dicteren (en
`Super+W`) Myna: Myna neemt op, herkent en typt de tekst zelf, en de knop
wordt rood zolang Myna luistert. De taal en het model van Myna kies je in de
instellingen van Myna. Omdat VoxFox de tekst niet ziet, komen deze dictaten
niet in Geschiedenis. Draait Myna niet, dan gebruikt Dicteren het eigen model
van VoxFox en meldt dat. Live transcriptie gebruikt altijd het eigen model.

### GPU-notities

*Auto* versnelt de grotere modellen als een CUDA-runtime en cuDNN aanwezig zijn.
Op oudere NVIDIA-kaarten (Pascal, bijv. een Tesla P40) gebruikt VoxFox het
`int8`-computetype in plaats van `float16` (dat zou crashen of traag zijn) en
loopt het de computetypes af voordat het terugvalt op de CPU. Piper TTS gebruikt
de meegeleverde CPU-build — die is al sneller dan realtime, dus daar is geen
GPU-build voor.

### Remote Whisper-API

Heb je een server met een GPU, stuur de transcriptie daar dan heen in plaats van
Whisper op de laptop te draaien. VoxFox spreekt de OpenAI Audio-API
(`POST /v1/audio/transcriptions`), die de meeste zelf-gehoste Whisper-servers
implementeren:

- [faster-whisper-server / Speaches](https://github.com/speaches-ai/speaches)
- [whisper.cpp server](https://github.com/ggerganov/whisper.cpp/tree/master/examples/server)
- [LocalAI](https://localai.io/) met de Whisper-backend
- de gehoste Whisper-API van OpenAI zelf

Zet **Backend** op *Remote API* en vul in:

- **URL** — de basis-URL, bijv. `http://gpu-box:8000/v1`. Schuine strepen aan
  het eind maken niet uit; VoxFox plakt er `/audio/transcriptions` achter.
- **Model** — de naam die je server verwacht (bijv.
  `Systran/faster-whisper-large-v3`, of `whisper-1` / `gpt-4o-transcribe` voor
  OpenAI).
- **API-sleutel** — optioneel; leeg voor de meeste zelf-gehoste servers.

Klik op **Test** om de verbinding te controleren zonder op te nemen. Is de
remote-server onbereikbaar of geeft die een fout tijdens het dicteren, dan valt
VoxFox terug op het lokale model zodat je de opname niet verliest, en de
statusregel meldt dat.

#### Voorbeeld: OpenAI

| Veld         | Waarde                             |
|--------------|------------------------------------|
| URL          | `https://api.openai.com/v1`        |
| Model        | `whisper-1` of `gpt-4o-transcribe` |
| API-sleutel  | `sk-...` (je OpenAI-API-sleutel)   |

#### Voorbeeld: faster-whisper-server (zelf-gehost op een GPU-machine)

```bash
docker run --gpus all -p 8000:8000 fedirz/faster-whisper-server:latest-cuda
```

| Veld         | Waarde                            |
|--------------|-----------------------------------|
| URL          | `http://gpu-box.local:8000/v1`    |
| Model        | `Systran/faster-whisper-large-v3` |
| API-sleutel  | (laat leeg)                       |

## Live transcriptie

VoxFox kan laten zien wat er om je heen gezegd wordt, als grote, doorlopend
bijgewerkte tekst — bruikbaar als persoonlijke ondertiteling voor iedereen
die geschreven taal makkelijker volgt dan gesproken taal, bijvoorbeeld bij
een vorm van afasie of gehoorverlies. Zet het aan via **VoxFox-menu → Live
transcriptie**; er opent dan een apart venster dat meteen begint te luisteren.

Het venster is vrij te schalen en staat los van het hoofdvenster, zodat je
het kunt neerzetten waar het jou uitkomt. Het heeft eigen bediening:

- **A− / A+** in de titelbalk passen de tekstgrootte aan (14–56 px), en die
  keuze wordt tussen sessies onthouden.
- **Gevoeligheid** (Hoog / Middel / Laag) bepaalt hoe makkelijk spraak wordt
  herkend — Hoog past bij zachte laptopmicrofoons, Laag bij een luidruchtige
  omgeving met een goede microfoon.
- Een pauze van ongeveer 2,5 seconde of langer begint een nieuwe alinea,
  zodat de tekst leest als een normaal gesprek in plaats van één lange regel.
- **Wissen** maakt het venster leeg; **Kopiëren** zet alle zichtbare tekst op
  het klembord.

Er wordt niets bewaard: de tekst komt niet in de Geschiedenis terecht, en het
venster sluiten gooit hem weg. Gebruik Kopiëren eerst als je iets wilt
bewaren.

Er kan een sneltoets voor worden ingesteld bij **Instellingen → Sneltoetsen**
(zie verderop) — in tegenstelling tot de andere acties heeft deze geen
standaardtoets, dus wijs er zelf een toe voordat je installeert.

## Vertaal & lees voor

Selecteer tekst in een willekeurige taal, activeer **Vertaal**, en VoxFox
vertaalt hem naar de taal van Taal 1 en leest hem voor met die stem. De
functie staat standaard uit: zet de Vertaal-knop aan onder **Instellingen →
Weergave** en kies zelf een sneltoets onder **Instellingen → Sneltoetsen**
(net als live transcriptie zonder standaardbinding geleverd).

Het vertalen loopt via elke OpenAI-compatibele API, ingesteld onder
**Instellingen → Vertalen en AI** met een URL, een modelnaam en een optionele
API-sleutel:

- **Lokaal (privé):** een [Ollama](https://ollama.com)-server op je eigen
  machine — de standaard, `http://localhost:11434/v1` met bijv. `llama3.2`.
  Er verlaat niets je computer.
- **Extern:** OpenAI (`https://api.openai.com/v1` plus je API-sleutel) of
  elke andere aanbieder die hetzelfde protocol spreekt.

De knop **Test verbinding** controleert de endpoint en of het gekozen model
beschikbaar is. Lange selecties worden alinea voor alinea vertaald met
voortgang in de statusbalk; vertalingen komen in de Geschiedenis.

Is Ollama nog niet geïnstalleerd, dan verschijnt onder de verbindingstest een
knop **Ollama installeren** (alleen als de URL naar deze computer wijst). Die
vraagt om je beheerderswachtwoord, downloadt Ollama en zet het als
achtergronddienst klaar; kies daarna onder *Voorgestelde lichte
vertaalmodellen* een model en druk op **Ophalen**. Dit doet bewust alleen de
basisinstallatie en blijft van grafische stuurprogramma's af: Ollama's eigen
`install.sh` kan NVIDIA's softwarebron toevoegen en de stuurprogramma's van
NVIDIA installeren zodra het een NVIDIA-kaart ziet, dus VoxFox draait dat
script niet (wil je GPU-versnelling, voer dat script dan zelf uit). Nodig zijn
`curl`, `zstd` en `pkexec` (PolicyKit). Op NixOS verschijnt in plaats van de
knop een verwijzing naar `services.ollama.enable = true;`.

## OCR — pdf's, afbeeldingen en schermgebieden voorlezen

VoxFox kan tekst uit documenten en afbeeldingen halen en voorlezen:

- **OCR** opent een bestandskiezer. Kies een pdf of afbeelding (PNG, JPG, BMP,
  TIFF, WEBP). Pdf's met een echte tekstlaag worden direct gelezen via
  `pdftotext`; gescande pdf's en gewone afbeeldingen gaan automatisch via
  Tesseract-OCR.
- **Selecteren** maakt een schermafdruk, toont die schermvullend, en laat je een
  rechthoek om de gewenste tekst slepen (Escape annuleert). Het gebied wordt
  ge-OCR'd en voorgelezen met de actieve stem.

Een variant die alleen via een sneltoets werkt, **OCR-selectie &
vertaling**, voegt een vertaalstap toe: het gebied wordt ge-OCR'd, het
resultaat vertaald naar de taal van Taal 1, en dat wordt voorgelezen —
handig voor een schermafbeelding, afbeelding of videostilstand in een
andere taal. Net als live transcriptie heeft dit geen knop (Selecteren
heeft er al een, en dit is een variant daarop, geen aparte alledaagse
actie); ken er een toets aan toe onder **Instellingen → Sneltoetsen**.

OCR-uitvoer krijgt de afgebroken regels samengevoegd tot alinea's (de
*Algemeen*-schakelaar), zodat het voorlezen vloeiend gaat in plaats van bij elke
regel te pauzeren.

De OCR-taal volgt het actieve slot. Staat slot 1 op Nederlands, dan gebruikt
Tesseract `nld+eng`. Installeer het bijbehorende taalpakket
(`tesseract-ocr-nld`, `tesseract-ocr-deu`, …).

### Vanaf de opdrachtregel

```bash
voxfox --ocr /pad/naar/document.pdf
voxfox --ocr /pad/naar/schermafdruk.png
```

Draait VoxFox, dan wordt de tekst ernaartoe gestuurd en voorgelezen. Zo niet,
dan wordt de tekst naar stdout geprint — handig voor scripts.

### OCR-afhankelijkheden

`apt` beveelt deze met het pakket aan; handmatig installeren:

```bash
sudo apt install tesseract-ocr tesseract-ocr-nld tesseract-ocr-deu \
                 tesseract-ocr-fra tesseract-ocr-spa tesseract-ocr-ita \
                 tesseract-ocr-por poppler-utils gnome-screenshot
```

Voor **OCR-selectie** is een schermafdruktool nodig. VoxFox gebruikt
`maim`/`scrot` op X11; op Wayland wordt eerst `quickshot` geprobeerd (komt
standaard mee, naast `voxfox` geïnstalleerd), daarna `spectacle`
rechtstreeks, daarna de systeem-schermafdrukportal (al onderdeel van GTK),
daarna `gnome-screenshot`. Voeg meer `tesseract-ocr-<taal>`-pakketten toe
voor extra talen.

## Hover-modus

Als de hover-modus aanstaat, wordt de tekst onder je muisaanwijzer automatisch
voorgelezen — zonder eerst te selecteren. Handig voor het doorlopen van lijsten,
menu's of slecht toegankelijke websites. Het werkt het best op X11 en XWayland;
op puur Wayland hangt het af van AT-SPI-gebeurtenissen, die niet elk programma
verstuurt, dus boven sommige vensters gebeurt er niets. Schakel met **Muis**,
`--hover-toggle` of je sneltoets.

Alleen het venster dat echt onder de muis ligt wordt voorgelezen:
geminimaliseerde vensters en vensters die door een ander venster worden
afgedekt, worden overgeslagen (hiervoor is `python3-xlib` nodig). Chrome,
Chromium en andere browsers op basis van Chromium geven de tekst van een pagina
alleen door als ze gestart zijn met `--force-renderer-accessibility`, of als
toegankelijkheid aanstaat in `chrome://accessibility`.

Zweefvoorlezen werkt ook in de vensters van VoxFox zelf — de knoppen, het
menu, alle onderdelen van Instellingen en de tegels van Typen en uitspreken —
en ook als je daar met het toetsenbord van knop naar knop gaat.

## Altijd op de voorgrond

Het venster blijft boven andere vensters. Dit gebeurt via `wmctrl` en geldt
alleen op X11; in een Wayland-sessie bepaalt de compositor de stapeling en kan
het niet worden afgedwongen. VoxFox dwingt de "boven"-status kort na de start af
en opnieuw zodra het de focus verliest, zodat een ander programma openen het niet
naar achteren duwt.

## Aanraakknop

Voor touchscreens (en voor wie liever één grote knop heeft dan sneltoetsen)
zet je onder Instellingen → Aanraakknop een ronde oranje knop aan die boven
alle vensters zweeft. Sleep hem waar je wilt; VoxFox onthoudt de plek. Wat hij
doet:

| Gebaar            | Standaardactie                                 |
|-------------------|------------------------------------------------|
| 1x tikken         | Een schermgebied kiezen en voorlezen (OCR)     |
| 2x tikken         | Pauzeren / hervatten                           |
| 3x tikken         | Webpagina voorlezen                            |
| 4x tikken         | VoxFox-venster tonen of verbergen              |
| 5x tikken         | Aanraakknop uitzetten                          |
| Ingedrukt houden  | Stoppen en de selectie wissen                  |

Elk gebaar kun je op elke VoxFox-actie zetten, of op niets. Zet je de knop
uit (5x tikken), dan komt het VoxFox-venster met de gewone knoppen terug; aan
zet je hem weer in Instellingen of met `Super+T` (`voxfox --touch-toggle`),
waarmee je hem ook uitzet. Bij 1x tikken
reageert de knop na ongeveer een derde seconde, omdat VoxFox eerst wacht of er
een tweede tik komt. "Selectie wissen" maakt de gemarkeerde tekst (de primaire
selectie) leeg, zodat die niet nog eens wordt voorgelezen; het gewone klembord
blijft staan. Tikken op de knop neemt de toetsenbordfocus niet weg uit het
programma waarin je leest.

De knop laat zien wat hij doet: hij licht één keer op voor elke tik die hij
heeft herkend (twee keer bij 2x tikken, één langere keer bij ingedrukt
houden), pulseert zacht zolang VoxFox voorleest, en blijft licht als het
voorlezen gepauzeerd is. Staan animaties uit in je bureaubladinstellingen, dan
laat GTK het vervagen weg.

De knop gaat even weg zolang een venster op zijn beeldscherm schermvullend is
(een video, een spel, een presentatie), en komt terug als dat venster niet
meer schermvullend is. Vink *VoxFox-venster verbergen als de aanraakknop aan
staat* aan als je alleen de knop wilt zien; het venster verdwijnt als je
Instellingen sluit. Start VoxFox opnieuw vanuit het menu om het venster te
zien, of geef een gebaar de actie *VoxFox-venster tonen of verbergen*.

Net als *Altijd op de voorgrond* heeft dit een X-server nodig: X11, of Wayland
met VoxFox via XWayland (dat doet VoxFox zelf als de knop aan staat; start
VoxFox opnieuw nadat je hem hebt aangezet). Op Wayland zonder XWayland is de
knop een gewoon klein venster dat door andere vensters bedekt kan worden.

## Opdrachtregel

VoxFox draait als één instantie via een lokale Unix-socket. Als de GUI draait,
worden deze vlaggen ernaartoe doorgestuurd zodat een sneltoets direct werkt:

```
voxfox                    # Start de GUI (of focus de bestaande)
voxfox --read             # Lees de geselecteerde tekst voor
voxfox --pause            # Pauzeer / hervat het voorlezen
voxfox --stop             # Stop met voorlezen
voxfox --toggle-slot      # Wissel tussen Taal 1 en Taal 2
voxfox --hover-toggle     # Hover-modus aan/uit
voxfox --whisper-toggle   # Dicteren starten/stoppen (spraak-naar-tekst)
voxfox --live-toggle      # Live-transcriptievenster openen/sluiten
voxfox --type-speak       # Het venster Typen en uitspreken openen
voxfox --translate        # Vertaal de selectie en lees die voor
voxfox --read-page        # Lees de actieve webpagina voor (experimenteel)
voxfox --ocr-select       # Kies een schermgebied en lees de tekst voor (OCR)
voxfox --ocr <bestand>    # OCR een pdf of afbeelding en lees voor (werkt zonder GUI)
voxfox --status           # Print of VoxFox draait
voxfox --quit             # Vraag de draaiende instantie te stoppen
voxfox --setup            # Download Piper + stemmen + Whisper, en stop
voxfox --verbose          # Debug-logging aanzetten
```

## Sneltoetsen

VoxFox kan tien globale sneltoetsen voor je instellen, maar doet dat nooit
automatisch — sommige bureaubladen gebruiken deze toetsen al voor iets anders.
Zes ervan hebben een voorgestelde standaardtoets; de andere vier
(OCR-selectie & vertaling, Live transcriptie, Vertaal & lees voor, Typen en
uitspreken) hebben er geen, dus geef die zelf een toets als je ze wilt
gebruiken.
Open **Instellingen → Sneltoetsen**, wijzig eventueel een combinatie (klik erop
en druk de gewenste toetsen in) en kies dan **Sneltoetsen installeren**. Ze
worden geschreven naar je bureaublad op **Cinnamon, GNOME, LXQt, XFCE en KDE Plasma** (op
Cinnamon wordt het bureaublad heel even herladen zodat de nieuwe toetsen meteen
werken). **Terug naar standaard** herstelt de originelen, en je kunt ze altijd
later wijzigen of verwijderen in de toetsenbordinstellingen van je bureaublad.

De elf installeerbare acties en hun standaardtoetsen:

| Actie           | Opdracht                  | Standaard |
|-----------------|---------------------------|-----------|
| Voorlezen       | `voxfox --read`           | `Super+Z` |
| Stop            | `voxfox --stop`           | `Super+X` |
| Taal wisselen   | `voxfox --toggle-slot`    | `Super+C` |
| Dicteren        | `voxfox --whisper-toggle` | `Super+W` |
| OCR-selectie    | `voxfox --ocr-select`     | `Super+A` |
| Webpagina voorlezen | `voxfox --read-page`  | `Super+V` |
| Aanraakknop aan/uit | `voxfox --touch-toggle` | `Super+T` |
| OCR-selectie & vertaling | `voxfox --ocr-select-translate` | *(geen)* |
| Live transcriptie | `voxfox --live-toggle` | *(geen)*  |
| Vertaal & lees voor | `voxfox --translate`  | *(geen)*  |
| Typen en uitspreken | `voxfox --type-speak` | *(geen)*  |

Je kunt ook `voxfox --install-shortcuts` in een terminal draaien. Andere
opdrachten (`voxfox --pause`, `voxfox --hover-toggle`) zitten niet in de
installer maar kun je handmatig koppelen in de toetsenbordinstellingen van je
bureaublad — elke druk roept de draaiende instantie aan via de vlaggen
hierboven.

## Een webpagina voorlezen (experimenteel)

Selecteer het adres van de pagina — `Ctrl+L` in de browser selecteert de
adresbalk — en druk op `Super+V` (of voer `voxfox --read-page` uit). VoxFox
haalt de pagina zelf op en leest het artikel voor; de paginatitel verschijnt
in de statusregel zodat altijd duidelijk is welke pagina wordt voorgelezen.
Elke selectie met een URL erin werkt, dus een link in een e-mail of document
kan ook.

De extractie gaat in twee trappen:

1. De hoofdinhoud wordt structureel geëxtraheerd: menu's, banners, zijbalken,
   voetteksten en scripts worden overgeslagen, en een `<main>`/`<article>`-
   sectie wint als de pagina die markeert. Zonder AI, en er wordt nooit iets
   verzonnen.
2. Optioneel verfijnt een **AI (Ollama)** wat overblijft, in te stellen onder
   **Instellingen → Webpagina**: *Alleen filteren* behoudt de originele
   zinnen en haalt overgebleven reclame en snippers van andere artikelen weg;
   *Samenvatten* leest in plaats daarvan een spreekvriendelijke samenvatting.

Trap 2 vereist een draaiende [Ollama](https://ollama.com) met een gedownload
model (bijvoorbeeld `ollama pull llama3.2`). De URL, een optionele
**API-sleutel** (meegestuurd als Bearer-token, voor Ollama achter een reverse
proxy op een andere machine) en de modelnaam zijn instelbaar; *Test
verbinding* toont de gevonden modellen. Is Ollama niet bereikbaar, dan valt
VoxFox terug op de tekst uit trap 1.

Let op: het ophalen ziet de pagina als anonieme bezoeker, dus inhoud achter
een login kan afwijken van wat de browser toont. Pagina's die alleen met
JavaScript renderen worden automatisch opnieuw geprobeerd in een headless
(onzichtbare) Chromium als die geïnstalleerd is — Chromium, Chrome, Brave en
Edge worden herkend. Zonder geselecteerde URL valt VoxFox terug op het voorlezen van het
actieve tabblad via AT-SPI (vereist de toegankelijkheidsbus; Chromium heeft
`--force-renderer-accessibility` nodig).

## Snelheid aanpassen

Elk taalslot heeft een eigen snelheidsschuif (0,5x–2,0x), zodat je slot 1 op
1,0x kunt houden voor zorgvuldig lezen en slot 2 sneller voor scannen. 1,3x is
voor de meeste mensen prettig snellezen zodra je aan de stem gewend bent.

## Interfacetaal

De interface volgt **de taal van slot 1**: zet je die op Duits, dan schakelen de
knoppen, tooltips, menu's en meldingen naar het Duits; zet je 'm op Frans, dan
schakelt alles naar het Frans. 23 interfacetalen zijn standaard aanwezig — start
VoxFox en open de taal-dropdown voor de volledige, actuele lijst, of bekijk
`locales/` in de broncode. Kies je Arabisch of Perzisch, dan klapt de hele
interface om naar rechts-naar-links. Elke genoemde taal heeft een bijbehorende
Piper-stem en werkt voor dicteren; voor OCR installeer je het bijbehorende
Tesseract-taalpakket (bijv. `tesseract-ocr-chi-sim`, `tesseract-ocr-ara`,
`tesseract-ocr-fas`) voor talen naast Engels en Nederlands, die standaard al
geïnstalleerd zijn.

Meegeleverde vertaalbestanden staan, eenmaal geïnstalleerd, in
`/usr/share/voxfox/locales/`. Om een vertaling te verbeteren of een taal toe
te voegen: kopieer in de broncode `locales/en.json` naar `locales/<code>.json`,
zet `_meta.name` op de eigen naam van de taal, vertaal de
rechterkant van elke regel (laat de Engelse sleutels links staan) en herstart
VoxFox. Ontbrekende regels vallen terug op het Engels, dus gedeeltelijke
vertalingen werken prima.

## Toegankelijkheid

Knoppen hebben toegankelijke namen en tooltips, de statusregel is een
live-gebied, en labels vermijden emoji (die sommige schermlezers teken voor
teken voorlezen). Hover-voorlezen en het aanzetten van de toegankelijkheidsbus
(via de *Installatiehulp…*) staan hierboven beschreven.

## Afhankelijkheden

Door het pakket geïnstalleerd:

- `python3-gi`, `gir1.2-gtk-4.0` (4.10 of nieuwer) — de GTK4-interface
- `python3-pyatspi`, `at-spi2-core` — hover-voorlezen

Aanbevolen (schakelen specifieke functies in): `tesseract-ocr` + taalpakketten
en `poppler-utils` (OCR), `xdotool` (dicteren typen op X11), `wmctrl`
(altijd-bovenop), `gnome-screenshot`/`spectacle` (schermgebied kiezen),
`wl-clipboard`/`wtype` (klembord en typen op Wayland), `python3-pip`
(faster-whisper installeren), `python3-xlib` (hover leest het juiste venster),
`python3-langdetect` (taal automatisch herkennen), `python3-onnxruntime`
(Piper-stemmen met veel minder CPU) en audiobibliotheken.

Per gebruiker bij het eerste gebruik gedownload: de Piper-engine en -stemmen, en
`faster-whisper` voor lokaal dicteren.

## Waar dingen staan

| Pad                                  | Inhoud                                            |
|----------------------------------------|-----------------------------------------------------|
| `~/.local/share/voxfox/voices/`     | Je eigen gedownloade stemmen                      |
| `~/.local/share/voxfox/.migrated`   | Eenmalige migratiemarkering (zie hieronder)       |
| `~/.config/voxfox/state.json`       | Je instellingen                                   |
| `~/.config/voxfox/history.json`     | Voorlees-/dicteergeschiedenis                     |
| `~/Documenten/VoxFox/`              | Bibliotheek (wijzigen bij Instellingen → Algemeen) |
| `~/Documenten/VoxFox/Tegelafbeeldingen/` | Afbeeldingen op tegels (de map die je koos) |
| `~/.cache/voxfox/voxfox.log`        | Logbestand                                        |
| `~/.cache/huggingface/`             | Gecachete Whisper-modellen (respecteert `$HF_HOME`) |
| `~/.local/share/voxfox/models/`     | Het Parakeet-model, als het gedownload is          |
| `~/.piper/`                         | Piper-engine, en eventuele nog niet gemigreerde stemmen |
| `/usr/share/voxfox/voices/`         | Systeembrede stemmen (bijv. meegeleverd door FoxOS), alleen-lezen |
| `/usr/share/voxfox/locales/`        | Meegeleverde vertalingen                          |
| `/usr/share/voxfox/dicts/`          | Meegeleverde uitspraakwoordenboeken               |
| `/usr/lib/voxfox/`                  | Programmacode                                     |

Een stem wordt in die volgorde van boven naar beneden opgezocht, de eerste
treffer wint, dus een eigen kopie gaat altijd voor een systeemkopie met
dezelfde naam; alleen de eerste rij wordt ooit beschreven. Stemmen op een
oude plek (`~/.config/voxfox/voices` of `~/.piper`) worden eenmalig,
automatisch verplaatst naar `~/.local/share/voxfox/voices` de eerste keer
dat je VoxFox start na een update vanaf een oudere versie.

## Ondersteunde systemen

VoxFox heeft GTK 4.10 of nieuwer nodig (sinds 6.1): Ubuntu 24.04, Linux Mint
22, Debian 13, Fedora 38 of nieuwer. Oudere versies (Ubuntu 22.04, Mint 21,
Debian 12) hebben een oudere GTK; VoxFox meldt dat dan en start niet.

Debian, Ubuntu, Linux Mint en afgeleiden met GTK4 (via de `.deb`), en Fedora
(via de `.rpm`, getest op Fedora Workstation; andere RPM-distributies zoals
openSUSE kunnen andere pakketnamen nodig hebben en zijn niet getest). X11 geeft
het volledige pakket aan functies (zweven, altijd-bovenop, schermgebied kiezen
via `xdotool`/schermafdruktools). Wayland werkt voor het kern-voorlezen en
dicteren, maar altijd-bovenop en delen van zweven hangen af van de compositor en
kunnen beperkt zijn.

## Voor ontwikkelaars

De code is gesplitst in een UI-onafhankelijke backend (het pakket
`voxfox_core/`: spraak, dicteren, OCR, instellingen) en een GTK4-frontend (het
pakket `voxfox_ui/`, met het hoofdvenster en het venster Instellingen als
subpakketten), met `voxfox_gtk.py` als dunne launcher. `docs/STRUCTURE.md`
beschrijft elke module en hoe ze samenhangen (in het Engels). Vertalingen zijn
gewone JSON-bestanden onder `locales/`, met uitgelijnde sleutels over alle talen.
Zie `CHANGELOG.md` voor de versiegeschiedenis.

### Tests

`voxfox_core` heeft geen GTK-, AT-SPI- of netwerkafhankelijkheid bij het
importeren, dus de pure functies (tekst opdelen, documenten lezen,
uitspraakvervanging, migratie van instellingen...) hebben een echte
pytest-suite onder `tests/`:

    pip install pytest ruff
    ruff check src/ tests/
    python3 -m pytest tests/ -v

Beide draaien ook via `.github/workflows/ci.yml` bij elke push en pull
request. `voxfox_ui` (de GTK-laag) wordt hier bewust niet getest — die heeft
een echt beeldscherm nodig voor meer dan een kale import, en dat test je
beter met de hand tegen een echt bureaublad dan nagebootst in CI.

Scripts voor verpakken en uitbrengen staan in `packaging/`:

- `VERSION=x.y bash packaging/build-deb.sh` bouwt het Debian-pakket en
  `VERSION=x.y bash packaging/build-rpm.sh` het RPM-pakket (Fedora). Beide
  spiegelen dezelfde bestandsindeling en bundelen `locales/` en, indien
  aanwezig, `dicts/`.
- De download van de Piper-engine is vastgezet op `PIPER_VERSION` in
  `src/voxfox_ui/common.py` en wordt vóór het uitpakken gecontroleerd tegen de
  SHA-256-sommen in `PIPER_SHA256`. Bij het ophogen van `PIPER_VERSION`
  genereer je die sommen opnieuw met `python3 packaging/pin_piper_hashes.py`
  op een machine met internet, en plak je de uitvoer over het
  `PIPER_SHA256`-blok.
- `packaging/merge_dict.py` voegt aangedragen uitspraakwoorden (een CSV van
  `taal;woord;uitspraak`) samen in de meegeleverde woordenboeken in `dicts/`.
- `packaging/uninstall-voxfox.sh` verwijdert VoxFox helemaal, oude en nieuwe
  versies, voor het testen van een echt schone installatie; zie Verwijderen
  hieronder.
- Iconen staan in `icons/hicolor/scalable/actions/` als
  `voxfox-<id>-symbolic.svg`, geladen via `Gtk.Image.new_from_icon_name` op
  een vaste pixelgrootte die in de code staat. Alleen `viewBox="0 0 24 24"`
  op het root-`<svg>`-element, geen `width`/`height`-attributen: die
  definiëren een aparte "natuurlijke grootte" die op sommige GTK/librsvg-
  combinaties botst met de aangevraagde rendergrootte — precies wat ervoor
  zorgde dat elk icoon op Fedora KDE alleen zijn linksboven-gedeelte toonde.
- `src/quickshot.py` is een los, zelfstandig programma (GTK3, want dat kan
  niet in hetzelfde proces samen met VoxFox's eigen GTK4) dat OCR-selectie
  op Wayland als eerste probeert. Het maakt zelf een niet-interactieve
  volledige schermopname, en handelt de gebiedselectie daarna zelf af in
  een gewoon venster, in plaats van de portal-achtergrond van de
  desktopomgeving om een interactieve versie te vragen — zie de docstring
  van `_grab_region_to_file()` in `voxfox_ui/screenshot.py` voor waarom dat
  op KDE specifiek uitmaakt. Gebouwd en verpakt als `/usr/bin/voxfox-quickshot`
  naast `voxfox`; ook los te gebruiken (`voxfox-quickshot --help`).

## Probleemoplossing

**"Geen spraak gedetecteerd" na dicteren** — microfoon gedempt op OS-niveau, het
verkeerde invoerapparaat gekozen op het tabblad Dicteren, te zacht gesproken
(Whisper laat bijna-stilte vallen), of een fragment korter dan ~0,3 s.

**Voorlezen doet niets / "Niets geselecteerd"** — VoxFox leest de X11-*primaire*
selectie op X11/XWayland en het *klembord* op puur Wayland. Op Wayland met een
programma dat het klembord niet synchroniseert: kopieer eerst expliciet
(`Ctrl+C`).

**Zweven reageert niet in sommige programma's** — zweven leunt op
AT-SPI-gebeurtenissen; sommige programma's (met name Electron-apps) versturen die
spaarzaam of niet. Gebruik dan Voorlezen op een selectie.

**OCR-selectie doet niets** — er is geen werkende schermafdruktool. VoxFox
gebruikt `maim`/`scrot` op X11; op Wayland wordt eerst `quickshot`
geprobeerd (komt standaard mee, naast `voxfox` geïnstalleerd — heeft
`gir1.2-gtk-3.0`, `gir1.2-gdkpixbuf-2.0` en `python3-gi-cairo` nodig),
daarna `spectacle` rechtstreeks, daarna de systeem-schermafdrukportal (al
onderdeel van GTK, geen extra pakket nodig), daarna `gnome-screenshot` of
`flameshot` — installeer een daarvan als niets van het bovenstaande werkt
op jouw desktopomgeving. `grim`+`slurp` werkt ook, maar alleen op
wlroots-gebaseerde compositors zoals Sway — GNOME's Mutter en KDE's KWin
ondersteunen het benodigde protocol niet.

**Dictatie is aan blijven staan** — opnemen stopt vanzelf na de ingestelde maximumduur (Instellingen → Dicteren → Max. opnameduur), onafhankelijk van VoxFox zelf afgedwongen zodat een vergeten opname niet ongelimiteerd kan doorgroeien. Verlaag de limiet daar voor een strakkere marge.

**Een KDE-sneltoets doet het niet** — KDE laat een systeembrede sneltoets
stilzwijgend vallen als de toets al door een andere toepassing of door
Plasma zelf gebruikt wordt. Instellingen → Sneltoetsen herkent dit nu bij
het installeren en laat zien welke toets(en) botsten en waarmee; maak de
toets vrij via KDE's eigen Systeeminstellingen → Sneltoetsen, of kies een
andere voor VoxFox.

**Remote Whisper loopt vast** — de remote-backend heeft een time-out van 60
seconden per verzoek. Gebruik een sneller model op de server, of maak kortere
opnames.

**OCR geeft onzin** — het Tesseract-taalpakket voor het actieve slot is niet
geïnstalleerd. Controleer met `tesseract --list-langs`; installeer bijv.
`sudo apt install tesseract-ocr-nld`.

**Voorlezen pauzeert raar / voegt dingen samen die niet samen horen** — zet
*Instellingen → Algemeen → Afgebroken regels samenvoegen tot alinea's* uit (of aan)
naargelang de tekst die je leest.

**Al het andere** — VoxFox logt naar `~/.cache/voxfox.log`; start met
`voxfox --verbose` voor debug-meldingen.

## Verwijderen

Alleen het programma verwijderen:

```bash
sudo apt remove voxfox      # Fedora: sudo dnf remove voxfox
```

Je instellingen, de Piper-stemmen en de sneltoetsen blijven dan staan. Om VoxFox
helemaal te verwijderen, oude en nieuwe versies, gebruik je het
verwijderscript. Start het als jezelf, niet met sudo; het vraagt zelf om sudo:

```bash
bash packaging/uninstall-voxfox.sh --dry-run   # eerst kijken wat het zou verwijderen
bash packaging/uninstall-voxfox.sh
```

Het verwijdert het pakket (deb of rpm), bestanden van oudere versies, de
sneltoetsen die VoxFox heeft ingesteld, de instellingen, de Piper-engine en
alle Piper-stemmen die VoxFox heeft gedownload. Het laat eerst alles zien en
vraagt of je door wilt gaan. Deze onderdelen verwijdert het alleen als je ja
zegt, of met een optie: Piper-stemmen van andere programma's die het vindt, de
Whisper- en Parakeet-modellen (`--with-whisper`), de Python-pakketten die
VoxFox voor jouw gebruiker installeerde (`--with-python`) en je
VoxFox-documenten (`--with-documents`). `--all` neemt ze allemaal mee, `--yes`
vraagt niets. Ollama, Tesseract en speech-dispatcher blijven altijd staan.

## Licentie

VoxFox is vrije software onder de GNU General Public License v3 (of later).
Copyright (C) 2025 Daniël Vos. Zie `LICENSE` voor de volledige tekst.
