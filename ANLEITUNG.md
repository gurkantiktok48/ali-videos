# Ali-Videos – Anleitung für den automatischen Lauf

Diese Datei ist die Bauanleitung für jeden geplanten Lauf. Lies sie ganz, bevor du anfängst.
Der Nutzer (deutscher TikTok-Creator) will NICHT jedes Mal zustimmen. Er will aber IMMER eine
Nachricht, sobald ein Video gepostet ist: welches Video, wann, wie lang, Caption, wie es lief.

## Feste Daten
- ElevenLabs-Flow: `y8Js491YEpCvluoXcSvZ`
- Stimme „Tobi“: voice_id `v3sSens3ygqofjGcvi1W`, model `eleven_v4`, generations_count 1
- Node-Link-Muster: steht in der Aufgabenbeschreibung (nicht im öffentlichen Repo).
- Metricool: blogId `9230893`, Zeitzone `Europe/Berlin`, Netzwerk `tiktok`
- GitHub-Repo: `gurkantiktok48/ali-videos` (öffentlich). Videos liegen unter `videos/`,
  öffentliche URL: `https://raw.githubusercontent.com/gurkantiktok48/ali-videos/main/videos/<datei>.mp4`
- Kosten: Stimme ca. 1.000 Credits + Transkript ca. 160. Wenn weniger als 3.000 ElevenLabs-Credits übrig sind
  (account_get_usage: character_limit − character_count), NICHT generieren, sondern dem Nutzer Bescheid geben.

## Format jedes Videos (wichtig)
- 9:16, 1080×1920, 30 fps, ca. 2:30–3:20 lang.
- Hook zuerst, dann „Das ist Ali“, dann ehrliche, recherchierte Fakten mit lustigem Ton.
- Crash-Format (Engine `c5.py`): 5 Runden mit steigender Stufe, jede Runde „Runde N: … Drei. Zwei. Eins.“,
  danach 2,4 s Zeitlupe mit zwei Kameraboxen (Ali + zweite Person, meist Cem), Faktenchips, Verletzungs-Panel,
  Karten nach Runde 5 („Die Antwort“, „Und jetzt ihr: Was soll Ali als Nächstes testen? Schreibt es in die Kommentare.“),
  Simulator-Outro mit zwei Sprechblasen, Ende: „Und deswegen fragt man sich immer wieder…“ (Loop zum Anfang).
- Kommentarwunsch-Videos: Kommentar zuerst 1:1 nachgezeichnet (2 s stumm, PRE=2.0, siehe `matr.py`
  `comment()`/`pre_fn`/`hook_fn`), Stimme beginnt mit „Ihr wolltet wissen … Hier habt ihr es.“
- Alle Texte in der TikTok-Safe-Zone: Mitte x≈480, Text nur zwischen x≈110 und 860, unten nichts unter y≈1530.
  Untertitel macht die Engine (`caption_safe`).
- Fakten nur aus echter Recherche (WebSearch). Selbst gerechnete Werte mit „≈“ kennzeichnen.
- Keine echten Personen verunglimpfen, keine geschützten Figuren/Marken als Figuren, nichts Gefährliches zum Nachmachen
  als Anleitung (immer „Simulator“).
- „km/h“ in den Text schreiben (wird gut gesprochen). „G“ als Einheit ausschreiben („zehn G“), nicht „10 g“ (sonst „Gramm“).
- Exakt „Drei. Zwei. Eins.“ in jeder Runde, und die Wörter „Das ist Ali“, „Runde“, „Zum Glück“, „Und deswegen fragt“
  müssen vorkommen (die Engine sucht sie).

## Schnitt vor der Zeitlupe (Fix vom 26.12., Wunsch des Nutzers)
- Problem bis 26.12.: Nach „Eins.“ wurde die Stimme 0,1 s nach dem *Transkript*-Ende geschnitten. ElevenLabs-Wortzeiten sind
  gepolstert (das Wortende liegt fast am Start des nächsten Worts), deshalb lag der Schnitt IM nächsten Wort
  („Da…“ – Knall – „…s passiert“).
