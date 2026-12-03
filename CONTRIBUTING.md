# Mitmachen & Forken

**Kurz:** repo2social steht unter der **MIT-Lizenz**. Du darfst es forken, verändern, umbenennen, verkaufen und weitergeben, ohne vorher zu fragen. Einzige Bedingung: Der Hinweis **„Copyright (c) 2026 schelter87“** und der Lizenztext aus `LICENSE` bleiben in deiner Kopie erhalten. Schön ist außerdem ein kurzer Hinweis im README deines Forks, z. B. „Basiert auf repo2social von @schelter87“.

Wenn du Änderungen zurückgeben möchtest, freuen wir uns über Pull Requests. Ein paar Wünsche dafür:

- **Barrierefreiheit zuerst:** Jedes neue Bedienelement muss mit der Tastatur erreichbar und beschriftet sein (Label oder `aria-label`). Farben laufen über die CSS-Variablen in `static/style.css`.
- **Lokal & privat:** Kein Tracking, keine externen Schriften oder CDNs, keine Daten an Dritte ohne ausdrückliche Aktion der Nutzerin oder des Nutzers.
- **Neue Plattform:** eine Klasse in `platforms/` (von `Platform` erben, `publish()` umsetzen), in `platforms/__init__.py` eintragen, Felder in `core/config.py` ergänzen, Hilfe in `static/about/*.md` aktualisieren. Gibt es keine Schnittstelle, reicht ein Eintrag in `MANUAL` in `platforms/more.py`.
- **Texte:** Deutsch, einfache Sprache und Englisch in `static/about/` aktuell halten.

## Wenn du einen Fork betreibst
- Trage in der App unter 🔑 Konten → *Feedback-Kanal* dein eigenes Repo ein, oder setze die Umgebungsvariable `R2S_ORIGINAL_REPO=deinname/deinrepo`.
- Die Schriften in `static/fonts` stehen unter der SIL Open Font License: Gib die `LICENSE-*.txt` mit, wenn du die Schriftdateien weitergibst.
