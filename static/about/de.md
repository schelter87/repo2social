# Kurz erklärt

**repo2social** hilft dir, Projekte in sozialen Netzwerken zu zeigen, zum Beispiel ein GitHub-Projekt, eine Webseite, ein Konzert oder eigene Fotos und Videos.

Das Programm macht gut lesbare Screenshots, legt auf Wunsch Text auf Bilder, baut Kurzvideos im Hochformat, schreibt Vorschläge für die Beitragstexte und veröffentlicht alles auf den Plattformen, die du auswählst. Wo es keine Schnittstelle gibt (z. B. bei der Twitch-Story oder Xing), bekommst du ein fertiges Paket zum Hochladen von Hand.

Das Programm läuft **auf deinem eigenen Rechner**. Es gibt keinen Server, kein Konto bei uns, keine Werbung und kein Tracking. Der Quelltext ist frei (MIT-Lizenz): Du darfst ihn benutzen, verändern und weitergeben. Bitte nenne dabei den Urheber **schelter87**.

> Version {{VERSION}} · Lizenz MIT · Dokumentation CC BY 4.0 · © 2026 schelter87

# Häufige Fragen (FAQ)

### Kostet repo2social etwas?
Nein. repo2social ist kostenlos und quelloffen. Kosten können nur bei einzelnen Plattformen entstehen: X (Twitter) berechnet jeden Beitrag über die Schnittstelle, Beiträge mit Link deutlich mehr. Alle anderen eingebauten Plattformen sind mit einem normalen, kostenlosen Konto nutzbar.