- Jetzt: `c5.py` sucht den Schnitt in der echten Stimme (`raw_<mod>.wav`, Pause ≥ 80 ms unter −40 dB nach „Eins“),
  `vprep.py` blendet 25 ms aus/ein. DESHALB: `raw_<mod>.wav` IMMER zuerst erzeugen (ffmpeg-Zeile in Schritt 7),
  BEVOR `msheet.py`/`vprep.py`/`seg4.py` laufen. Fehlt die Datei, druckt c5 „WARNUNG: keine Stimme“ → dann nicht rendern.
- Kontrolle nach vprep (muss für jede Runde unter ca. −45 dB liegen):
  ```
  python3 -c "
  import numpy as np, soundfile as sf, <mod> as m
  b,sr=sf.read('<mod>_voice.wav'); r=lambda a,c: 20*np.log10(np.sqrt(np.mean(b[int(a*sr):int(c*sr)]**2))+1e-9)
  [print(i+1, round(r(x[4]+m.GAP*i-.05, x[4]+m.GAP*i),1), round(r(x[4]+m.GAP*(i+1), x[4]+m.GAP*(i+1)+.05),1)) for i,x in enumerate(m.R)]"
  ```
- Im Skript „Drei. Zwei. Eins.“ ans Zeilenende setzen und danach einen Zeilenumbruch, damit die Stimme dort kurz absetzt.
- Für eigene Formate mit Pausen/Schnitten gilt dasselbe: nie nach Transkript-Zeiten schneiden, immer an einer echten Pause.

## Abwechslung (Wunsch des Nutzers)
- Rotation im Mix: Rezept/Backen → Unfall/Crash → Physik/„Was wäre, wenn“ → „Ali & Cem bauen …“ → wieder von vorn
  (Kommentarwünsche gehen vor). Das zuletzt gelaufene Format steht in posts.md.
- JEDER Lauf: aktuelle und sich anbahnende TikTok-Trends recherchieren (WebSearch, extended: TikTok Trends Deutschland
  diese Woche, virale Sounds/Memes/Formate, News-Themen). Passt ein Trend, ihn übernehmen (als harmlose Ali-&-Cem-Version)
  und in der „Eingeplant“-Nachricht an den Nutzer eine Zeile „Trend: <welcher Trend und wie umgesetzt>“ schreiben.
  Wenn kein Trend passt, kurz sagen, welche Trends gerade laufen.
- Leitlinie: Das Profil heißt „InfoKI“ – jedes Video soll etwas Echtes erklären (Info + Spaß), nicht nur Gags.
- Format „Was wäre, wenn …“ / Duschgedanken (Kern des Kanals laut Nutzer): Ali & Cem erleben ein Gedankenexperiment live,
  z. B. die Sonne erlischt, der Mond kracht auf die Erde, ein Meteorit schlägt ein. Ablauf als Zeitleiste
  („NACH 8 MINUTEN …“, „NACH 1 WOCHE …“) mit echten, recherchierten Zahlen; wo es Schätzungen sind, „≈“ und „laut Forschern“.
  Große Szenen (Weltall, Erde von oben, Himmel aus Alis Sicht), am Ende „Zum Glück nur der Simulator“. Kreativ sein, eigene
  Ideen entwickeln; Backlog in ideen.md nutzen und erweitern.
- Format „Ali & Cem bauen …“ (Idee des Nutzers): Die beiden bauen Schritt für Schritt ein Motorrad, Auto, Schiff, Flugzeug …
  Grob gezeichnete Bauteile, die nacheinander zusammengesetzt werden (Explosionszeichnung → Teil fliegt an seinen Platz),
  zu jedem Teil kurz die wichtigste Erklärung (was macht es, eine echte Zahl dazu, z. B. Zylinder, Hubraum, Kette, Bremse,
  Getriebe; beim Schiff Rumpf, Auftrieb, Schraube, Ruder). Teile-Liste am Rand zum Abhaken, Fortschrittsbalken „BAU: 60 %“.
  Am Ende Probefahrt im Simulator (mit kleinem Gag). Fakten recherchieren, keine echten Markenlogos zeichnen, keine
  Anleitung für Gefährliches (z. B. Tuning über Zulassung hinaus).
- Formate bewusst durchwechseln, nicht zweimal hintereinander dasselbe Format („mal so, mal so“). In `posts.md` steht in der
  Titelspalte das Format; vor der Ideenwahl nachsehen, was zuletzt lief.
