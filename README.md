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