### Gibt es eine Version ohne Installation?
Ja: **repo2social Lite** unter [https://schelter87.github.io/repo2social/lite/](https://schelter87.github.io/repo2social/lite/). Sie ist eine einzelne HTML-Seite und läuft komplett im Browser. Sie kann GitHub-Projekte einlesen, Webseiten anschauen, Bildschirmfotos machen, Karten und Bilder mit Text erstellen, Texte für 20 Plattformen schreiben und direkt auf Mastodon, Bluesky, Misskey und Lemmy posten. Automatische Screenshots mit Lesbarkeits-Prüfung, Kurzvideos und die übrigen Plattform-Anbindungen gibt es nur in dieser Vollversion. Mehr unter **Dokumentation → Lite-Version**.

### Brauche ich ein GitHub-Konto?
Nein. Wähle in Schritt 1 „Etwas anderes (ohne GitHub)“. Dann gibst du Titel, Beschreibung und optional einen Link ein und lädst eigene Fotos, Videos oder eine Webseite hoch. Ein GitHub-Token ist nur nötig, wenn du viele GitHub-Repos durchsuchst (sonst erlaubt GitHub nur 60 Anfragen pro Stunde) oder Bilder für Threads/Instagram über GitHub bereitstellen willst.

### Wo werden meine Daten gespeichert?
Auf deinem Rechner. Zugangsdaten stehen in der Datei `config.json`, Projekte, Screenshots und Uploads im Ordner `data`. Anzeige-Einstellungen speichert dein Browser. Etwas verlässt deinen Rechner nur, wenn du eine Aktion auslöst, die dafür nötig ist. Genauer steht das im Abschnitt **Datenschutz**.

### Was bedeutet „gut lesbar“ bei den Screenshots?
repo2social misst die echte Schriftgröße auf der fotografierten Seite und rechnet aus, wie groß sie auf einem Handy erscheint, wenn das Bild dort in voller Breite gezeigt wird. Ab etwa 11 Pixel gilt Schrift als gut lesbar, zwischen 8,5 und 11 als grenzwertig, darunter als zu klein. Zusätzlich wird der Kontrast zwischen Text und Hintergrund nach den WCAG-Regeln geprüft.

### Warum sind Desktop-Screenshots oft „zu klein“?
Ein Desktop-Bildschirm ist etwa viermal so breit wie ein Handy. Wird der ganze Bildschirm auf Handygröße verkleinert, schrumpft die Schrift mit. Deshalb erzeugt repo2social zusätzlich **vergrößerte Ausschnitte** rund um die Hauptüberschrift und Screenshots im Handy-Format.

### Kann ich Twitch-Storys hochladen?
Twitch bietet dafür keine Schnittstelle an: Storys gehen nur über die Twitch-App. repo2social erstellt dir im **Studio** ein passendes Hochformat-Video (9:16, höchstens 60 Sekunden) und ein Paket zum Herunterladen. Wähle in Schritt 7 unter „Von Hand hochladen“ die Twitch-Story aus.

### Wie bekomme ich Text auf ein Bild oder Video?
In Schritt 5 (**Studio**): Klicke auf „Aktuelle Auswahl übernehmen“, schreibe pro Folie einen Text, wähle Position, Schrift, Farben und Format. Dann „Bilder mit Text erzeugen“ oder „Kurzvideo erzeugen“. Die Vorschau zeigt dir sofort, wie es aussieht.

### Kann ich die fertigen Beiträge herunterladen?
Ja. Jede Kachel hat einen Knopf **⬇** zum Herunterladen. In Schritt 7 gibt es „Alles als ZIP herunterladen“: Darin sind alle ausgewählten Bilder und Videos, die Bildbeschreibungen und die Texte für jede Plattform.

### Warum ist mein TikTok-Video nur privat oder landet als Entwurf in der App?
TikTok erlaubt öffentliche Beiträge über die Schnittstelle erst, wenn eine App von TikTok geprüft wurde. Ungeprüfte Apps dürfen nur privat posten. repo2social nutzt deshalb den Weg „Entwurf in die App“: Das Video landet in deinem TikTok-Posteingang und du veröffentlichst es dort selbst. Alternativ: „TikTok (von Hand)“ mit Download-Paket.

### Warum gibt es keine Xing-Anbindung?
Xing bietet keine Schnittstelle zum Posten auf persönlichen Profilen an. repo2social erstellt dir ein Paket mit Bild und Text und öffnet xing.com, damit du es in wenigen Sekunden selbst teilst.

### Warum sind Links auf Instagram nicht anklickbar?
Das ist eine Regel von Instagram: In normalen Beiträgen sind Links nie anklickbar, und den Link-Sticker für Storys kann man über die Schnittstelle nicht setzen. Deshalb steht der Kurzlink groß auf der Grafik und es gibt den Hinweis „Link in der Bio“.

### Wie funktioniert PeerTube?
PeerTube ist eine freie Video-Plattform im Fediverse – wie YouTube, nur dezentral und ohne Werbung. Du brauchst ein Konto auf einer PeerTube-Instanz (Liste auf joinpeertube.org). repo2social lädt dein Video in deinen Kanal hoch: Die **erste Zeile** des Textes wird zum Titel, der Rest zur Beschreibung, **#Hashtags** werden zu Schlagwörtern (höchstens 5). Ist ein Bild ausgewählt, wird es zum **Vorschaubild**. Unter 🔑 Konten wählst du Kanal, Sichtbarkeit (öffentlich, nur mit Link, privat) und eine Lizenz, zum Beispiel CC-BY. Große Videos werden in Teilen hochgeladen, damit Abbrüche nicht alles zunichtemachen. Danach wandelt PeerTube das Video um; das kann je nach Instanz einige Minuten dauern.

### Brauche ich FFmpeg?
Nur für Videos (Umwandeln, Kurzvideos im Studio, Vorschaubilder). Ohne FFmpeg funktionieren Screenshots, Bilder und Texte trotzdem. Unter Windows installierst du FFmpeg z. B. mit `winget install ffmpeg`, unter macOS mit `brew install ffmpeg`, unter Linux über die Paketverwaltung.

### Kann ich die App komplett ohne Maus bedienen?
Ja. Alle Knöpfe, Felder, Reiter, Bilder und der Farbwähler sind mit der Tastatur erreichbar. Unter **⚙️ Anzeige** findest du alle Tastenkürzel. Screenreader bekommen Ansagen, zum Beispiel wenn Screenshots fertig sind.

### Darf ich repo2social verändern und weitergeben?
Ja, ausdrücklich. Die MIT-Lizenz erlaubt alles, auch kommerzielle Nutzung. Einzige Bedingung: Der Hinweis „Copyright (c) 2026 schelter87“ und der Lizenztext bleiben erhalten. Mehr dazu unter **Weitergeben & Forken**.

### Ich habe einen Fehler gefunden. Was tun?
Klicke oben auf **💬 Feedback**. Du kannst die Meldung als GitHub-Issue öffnen, per E-Mail schicken oder den Text kopieren. Es wird nichts automatisch verschickt.

### Ist das rechtlich in Ordnung?
Für deine Inhalte bist du selbst verantwortlich. Fotografiere nur Seiten, die du zeigen darfst, nutze nur Musik, Bilder und Videos, an denen du die Rechte hast, und frag Personen, bevor du Fotos von ihnen veröffentlichst. Das hier ist keine Rechtsberatung.

# Dokumentation

## Lite-Version (im Browser, ohne Installation)
Adresse: [https://schelter87.github.io/repo2social/lite/](https://schelter87.github.io/repo2social/lite/). Die Datei liegt im Repo unter `docs/lite/index.html`. Du kannst sie auch herunterladen und lokal öffnen. Dann fehlen nur die mitgelieferten Schriften, falls der Ordner `docs/fonts` nicht daneben liegt.

**Ablauf in 6 Schritten:** 1. GitHub-Projekt oder Beitrag ohne GitHub · 2. Seite anschauen (Desktop, Tablet, Handy) und Bildschirmfoto · 3. Projekt-Karte, eigene Bilder und Videos, Bildbeschreibungen · 4. Studio: Text aufs Bild · 5. Texte pro Plattform · 6. Veröffentlichen oder ZIP herunterladen.

**Unterschiede zur Vollversion:**
- **Screenshots** macht die Lite-Version nicht automatisch. Sie zeigt die Seite in einem Rahmen in Desktop-, Tablet- oder Handy-Breite. „📸 Bildschirmfoto“ nimmt über die Bildschirmfreigabe des Browsers ein einzelnes Bild auf. Wähle dabei **diesen Tab**. Das klappt am Computer in Chrome, Edge und Firefox. Seiten, die die Anzeige in einem Rahmen verbieten (z. B. github.com), öffnest du in einem neuen Tab.
- **Direkt posten** geht auf Mastodon, Bluesky, Misskey und Lemmy, sofern die Instanz Anfragen von anderen Webseiten erlaubt (CORS). Bei den anderen Plattformen öffnet sich ein Teilen-Fenster mit dem fertigen Text, oder du kopierst den Text. Bilder lädst du dort selbst hoch.
- **Nicht enthalten:** Kurzvideos und Storys, Lesbarkeits-Prüfung, Link-Kürzer, KI-Texte, Bild-Hosting, gespeicherte Projekte.
- **Gleich:** Anzeige-Einstellungen, Tastaturbedienung, Spracherkennung Deutsch/Englisch, Texte, Bildbeschreibungen, ZIP-Export.

**Datenschutz in der Lite-Version:** Es gibt keinen Server. Die Seite lädt nichts von fremden Servern außer dem, was du auslöst: GitHub (beim Einlesen), die Seite in der Vorschau und die Plattformen, auf denen du postest. Zugangsdaten werden nur an die jeweilige Plattform geschickt und beim Schließen des Tabs vergessen. Mit „Zugangsdaten in diesem Browser merken“ speichert dein Browser sie. Mach das nur auf deinem eigenen Gerät. „Alles vergessen“ löscht sie wieder.

## Installation
1. **Python 3.10 oder neuer** installieren (python.org).
2. Für Videos zusätzlich **FFmpeg** installieren.
3. Den Ordner entpacken und starten: Windows: Doppelklick auf `start.bat`. macOS/Linux: `./start.sh`.
4. Beim ersten Start wird alles eingerichtet (1–2 Minuten). Danach öffnet sich der Browser mit `http://localhost:8787`.

Die App ist nur auf deinem Rechner erreichbar. Beenden: im Fenster mit der Konsole `Strg` + `C` drücken.

## Der Ablauf in 7 Schritten
1. **Was möchtest du teilen?** Ein GitHub-Projekt oder etwas anderes ohne GitHub.
2. **Screenshots** werden automatisch erstellt (Fortschritt wird angezeigt).
3. **Bilder auswählen:** Screenshots und fertige Grafiken auswählen, nach Lesbarkeit, Gerät oder Sprache filtern.
4. **Eigene Fotos & Videos** hinzufügen, Reihenfolge festlegen, Bildbeschreibungen schreiben.
5. **Studio:** Text auf Bilder legen, Kurzvideos bauen (optional).
6. **Link & Texte:** Kurzlink und Texte pro Plattform, aus Vorlage oder mit KI.
7. **Veröffentlichen & herunterladen:** automatisch posten, Pakete für Plattformen ohne Schnittstelle, ZIP-Download.

## Quellen bei GitHub-Projekten
Nach der Suche wählst du in Reitern, was angeschaut werden soll:
- **GitHub-Seite:** Repo-Startseite mit README, Releases, Live-Seite (GitHub Pages), Homepage.
- **index.html:** alle `index.html` im Repo, live oder direkt aus dem Repo dargestellt.
- **sitemap.xml:** Die Sitemap wird gelesen, du kreuzt die gewünschten Seiten an. Zu jeder Adresse sucht repo2social die passende Datei im Repo.
- **Ordner:** Durch die Ordner klicken; Ordneransicht auf GitHub, Live-Ordner, HTML-Dateien oder die GitHub-Ansicht einer Datei fotografieren.
- **Eigene Adresse:** jede öffentliche Webseite.

Bei einem Benutzernamen werden alle seine öffentlichen Repos angezeigt (mit Hinweis, wo `index.html` und `sitemap.xml` liegen).

## Beiträge ohne GitHub
Wähle „Etwas anderes (ohne GitHub)“. Fülle Titel, Beschreibung, Link (optional) und Hashtags aus. Optional:
- eine öffentliche Adresse fotografieren,
- eine eigene Webseite als **ZIP**, als **HTML-Dateien** oder als **ganzen Ordner** hochladen. Sie bleibt auf deinem Rechner und wird nur lokal angezeigt und fotografiert.

Fotos und Videos fügst du in Schritt 4 hinzu.

## Sprache und Lesbarkeit
- Die Sprache jeder Seite wird erkannt (Deutsch, Englisch, Französisch, Spanisch, Niederländisch, Italienisch).
- Übersetzt sich eine Seite je nach Browsersprache selbst, werden **beide Sprachen** fotografiert.
- Jede Seite wird in drei Größen fotografiert: Desktop, Tablet, Handy. Dazu kommen ein Handy-Ausschnitt im Format 4:5 und vergrößerte Ausschnitte für Desktop und Tablet.
- Die Bewertung „gut lesbar / grenzwertig / zu klein“ beruht auf der gemessenen Schriftgröße und dem Kontrast.

## Fertige Grafiken
Für jedes Projekt entstehen drei Grafiken: **Beitrag 4:5**, **Story 9:16** und **Querformat 16:9**, jeweils mit Titel, Beschreibung, Schlagworten, Kurzlink und einem Screenshot. Welcher Screenshot verwendet wird, wählst du mit „☆ für Grafik“.

## Studio: Bilder mit Text und Kurzvideos
- **Formate:** 9:16 (Reels, TikTok, Shorts, Twitch- und Instagram-Storys), 4:5, 1:1, 16:9.
- **Einpassen:** ganzes Bild mit unscharfem Hintergrund oder formatfüllend zuschneiden.
- **Textstil:** Schrift (auch Atkinson Hyperlegible, Lexend, OpenDyslexic), Größe, Farbe, Kastenfarbe und Deckkraft, Ausrichtung, fett. Der Kontrast zwischen Text und Kasten wird geprüft.
- **Pro Folie:** eigener Text, Position (oben, Mitte, unten), Dauer in Sekunden.
- **Video:** leichter Zoom bei Bildern, Originalton behalten, eigene Musik mit Lautstärke, Abschlussbild mit Link.
- Text wird mit Abstand zu den Rändern gesetzt, damit Bedienelemente der Apps ihn nicht verdecken.
- Twitch- und Instagram-Storys sind auf 60 Sekunden begrenzt. Ist das Video länger, warnt das Studio.

## Plattformen mit automatischem Posten

| Plattform | Art | Was du brauchst |
|---|---|---|
| Mastodon (auch GoToSocial, Akkoma) | Fediverse, Open Source | Instanz-URL + Token |
| Bluesky | offenes Protokoll | Handle + App-Passwort |
| Lemmy | Fediverse-Foren | Instanz, Benutzer, Passwort, Communities |
| PeerTube | Fediverse-Videos | Instanz, Benutzer, Passwort, optional Kanal, Sichtbarkeit, Lizenz |
| Pixelfed | Fediverse, Fotos | Instanz-URL + Token |
| Misskey / Sharkey | Fediverse | Instanz-URL + Token |
| Threads | Meta | Meta-App, Token, öffentliches Bild-Hosting |
| Instagram | Meta | Business-/Creator-Konto, Meta-App, Bild-Hosting |
| LinkedIn | Microsoft | LinkedIn-App mit „Share on LinkedIn“, Verbindung per Klick |
| TikTok | ByteDance | TikTok-App mit Upload-Recht, Video landet als Entwurf in der App |
| Telegram | Kanal/Gruppe | Bot-Token, Bot als Admin |
| Discord | Server-Kanal | Webhook-URL |
| X (Twitter) | kostenpflichtig | Entwicklerkonto mit Guthaben |

Vor dem Posten zeigt jede Plattform, wie viele Medien sie nimmt und was weggelassen wird. Ein **Testlauf** prüft alles, ohne zu posten.

## Plattformen „von Hand“
Für Plattformen ohne (freie) Schnittstelle baut repo2social ein **Paket**: passende Medien, Text zum Kopieren und eine Anleitung. Dazu öffnet es die Upload-Seite. Enthalten sind: Twitch-Story, TikTok (von Hand), YouTube Shorts, Xing, LinkedIn (von Hand), Facebook, Reddit, WhatsApp-Status/-Kanal, Pinterest.

## Konten einrichten (🔑 Konten)
Jede Plattform hat einen eigenen Bereich mit Erklärungen. „Verbindung testen“ prüft die Zugangsdaten, ohne etwas zu posten. Bei **LinkedIn** und **TikTok** trägst du Client-ID und Secret deiner eigenen Entwickler-App ein und klickst dann auf „Verbinden“. Als Weiterleitungsadresse trägst du in der App ein:
- LinkedIn: `http://localhost:8787/oauth/linkedin/callback`
- TikTok: `http://localhost:8787/oauth/tiktok/callback`

## Bild-Hosting für Threads und Instagram
Meta lädt Bilder und Videos selbst von einer öffentlichen Adresse. Zwei Möglichkeiten:
- **github:** Dateien werden in einen Branch eines **öffentlichen** Repos geladen. Achtung: Sie bleiben dort dauerhaft öffentlich, auch in der Git-Historie.
- **self:** Die App gibt die Dateien über einen Tunnel frei (z. B. `cloudflared tunnel --url http://localhost:8787`). Über den Tunnel sind **nur** die freigegebenen Dateien erreichbar, nie die Oberfläche oder Zugangsdaten.

## Kurzlinks
Reihenfolge: Shlink (selbst gehostet, Open Source) → YOURLS (selbst gehostet, Open Source) → Bitly → is.gd → TinyURL. Wenn nichts erreichbar ist, wird der Originallink verwendet. Bei Lemmy wird immer der volle Link verwendet.

## Texte und KI
Texte entstehen aus Vorlagen (Deutsch, Englisch oder beides), mit Zeichenzähler pro Plattform. Optional kann eine KI Vorschläge schreiben: **Ollama** läuft lokal auf deinem Rechner, **Claude** (Anthropic) läuft in der Cloud. Bei Lemmy und Reddit ist die erste Zeile der Titel.

## Herunterladen und Export
- **⬇** an jeder Kachel lädt die einzelne Datei herunter.
- **Alles als ZIP:** Ordner `medien` (in deiner Reihenfolge, mit Bildbeschreibungen), Ordner `texte` (ein Text pro Plattform), `LIESMICH.txt` mit Tipps.
- **Pakete pro Plattform** bei den Plattformen „von Hand“.

## Anzeige und Barrierefreiheit (⚙️ Anzeige)
- Hell, Dunkel oder wie das System; acht Farbschemas, darunter hoher Kontrast.
- Eigene Farben für Hintergrund, Text, Akzent, Rahmen und Fokus mit Farbwähler (Farbfeld, Farbton-Regler, HEX/RGB/HSL-Eingabe, Pipette), dazu eine laufende Kontrastprüfung.
- Schriften Atkinson Hyperlegible, Lexend, OpenDyslexic und weitere; Schriftgröße, Zeilen-, Buchstaben- und Wortabstand.
- Rahmenstärke, -art, Rundung; großer Fokusrahmen; große Klickflächen; Links unterstreichen; Animationen aus.
- Zoom von 50 bis 300 Prozent.

## Tastatur

| Taste | Wirkung |
|---|---|
| `Tab` / `Umschalt` + `Tab` | nächstes / vorheriges Element |
| `Enter` / `Leertaste` | Knopf drücken, Kästchen an/aus |
| `←` `→` | Reiter wechseln, Regler bewegen |
| `Esc` | Fenster schließen |
| `Alt` + `Umschalt` + `A` | Anzeige-Einstellungen |
| `Alt` + `Umschalt` + `D` | Hell / Dunkel |
| `Alt` + `Umschalt` + `+` / `−` / `0` | Zoom |
| `Alt` + `Umschalt` + `1` … `7` | zu Schritt 1–7 springen |

## Dateien und Ordner
- `app.py`: Server und Schnittstellen
- `core/`: Screenshots, Sprache, Grafiken, Studio, Medien, Export, Kurzlinks
- `platforms/`: ein Modul pro Plattform
- `static/`: Oberfläche, Schriften, diese Hilfe
- `config.json`: deine Zugangsdaten (nie weitergeben)
- `data/`: Projekte, Screenshots, Uploads

## Fehlerbehebung
- **„GitHub-Limit erreicht“:** Trage unter 🔑 Konten ein GitHub-Token ein.
- **Video-Knöpfe sind gesperrt:** FFmpeg fehlt.
- **Threads/Instagram: Bild kann nicht geladen werden:** Das Bild-Hosting ist nicht öffentlich erreichbar. Prüfe das Repo (muss öffentlich sein) oder die Tunnel-Adresse.
- **PeerTube: „Kanal nicht gefunden“:** Trage den Kanalnamen so ein, wie er in der Adresse steht (z. B. `mein_kanal`), oder lass das Feld leer.
- **Lemmy- oder PeerTube-Anmeldung schlägt fehl:** Bei aktivierter Zwei-Faktor-Anmeldung ist ein Login über die Schnittstelle nicht möglich. Nutze ein eigenes Konto für Ankündigungen.
- **LinkedIn/TikTok „redirect_uri“-Fehler:** Die Weiterleitungsadresse in deiner Entwickler-App muss genau wie oben angegeben eingetragen sein.

## Weitere Plattformen (Ideen)
Diese Plattformen sind kostenlos nutzbar und hätten eine Schnittstelle, sind aber noch nicht eingebaut: **Nostr**, **Tumblr**, **dev.to** und **Hashnode** (Entwickler-Blogs), **Matrix**-Räume, **Slack**/**Mattermost** per Webhook, **Friendica**. Für YouTube, Facebook-Seiten, Pinterest und Reddit gibt es Schnittstellen, die aber eine Prüfung durch den Anbieter oder Einschränkungen haben.

# Datenschutz

## Grundsatz
repo2social läuft nur auf deinem Rechner. Es gibt keinen Server von uns, keine Anmeldung, keine Analyse, kein Tracking und keine Werbung. Schriften und Programmteile liegen lokal, es werden keine fremden Schriften oder CDNs geladen. Die Oberfläche ist nur unter `localhost` erreichbar.

## Was auf deinem Rechner gespeichert wird
- **`config.json`:** deine Zugangsdaten (Tokens, App-Passwörter), im Klartext. Unter Linux/macOS mit Dateirechten nur für dich. Gib diese Datei nie weiter und lade sie nicht hoch.
- **Ordner `data`:** Projekte, Screenshots, Grafiken, deine hochgeladenen Fotos, Videos, Musik und Webseiten.
- **Dein Browser** speichert Anzeige-Einstellungen, deine Auswahl, Studio-Entwürfe und welche Plattformen aktiv sind.

**Löschen:** einzelne Projekte unter 🗂 Projekte, alles auf einmal mit „Alle Daten löschen“. Zugangsdaten entfernst du, indem du `config.json` löschst. Browser-Einstellungen löschst du über die Website-Daten für `localhost` in deinem Browser.

## Was deinen Rechner verlässt – und wann

| Aktion | Was wird gesendet | An wen |
|---|---|---|
| GitHub durchsuchen | Benutzername/Repo, ggf. dein Token | GitHub |
| Seite fotografieren | normaler Seitenaufruf (deine IP-Adresse ist sichtbar) | Betreiber der Seite |
| Link kürzen | der lange Link | dein Shlink/YOURLS-Server oder Bitly, is.gd, TinyURL |
| KI-Texte (optional) | Projektinfos und README-Auszug | Ollama (lokal) oder Anthropic (Cloud) |
| Veröffentlichen | Texte, Bilder, Videos, Bildbeschreibungen | nur die Plattformen, die du ausgewählt hast |
| Bild-Hosting für Threads/Instagram | Bilder und Videos | öffentliches GitHub-Repo oder Tunnel-Anbieter |
| Feedback | nur was du selbst abschickst | GitHub (öffentlich) oder E-Mail |

Cookie-Banner werden beim Fotografieren nur **ausgeblendet**, nicht akzeptiert.

## Wichtige Hinweise
- **Veröffentlicht ist öffentlich.** Was du postest, unterliegt den Regeln und Datenschutzbestimmungen der jeweiligen Plattform.
- **GitHub-Bild-Hosting ist dauerhaft öffentlich.** Dateien bleiben in der Git-Historie, auch wenn du sie löschst.
- **Rechte Dritter:** Personen auf Fotos fragen, nur Musik und Material mit Rechten verwenden, keine vertraulichen Inhalte fotografieren.
- **Kurzlink-Dienste** können Klicks zählen. Wer das nicht möchte, nutzt Shlink oder YOURLS auf dem eigenen Server.

# Andere Tools & Lizenzen

## Bausteine von repo2social

| Baustein | Zweck | Lizenz |
|---|---|---|
| Python | Programmiersprache | PSF-Lizenz |
| FastAPI | Server-Schnittstelle | MIT |
| Uvicorn | Webserver | BSD-3-Clause |
| Requests, python-multipart | Internet-Anfragen, Uploads | Apache-2.0 |
| requests-oauthlib | Anmeldung bei X | ISC |
| Playwright + Chromium | Screenshots, Text-Ebenen | Apache-2.0 / BSD-3-Clause |
| Pillow | Bilder bearbeiten | MIT-CMU |
| FFmpeg (optional) | Videos | LGPL-2.1+ / GPL-2+ (je nach Paket) |
| Atkinson Hyperlegible | Schrift | SIL OFL 1.1 (© Braille Institute) |
| Lexend | Schrift | SIL OFL 1.1 (© Lexend Project Authors) |
| OpenDyslexic | Schrift | SIL OFL 1.1 (© Abbie Gonzalez, geschützter Schriftname) |

Die Lizenztexte der Schriften liegen im Ordner `static/fonts`.

## Optionale Dienste und Werkzeuge

| Werkzeug | Zweck | Lizenz |
|---|---|---|
| Ollama | KI lokal | MIT |
| Shlink, YOURLS | eigener Link-Kürzer | MIT |
| cloudflared | Tunnel für Bild-Hosting | Apache-2.0 |
| Bitly, is.gd, TinyURL | Link-Kürzer | Dienste von Drittanbietern |
| Anthropic Claude | KI in der Cloud | Dienst eines Drittanbieters |

## Plattformen
- **Freie Software:** Mastodon, Pixelfed, Lemmy, Misskey, PeerTube (jeweils AGPL-3.0); Bluesky (AT Protocol, Referenz-Software unter MIT/Apache-2.0).
- **Kommerziell:** GitHub, Threads, Instagram, Facebook, LinkedIn, TikTok, X, Discord, Telegram (Apps teils GPL), Twitch, YouTube, Xing, Reddit, Pinterest, WhatsApp.

## Ähnliche Projekte
Wer eine große Lösung zum Selbst-Hosten sucht: **Postiz** (AGPL-3.0) und **Mixpost** (Lite-Version MIT). Beide sind Planungs-Tools ohne die Screenshot-Funktion von repo2social.

# Weitergeben & Forken

repo2social steht unter der **MIT-Lizenz**, © 2026 **schelter87** (github.com/schelter87). Das heißt:
- Du darfst den Code benutzen, kopieren, verändern, zusammenführen, veröffentlichen, verkaufen und weiterentwickeln, auch in eigenen Projekten.
- **Bedingung:** Der Hinweis „Copyright (c) 2026 schelter87“ und der Lizenztext aus der Datei `LICENSE` müssen in jeder Kopie und jedem Fork erhalten bleiben.
- Es gibt keine Gewährleistung.

Diese Hilfe und die Dokumentation stehen unter **CC BY 4.0**: frei verwendbar, auch verändert, mit Namensnennung „schelter87“.

**Ausnahme:** Die mitgelieferten Schriften stehen unter der SIL Open Font License. Wenn du die Schriftdateien weitergibst, gib ihre Lizenzdateien aus `static/fonts` mit.

**Ausdrücklich erwünscht:** Forke das Projekt, baue neue Plattformen ein, übersetze es, mach es besser, ganz ohne Rückfrage. Ein kurzer Hinweis wie „Basiert auf repo2social von @schelter87“ in deinem README freut uns. Und wenn du magst, erzähl uns davon über Feedback.

# Feedback

Klicke oben auf **💬 Feedback**. Wähle die Art (Fehler, Idee, Barrierefreiheit, Frage, Lob), schreibe Titel und Beschreibung und entscheide selbst:
- **Auf GitHub melden:** öffnet ein vorausgefülltes Issue. Das Issue ist öffentlich.
- **Per E-Mail:** öffnet dein E-Mail-Programm (wenn eine Adresse eingetragen ist).
- **Text kopieren:** zum Einfügen, wo du möchtest.

Technische Infos (Version, Browser, Bildschirmgröße, aktive Plattformen) werden nur angehängt, wenn du das Häkchen setzt. Zugangsdaten und Inhalte werden nie angehängt. Vorher siehst du eine Vorschau.

Wer einen Fork betreibt, trägt unter 🔑 Konten → Feedback-Kanal ein eigenes Repo und eine E-Mail-Adresse ein.

# Versionen

## {{VERSION}}
- **repo2social Lite:** neue Version ohne Installation, direkt im Browser (eine HTML-Datei auf GitHub Pages)

## 0.5.1
- **Lizenz:** jetzt MIT mit Urhebernennung (© 2026 schelter87) statt MIT-0, Dokumentation CC BY 4.0 statt CC0

## 0.5.0
- **PeerTube:** Videos in deinen Kanal hochladen, mit Titel, Beschreibung, Schlagwörtern, Vorschaubild, Sichtbarkeit und Lizenz; große Dateien in Teilen

## 0.4
- Beiträge **ohne GitHub**: eigene Fotos, Videos, Webseiten (ZIP, Dateien, Ordner)
- **Studio:** Text auf Bilder, Kurzvideos 9:16/4:5/1:1/16:9 mit Musik und Abschlussbild
- Neue Plattformen: **Lemmy**, **Misskey**, **LinkedIn**, **TikTok** (Entwurf in die App)
- Pakete für Plattformen ohne Schnittstelle: Twitch-Story, Xing, YouTube Shorts, Facebook, Reddit, WhatsApp, Pinterest
- Download einzelner Dateien und ZIP-Export
- Hilfe „Über“ mit FAQ, Dokumentation, Datenschutz und Lizenzen, durchsuchbar, auf Deutsch, in einfacher Sprache und auf Englisch
- Feedback-Kanal, Lizenz MIT-0

## 0.3
- Quellen-Auswahl: GitHub-Seite, index.html, sitemap.xml, Ordner, Adresse
- Anzeige & Barrierefreiheit: Farbschemas, Farbwähler, Schriften, Rahmen, Zoom, Tastatur

## 0.2
- Web-Oberfläche, Lesbarkeitsprüfung, Mastodon, Bluesky, Threads, Instagram, Pixelfed, Telegram, Discord, X
