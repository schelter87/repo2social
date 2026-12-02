# repo2social 🚀

**Projekte, Webseiten, Fotos und Videos auf vielen Plattformen gleichzeitig teilen** – mit lesbaren Screenshots, Bildern mit Text, Kurzvideos für Reels/TikTok/Shorts/Twitch-Storys und fertigen Texten. Läuft lokal auf deinem Rechner. Kein Tracking. **MIT-0**: frei nutzbar und forkbar, auch ohne Namensnennung.

> Die vollständige, durchsuchbare Hilfe (FAQ, Dokumentation, Datenschutz, Lizenzen) steckt in der App unter **ℹ️ Über**: auf Deutsch, in einfacher Sprache und auf Englisch. Die Dateien liegen in `static/about/`.

## Start

1. **Python 3.10+** installieren ([python.org](https://www.python.org/downloads/)). Für Videos zusätzlich **FFmpeg** (`winget install ffmpeg`, `brew install ffmpeg` oder Paketverwaltung).
2. **Windows:** Doppelklick auf `start.bat` · **macOS/Linux:** `./start.sh`
3. Der Browser öffnet `http://localhost:8787`.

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
- Code: **MIT-0** (siehe `LICENSE`) – keine Namensnennung nötig
- Dokumentation: **CC0 1.0**
- Schriften in `static/fonts`: **SIL Open Font License 1.1** (Lizenzdateien mitgeben)

Forks und Weiterentwicklungen sind ausdrücklich erwünscht, siehe `CONTRIBUTING.md`.

---

# repo2social 🚀 (English)

**Share projects, websites, photos and videos on many platforms at once** – with readable screenshots, images with text, short videos for Reels/TikTok/Shorts/Twitch Stories and ready-made post texts. Runs locally on your computer. No tracking. **MIT-0**: free to use and fork, no attribution required.

> The full, searchable help (FAQ, documentation, privacy, licenses) is built into the app under **ℹ️ Über / About** – in German, plain German and English. The files are in `static/about/`.

## Getting started

1. Install **Python 3.10+** ([python.org](https://www.python.org/downloads/); on Windows tick "Add Python to PATH"). For videos also install **FFmpeg** (`winget install ffmpeg`, `brew install ffmpeg` or your package manager).
2. **Windows:** double-click `start.bat` · **macOS/Linux:** `./start.sh`
3. Your browser opens `http://localhost:8787`.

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
- Code: **MIT-0** (see `LICENSE`) – no attribution required
- Documentation: **CC0 1.0**
- Fonts in `static/fonts`: **SIL Open Font License 1.1** (include the license files)

Forks and further development are explicitly welcome, see `CONTRIBUTING.md`.