- Format „Ali kocht/backt“ (Idee des Nutzers): Ali (und Cem) backen/kochen etwas, z. B. Erdbeerkuchen. Ego-Perspektive
  (Blick von oben auf Arbeitsplatte, Alis Hände arbeiten), LINKS eine Spalte „DU BRAUCHST“ mit allen Zutaten/Mengen
  (abhaken, sobald benutzt), RECHTS die Rezeptschritte (aktueller Schritt hervorgehoben, erledigte abgehakt).
  Rezept echt recherchieren (Mengen, Backzeit, Temperatur), lustige Pannen erlaubt (Cem nascht Erdbeeren), aber das Rezept
  muss am Ende stimmen. Spalten innerhalb der Safe-Zone (x 110–860) halten: z. B. links 110–330, Mitte Szene, rechts 640–860,
  oder Spalten oben und Szene unten bis y 1530. Eigenes Modul bauen (Wortzeiten → frame(t) → seg4 → mix), nicht c5.
- NICHT nur Crash-Videos. Mischen: „Was passiert, wenn …“-Videos, Erklärvideos, aktuelle virale Gags und Trends.
- Vor jeder Idee kurz recherchieren, was in Deutschland auf TikTok gerade angesagt ist (WebSearch: aktuelle TikTok-Trends,
  virale Memes, News-Themen). Beispiel vom Nutzer: „Bankraub mit RS6“-Videos sind gerade beliebt. Solche Trends als
  harmlose Parodie umsetzen (z. B. Ali und Cem im RS6-Simulator, Physik/Fakten zum Auto, Polizei-Verfolgung geht schief),
  aber NIE eine Anleitung zu echten Straftaten, nichts verherrlichen, immer „Simulator“.
- Grafik gern variieren: neue Hintergründe, Farben, Szenen, Kamerawinkel, eigene Zeichenfunktionen. Die Engine c5 ist nur
  das Grundgerüst für Runden-Videos; für andere Formate eigene Szenen/Module bauen (gleiche Pipeline: Wortzeiten → frame(t) → seg4 → mix5).
- Ton: Musik/Sounds dürfen NICHT übersteuern. mix5.sh normalisiert auf ca. -17 LUFS, Spitzen ca. -3 dBTP, Sounds leise (0.22).
  Nach dem Mix prüfen: `ffmpeg -i out/<datei>.mp4 -af ebur128=peak=true -f null - 2>&1 | tail -12` → Integrated ≈ -17 LUFS, True peak ≤ -2 dBFS.
  Wenn Sounds die Stimme übertönen: in sfx_events weniger/leisere Events.

## Ablauf eines Laufs
1. Repo holen: `add_repo` (owner gurkantiktok48, repo ali-videos, access push), dann
   `git clone --depth 1 https://github.com/gurkantiktok48/ali-videos /home/claude/ali-videos`.
   `pip install -q soundfile --break-system-packages`. Arbeitsordner: `engine/`.
2. `posts.md` und `ideen.md` lesen. Keine Idee doppelt machen.
3. Metricool: Analysen der bisherigen TikTok-Videos lesen (getAnalyticsAvailableMetrics network tiktok, connector posts;
   dann getAnalyticsDataByMetrics), um zu sehen, welche Themen am besten laufen. Kommentartexte liefert Metricool nicht;
   Kommentarwünsche, die der Nutzer geschickt hat, stehen in `ideen.md`.
4. Idee wählen (Kommentarwunsch > gut laufendes Thema > Backlog). Fakten recherchieren. Skript schreiben.
5. Stimme: `creative_generate_speech` (Flow, Stimme, Modell oben). Dann `creative_transcribe_audio` mit
   connect_from = Speech-Node. Status mit `creative_get_flow_run_status` (beide session_ids, `_save_result_to_file`).
   Audio-URL: `.generation_links[] | select(.kind=="audio") | .download_url` → `curl -L -o <mod>_raw.mp3`.
   Wortzeiten: `jq -r '.transcripts[0].words[] | select(.type=="word") | "\(.start) \(.end) \(.text)"' > <mod>_w.tsv`.
6. Modul `<mod>.py` schreiben, Vorlage `matr.py` bzw. `beispiel_*.py` (WORDS, SPEEDS, ULAB, … `build(globals())`).
   Phrasen in FACTS/STATUS/MARKS/SCENES müssen im Transkript vorkommen (Prefix-Suche; Vorsicht: „ein“ trifft „Eins“).
   Vorschau: `python3 msheet.py <mod> sheet.png 1,5,11,...` und ANSEHEN (Read). Fehler beheben.
