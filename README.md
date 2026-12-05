# repo2social 🚀

🌐 **Webseite:** https://schelter87.github.io/repo2social/ · ⬇ **Download:** [neueste Version](../../releases/latest)

**Projekte, Webseiten, Fotos und Videos auf vielen Plattformen gleichzeitig teilen** – mit lesbaren Screenshots, Bildern mit Text, Kurzvideos für Reels/TikTok/Shorts/Twitch-Storys und fertigen Texten. Läuft lokal auf deinem Rechner. Kein Tracking. **MIT-Lizenz**: frei nutzbar und forkbar – bitte mit Nennung von [@schelter87](https://github.com/schelter87).

> Die vollständige, durchsuchbare Hilfe (FAQ, Dokumentation, Datenschutz, Lizenzen) steckt in der App unter **ℹ️ Über**: auf Deutsch, in einfacher Sprache und auf Englisch. Die Dateien liegen in `static/about/`.

> 🧪 **Ohne Installation ausprobieren:** [repo2social Lite](https://schelter87.github.io/repo2social/lite/) läuft direkt im Browser. Mehr dazu unter [Lite-Version](#lite-version-direkt-im-browser).

## Inhalt
- [Lite-Version: direkt im Browser](#lite-version-direkt-im-browser)
- [Installieren und öffnen](#installieren-und-öffnen)
- [Bedienen – die 7 Schritte](#bedienen--die-7-schritte)
- [Konten verbinden](#konten-verbinden)
- [Beenden, aktualisieren, Probleme lösen](#beenden-aktualisieren-probleme-lösen)
- [English version](#repo2social--english)

## Lite-Version: direkt im Browser

**👉 https://schelter87.github.io/repo2social/lite/**

Die Lite-Version ist eine einzelne HTML-Seite. Sie läuft komplett in deinem Browser, ohne Installation, ohne Server, ohne Tracking und ohne Cookies. Sie ist gut, um repo2social auszuprobieren oder schnell einen Beitrag zu machen. Die Datei liegt in [`docs/lite/index.html`](docs/lite/index.html).

| | Lite (Browser) | Vollversion (installiert) |
|---|---|---|
| GitHub-Projekt einlesen, `index.html`, `sitemap.xml`, Ordner | ✅ | ✅ |
| Beiträge ohne GitHub | ✅ | ✅ |
| Deutsch/Englisch erkennen | ✅ | ✅ |
| Webseite in Desktop-, Tablet- und Handy-Breite anschauen | ✅ | ✅ |
| Screenshots | 📸 per Bildschirmfreigabe, von Hand | ✅ automatisch, mit Lesbarkeits-Prüfung |
| Projekt-Karten, Bilder mit Text (Studio) | ✅ | ✅ |
| Kurzvideos, Twitch-/Reels-Storys | ❌ | ✅ (mit FFmpeg) |
| Eigene Fotos und Videos, Bildbeschreibungen | ✅ | ✅ |
| Texte für 20 Plattformen | ✅ | ✅ (+ KI optional) |
| Direkt posten | Mastodon, Bluesky, Misskey, Lemmy | + Threads, Instagram, LinkedIn, TikTok, PeerTube, Pixelfed, Telegram, Discord, X |
| Andere Plattformen | Teilen-Fenster oder Text kopieren | Paket zum Hochladen |
| Link-Kürzer, Projekte speichern | ❌ | ✅ |
| ZIP-Download, Anzeige-Einstellungen, Tastatur | ✅ | ✅ |

**So geht's:** Seite öffnen → Benutzername oder Repo-Link eingeben (oder „ohne GitHub“) → Quelle wählen und anschauen → Karte erzeugen, Bildschirmfoto machen oder eigene Bilder hinzufügen → Texte prüfen → „🚀 Veröffentlichen“ oder „⬇ Alles als ZIP“.

**Zugangsdaten** trägst du unter „🔑 Konten“ ein. Sie werden nur an die jeweilige Plattform geschickt und standardmäßig beim Schließen des Tabs vergessen. Mit dem Häkchen „merken“ speichert dein Browser sie. Das solltest du nur auf deinem eigenen Gerät machen. Direktes Posten klappt nur, wenn die Instanz Anfragen von anderen Webseiten erlaubt (CORS). Bei Mastodon, Bluesky und Misskey ist das normal. Bei manchen Lemmy-Instanzen nicht.

**Bildschirmfoto:** Klicke auf „📸 Bildschirmfoto“ und wähle im Fenster des Browsers **diesen Tab**. Das klappt in Chrome, Edge und Firefox am Computer, nicht auf dem Handy. Manche Seiten lassen sich nicht im Rahmen anzeigen. Dann öffnest du sie in einem neuen Tab und machst das Bildschirmfoto selbst.

## Installieren und öffnen

Du brauchst nur einmal **Python** und – wenn du Videos machen willst – **FFmpeg**. Danach startest du das Tool mit einem Doppelklick.

### 1. Python installieren (einmalig)
- **Windows:** Auf [python.org/downloads](https://www.python.org/downloads/) den gelben Knopf „Download Python“ klicken und die Datei öffnen. **Wichtig:** Im ersten Fenster unten das Häkchen **„Add python.exe to PATH“** setzen, dann „Install Now“.
- **macOS:** Ebenfalls auf [python.org/downloads](https://www.python.org/downloads/) herunterladen und installieren.
- **Linux:** Meist schon vorhanden. Sonst z. B. `sudo apt install python3 python3-venv`.

### 2. FFmpeg installieren (nur für Videos, optional)
- **Windows:** Eingabeaufforderung öffnen (Windows-Taste, `cmd` eintippen, Enter) und `winget install ffmpeg` eingeben.
- **macOS:** `brew install ffmpeg` (mit [Homebrew](https://brew.sh)).
- **Linux:** `sudo apt install ffmpeg`.

Ohne FFmpeg funktionieren Screenshots, Bilder und Texte trotzdem – nur die Video-Knöpfe sind dann gesperrt.

### 3. repo2social herunterladen
1. Rechts auf dieser Seite unter **„Releases“** auf **repo2social 0.5.0** klicken (oder [direkt hier](../../releases/latest)).
2. Unter „Assets“ die Datei **`repo2social-0.5.0.zip`** herunterladen.
3. Die ZIP **entpacken** (Windows: Rechtsklick → „Alle extrahieren…“). Du bekommst einen Ordner `repo2social`.

### 4. Starten
- **Windows:** Im Ordner `repo2social` doppelt auf **`start.bat`** klicken.
- **macOS/Linux:** Terminal im Ordner öffnen und `./start.sh` eingeben (beim ersten Mal ggf. vorher `chmod +x start.sh`).

**Beim ersten Start** richtet sich das Tool selbst ein (Programmteile und ein Browser für Screenshots werden geladen). Das dauert **1–2 Minuten**. Danach öffnet sich dein Browser automatisch mit **http://localhost:8787** – das ist die Oberfläche. Öffnet er sich nicht, gib diese Adresse selbst in den Browser ein.

Ab dem zweiten Start geht es in wenigen Sekunden. Das schwarze Fenster (Konsole) muss offen bleiben, solange du das Tool benutzt.

> Das Tool läuft nur auf deinem Rechner. Niemand anderes kann die Oberfläche aufrufen.

## Bedienen – die 7 Schritte

Die Oberfläche führt dich von oben nach unten durch sieben Schritte:

1. **Was möchtest du teilen?**
   - *GitHub-Projekt:* Benutzernamen oder Repo-Link eingeben, auf **Suchen** klicken. Dann über die Reiter wählen, was fotografiert werden soll (GitHub-Seite, `index.html`, `sitemap.xml`, Ordner oder eigene Adresse) und **📸 Screenshots erstellen** klicken.
   - *Etwas anderes (ohne GitHub):* Titel, Beschreibung, optional Link und Hashtags eintragen. Optional eine Webseite angeben oder hochladen. Dann **Weiter**.
2. **Screenshots werden erstellt** – kurz warten, der Fortschritt wird angezeigt.
3. **Bilder auswählen** – mit dem **runden Knopf** oben links an einem Bild auswählen. Grün markiert = auf dem Handy gut lesbar. Ein Klick aufs Bild vergrößert es. Mit „☆ für Grafik“ bestimmst du den Screenshot in den fertigen Grafiken.
4. **Eigene Fotos & Videos** – Dateien hineinziehen oder auswählen, Reihenfolge mit ↑ ↓ ändern, kurze **Bildbeschreibung** (Alt-Text) eintragen.
5. **Studio** (optional) – „Aktuelle Auswahl übernehmen“, pro Folie Text schreiben, Format wählen (z. B. 9:16 für Reels/TikTok/Twitch-Story), dann **Bilder mit Text erzeugen** oder **Kurzvideo erzeugen**.
6. **Link & Texte** – Kurzlink prüfen, Sprache wählen, die Texte pro Plattform anpassen. Der Zähler zeigt, ob der Text zu lang ist.
7. **Veröffentlichen & herunterladen** – Plattformen ankreuzen, erst **Testlauf**, dann **🚀 Jetzt veröffentlichen**. Für Plattformen ohne Schnittstelle (Twitch, Xing …) bekommst du ein **Paket** zum Herunterladen. Mit **⬇ Alles als ZIP** lädst du alles herunter.

**Oben in der Leiste:**
- **⚙️ Anzeige** – Hell/Dunkel, Farben, Schrift, Rahmen, Zoom (Barrierefreiheit)
- **🔑 Konten** – Zugangsdaten für die Plattformen
- **ℹ️ Über** – ausführliche Hilfe mit Suche, FAQ und Datenschutz (auch in einfacher Sprache und Englisch)
- **💬 Feedback** – Fehler oder Ideen melden
- **🗂 Projekte** – frühere Projekte öffnen oder löschen

**Ohne Maus:** Mit `Tab` springst du von Knopf zu Knopf, `Enter` drückt, `Esc` schließt Fenster. `Alt` + `Umschalt` + `A` öffnet die Anzeige-Einstellungen.

## Konten verbinden

Unter **🔑 Konten** hat jede Plattform einen eigenen Bereich mit Erklärung zu jedem Feld und einem Knopf **„Verbindung testen“**. Am schnellsten geht es mit:
- **Mastodon:** Instanz-Adresse + Token (Mastodon → Einstellungen → Entwicklung → Neue Anwendung)
- **Bluesky:** Handle + **App-Passwort** (Bluesky → Einstellungen → Datenschutz und Sicherheit → App-Passwörter) – nicht dein normales Passwort!

Deine Zugangsdaten werden nur auf deinem Rechner in der Datei `config.json` gespeichert. Gib diese Datei niemals weiter.

## Beenden, aktualisieren, Probleme lösen

- **Beenden:** Das schwarze Konsolenfenster schließen (oder darin `Strg` + `C`).
- **Neue Version:** Neue ZIP herunterladen und entpacken. Wenn du deine Einstellungen behalten willst, kopiere `config.json` und den Ordner `data` aus dem alten Ordner in den neuen.
- **„Python wurde nicht gefunden“ (Windows):** Python neu installieren und das Häkchen **„Add python.exe to PATH“** setzen.
- **Windows zeigt „Der Computer wurde durch Windows geschützt“:** auf „Weitere Informationen“ → „Trotzdem ausführen“ klicken. Das erscheint bei Skripten aus dem Internet.
- **Browser öffnet sich nicht:** http://localhost:8787 selbst im Browser eingeben.
- **Alles neu einrichten:** Den Ordner `.venv` im `repo2social`-Ordner löschen und neu starten.
- Weitere Hilfe: in der App unter **ℹ️ Über → Dokumentation → Fehlerbehebung**, oder über **💬 Feedback** fragen.

## Was es kann

- **Quellen:** GitHub-Repos (Repo-Seite, `index.html`, `sitemap.xml`, Ordner) oder **ohne GitHub**: eigene Fotos, Videos, beliebige Adressen, eigene Webseiten als ZIP, Dateien oder Ordner
- **Screenshots** in Desktop-, Tablet- und Handygröße, auf Deutsch und Englisch, mit **Lesbarkeits- und Kontrastprüfung**
- **Fertige Grafiken** 4:5, 9:16, 16:9
- **Studio:** Text auf Bilder legen, **Kurzvideos** 9:16/4:5/1:1/16:9 mit Musik, Zoom und Abschlussbild
- **Automatisch posten:** Mastodon, Bluesky, Lemmy, PeerTube (Video), Pixelfed, Misskey, Threads, Instagram, LinkedIn, TikTok (als Entwurf in die App), Telegram, Discord, X (unter Vorbehalt, kostenpflichtig)
- **Von Hand hochladen** mit fertigem Paket: Twitch-Story, Xing, YouTube Shorts, TikTok, LinkedIn, Facebook, Reddit, WhatsApp, Pinterest
- **Download** einzelner Dateien oder als ZIP mit allen Texten
- **Barrierefreiheit:** Hell/Dunkel, Kontrast-Farbschemas, Farbwähler, lesefreundliche Schriften, Rahmen, Zoom 50–300 %, komplette Tastaturbedienung, Screenreader-Ansagen
- **Feedback** per GitHub-Issue, E-Mail oder kopiertem Text – nichts wird automatisch verschickt

## Datenschutz in einem Satz
Alles bleibt auf deinem Rechner (`config.json`, `data/`), bis du selbst etwas veröffentlichst, kürzt oder abschickst. Details: **ℹ️ Über → Datenschutz**.

## Lizenz
- Code: **MIT** (siehe `LICENSE`) – Copyright (c) 2026 [@schelter87](https://github.com/schelter87). Beim Weitergeben oder Forken den Copyright- und Lizenzhinweis mitliefern.
- Dokumentation: **CC BY 4.0** – Namensnennung: schelter87
- Schriften in `static/fonts`: **SIL Open Font License 1.1** (Lizenzdateien mitgeben)
- Alle Hinweise: [`LICENSES.md`](LICENSES.md)

Forks und Weiterentwicklungen sind ausdrücklich erwünscht, siehe `CONTRIBUTING.md`.

---

# repo2social 🚀 English

🌐 **Website:** https://schelter87.github.io/repo2social/en/ · ⬇ **Download:** [latest release](../../releases/latest)

**Share projects, websites, photos and videos on many platforms at once** – with readable screenshots, images with text, short videos for Reels/TikTok/Shorts/Twitch Stories and ready-made post texts. Runs locally on your computer. No tracking. **MIT license**: free to use and fork – please credit [@schelter87](https://github.com/schelter87).

> The full, searchable help (FAQ, documentation, privacy, licenses) is built into the app under **ℹ️ Über / About** – in German, plain German and English. The files are in `static/about/`.

> 🧪 **Try it without installing:** [repo2social Lite](https://schelter87.github.io/repo2social/lite/) runs right in your browser. See [Lite version](#lite-version-right-in-your-browser).

## Lite version: right in your browser

**👉 https://schelter87.github.io/repo2social/lite/**

The Lite version is a single HTML page ([`docs/lite/index.html`](docs/lite/index.html)). It runs entirely in your browser: no installation, no server, no tracking, no cookies. The interface is in German.

- **Can do:** read GitHub projects (`index.html`, `sitemap.xml`, folders) or posts without GitHub, detect German/English, preview websites at desktop, tablet and phone width, take screenshots via your browser's screen sharing, create project cards and images with text, add your own photos and videos with alt text, write texts for 20 platforms, post directly to **Mastodon, Bluesky, Misskey and Lemmy**, open share windows for the others, download everything as a ZIP, and all the display/accessibility settings.
- **Only in the full version:** automatic screenshots with readability check, short videos and stories, direct posting to Threads, Instagram, LinkedIn, TikTok, PeerTube, Pixelfed, Telegram, Discord and X, link shortener, AI texts, saved projects.
- **Credentials** (under „🔑 Konten“) are only sent to the platform itself and are forgotten when you close the tab, unless you tick „merken“ (remember). Direct posting only works if the instance allows requests from other websites (CORS); that's normal for Mastodon, Bluesky and Misskey, but not every Lemmy instance.

## Install and open

You only need **Python** once and – if you want to make videos – **FFmpeg**. After that you start the tool with a double-click.

### 1. Install Python (once)
- **Windows:** On [python.org/downloads](https://www.python.org/downloads/) click the yellow "Download Python" button and open the file. **Important:** in the first window tick **"Add python.exe to PATH"** at the bottom, then "Install Now".
- **macOS:** Download and install from [python.org/downloads](https://www.python.org/downloads/) as well.
- **Linux:** Usually preinstalled. Otherwise e.g. `sudo apt install python3 python3-venv`.

### 2. Install FFmpeg (only for videos, optional)
- **Windows:** Open the command prompt (Windows key, type `cmd`, Enter) and enter `winget install ffmpeg`.
- **macOS:** `brew install ffmpeg` (with [Homebrew](https://brew.sh)).
- **Linux:** `sudo apt install ffmpeg`.

Without FFmpeg, screenshots, images and texts still work – only the video buttons are disabled.

### 3. Download repo2social
1. On the right of this page under **"Releases"** click **repo2social 0.5.0** (or [go there directly](../../releases/latest)).
2. Under "Assets" download **`repo2social-0.5.0.zip`**.
3. **Unzip** it (Windows: right-click → "Extract All…"). You get a folder called `repo2social`.

### 4. Start
- **Windows:** In the `repo2social` folder double-click **`start.bat`**.
- **macOS/Linux:** Open a terminal in the folder and enter `./start.sh` (the first time you may need `chmod +x start.sh` first).

**On the first start** the tool sets itself up (it downloads its components and a browser for screenshots). This takes **1–2 minutes**. Then your browser opens **http://localhost:8787** automatically – that is the interface. If it does not open, type this address into your browser yourself.

From the second start on it takes only a few seconds. Keep the black console window open while you use the tool.

> The tool runs only on your computer. Nobody else can open the interface.

## How to use it – the 7 steps

The interface guides you from top to bottom through seven steps:

1. **What do you want to share?**
   - *GitHub project:* enter a user name or repository link and click **Search**. Use the tabs to choose what to capture (GitHub page, `index.html`, `sitemap.xml`, folder or your own address), then click **📸 Create screenshots**.
   - *Something else (without GitHub):* enter a title, description and optionally a link and hashtags. Optionally add or upload a website. Then click **Next**.
2. **Screenshots are being created** – wait a moment, progress is shown.
3. **Choose images** – select an image with the **round button** in its top-left corner. Green = easy to read on a phone. Click an image to enlarge it. "☆ for graphic" picks the screenshot used in the ready-made graphics.
4. **Your own photos & videos** – drop or choose files, change the order with ↑ ↓, add a short **image description** (alt text).
5. **Studio** (optional) – "Use current selection", write a text per slide, choose a format (e.g. 9:16 for Reels/TikTok/Twitch Stories), then **Create images with text** or **Create short video**.
6. **Link & texts** – check the short link, choose a language, adjust the text for each platform. The counter shows whether a text is too long.
7. **Publish & download** – tick the platforms, do a **test run** first, then **🚀 Publish now**. For platforms without an API (Twitch, Xing …) you get a **package** to download. **⬇ Download everything as ZIP** saves it all.

**In the top bar** (the interface is in German):
- **⚙️ Anzeige** (Display) – light/dark, colours, font, borders, zoom (accessibility)
- **🔑 Konten** (Accounts) – credentials for the platforms
- **ℹ️ Über** (About) – full help with search, FAQ and privacy, also in English
- **💬 Feedback** – report bugs or ideas
- **🗂 Projekte** (Projects) – open or delete earlier projects

**Without a mouse:** `Tab` moves from button to button, `Enter` presses, `Esc` closes dialogs. `Alt` + `Shift` + `A` opens the display settings.

## Connect your accounts

Under **🔑 Konten** (Accounts) every platform has its own section with an explanation for each field and a **"Verbindung testen"** (test connection) button. The quickest are:
- **Mastodon:** instance address + token (Mastodon → Preferences → Development → New application)
- **Bluesky:** handle + **app password** (Bluesky → Settings → Privacy and security → App passwords) – not your normal password!

Your credentials are stored only on your computer in the file `config.json`. Never share this file.

## Stop, update, troubleshoot

- **Stop:** close the black console window (or press `Ctrl` + `C` in it).
- **New version:** download and unzip the new ZIP. To keep your settings, copy `config.json` and the `data` folder from the old folder into the new one.
- **"Python was not found" (Windows):** reinstall Python and tick **"Add python.exe to PATH"**.
- **Windows shows "Windows protected your PC":** click "More info" → "Run anyway". This appears for scripts downloaded from the internet.
- **Browser does not open:** type http://localhost:8787 into your browser.
- **Set up from scratch:** delete the `.venv` folder inside the `repo2social` folder and start again.
- More help: in the app under **ℹ️ Über → Documentation → Troubleshooting**, or ask via **💬 Feedback**.

## Features

- **Sources:** GitHub repositories (repo page, `index.html`, `sitemap.xml`, folders) or **without GitHub**: your own photos, videos, any web address, your own website as ZIP, files or folder
- **Screenshots** at desktop, tablet and phone size, in German and English, with **readability and contrast checks**
- **Ready-made graphics** in 4:5, 9:16 and 16:9
- **Studio:** put text on images, create **short videos** in 9:16/4:5/1:1/16:9 with music, zoom and a closing card
- **Automatic posting:** Mastodon, Bluesky, Lemmy, PeerTube (video), Pixelfed, Misskey, Threads, Instagram, LinkedIn, TikTok (as a draft in the app), Telegram, Discord, X (with reservations, paid)
- **Manual upload** with a ready package: Twitch Story, Xing, YouTube Shorts, TikTok, LinkedIn, Facebook, Reddit, WhatsApp, Pinterest
- **Download** single files or a ZIP with all texts
- **Accessibility:** light/dark mode, high-contrast colour schemes, colour picker, reader-friendly fonts, borders, zoom 50–300 %, full keyboard control, screen reader announcements
- **Feedback** via GitHub issue, email or copied text – nothing is sent automatically

## Privacy in one sentence
Everything stays on your computer (`config.json`, `data/`) until you publish, shorten a link or send something yourself. Details: **ℹ️ About → Privacy**.

## License
- Code: **MIT** (see `LICENSE`) – Copyright (c) 2026 [@schelter87](https://github.com/schelter87). Keep the copyright and license notice when you share or fork it.
- Documentation: **CC BY 4.0** – attribution: schelter87
- Fonts in `static/fonts`: **SIL Open Font License 1.1** (include the license files)
- All notes: [`LICENSES.md`](LICENSES.md)

Forks and further development are explicitly welcome, see `CONTRIBUTING.md`.