7. Rendern (dauert ca. 3 min):
   ```
   ffmpeg -loglevel error -y -i <mod>_raw.mp3 -ac 1 -ar 44100 raw_<mod>.wav
   python3 vprep.py <mod> raw_<mod>.wav <mod>_voice.wav
   python3 sfxW.py <mod> sfx_<mod>.wav
   N=$(python3 -c "import <mod> as m; print(int(m.VID_LEN*30)+1)")
   python3 seg4.py <mod> 0 $N
   python3 beat.py beat_<mod>.wav $(python3 -c "import <mod> as m; print(m.VID_LEN)")
   python3 cover.py <mod> cover_<mod>.jpg <sek_spannender_moment> "ZEILE1|ZEILE2|ZEILE3" 90 "STEMPEL"
   ffmpeg -y -loglevel error -framerate 30 -i cover_<mod>.jpg -vf "format=yuv420p,loop=-1:1,trim=duration=0.1" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -r 30 cov_clip.mp4
   (mix5.sh einmal laufen lassen erzeugt <mod>_vid.mp4; danach:)
   printf "file cov_clip.mp4\nfile <mod>_vid.mp4\n" > cl.txt && ffmpeg -y -loglevel error -f concat -safe 0 -i cl.txt -c copy <mod>_vidc.mp4
   mkdir -p out && OUT=out bash mix6c.sh <mod> <datei>.mp4
   ```
   - Beat: `beat.py` baut einen eigenen, lizenzfreien Beat (keine fremden Songs verwenden – Urheberrecht!). Gern Tempo/Akkorde
     pro Video variieren (bpm, bassn, chords im Skript). Der Beat wird unter der Stimme automatisch leiser (Sidechain).
   - `mix6c.sh` = mix6.sh mit Cover-Vorspann (Stimme/Sounds um 100 ms verzögert). Erstellen mit:
     `sed 's/${n}_vid.mp4/${n}_vidc.mp4/; s/\[1:a\]volume=1.0/[1:a]adelay=100,volume=1.0/; s/\[2:a\]volume=0.22/[2:a]adelay=100,volume=0.22/' mix6.sh > mix6c.sh`
   - Cover: großer, kurzer Titel (max. 3–4 Zeilen), letzte Zeile gelb, Stempel mit der Kernzahl. Cover ansehen!
     Cover nach `covers/` kopieren und als videoThumbnailUrl (raw-GitHub-URL) beim Einplanen mitgeben
     (TikTok nimmt eigenes Cover nur bei Business-Konten; deshalb ist es zusätzlich das erste Bild im Video).
   - Lautheit prüfen: Ziel ca. -17 LUFS, True Peak ≤ -2 dBFS.
   3 Standbilder aus `out/<datei>.mp4` ansehen.
8. `cp out/<datei>.mp4 ../videos/`, nur Video + Modul + tsv committen (keine Zwischendateien), `git push origin HEAD`.
9. Beste Zeit: `getBestTimeToPostByNetwork` (tiktok, heute). Höchsten Wert wählen, der mindestens 20 min in der Zukunft liegt.
   Erfahrung bisher: 18 Uhr und 12 Uhr stark.
10. `createScheduledPost`: media = raw-GitHub-URL, providers tiktok, autoPublish true, privacy PUBLIC_TO_EVERYONE,
    tiktokData.title PFLICHT (kurz), isAigc true, text = Caption mit Hashtags (#ali #wasistwenn … #fyp #fürdich).
11. `send_later` auf Postzeit + 6 min in DIESER Sitzung: dann Status prüfen (getScheduledPosts / Analysen) und dem Nutzer
    mit SendUserMessage melden: „Gerade gepostet: <Titel>, <Uhrzeit>, <Länge>, Caption …, Link zum Node“. Bei Fehler: was los ist.
    Zusätzlich direkt nach dem Einplanen eine kurze Nachricht: was eingeplant ist und für wann.
12. In `posts.md` eine Zeile anhängen (Datum, Uhrzeit, Titel, Datei, Node-ID, Länge, Metricool-uuid), committen, pushen.
