"""Einfache, abhängigkeitsfreie Spracherkennung über häufige Funktionswörter.
Reicht völlig, um Deutsch / Englisch (und ein paar weitere) sicher zu unterscheiden."""
from __future__ import annotations

import re
from html.parser import HTMLParser

STOP = {
    "de": "der die das und ist nicht ein eine einen zu mit auf für von den dem sich auch es wir ihr sie "
          "werden wird wie oder aber wenn noch nach bei aus über alle hier mehr jetzt kann können dein deine "
          "unser unsere ihre sind war haben hat diese dieser dieses nur schon sehr mehr zum zur im ins vom".split(),
    "en": "the and is not a an to with on for of in it we you they be will how or but if still after at from "
          "about all here more now can your our their are was have has this these that only already very "
          "into by what which get just".split(),
    "fr": "le la les et est pas un une des du avec pour sur dans nous vous ils qui que mais ou plus tout".split(),
    "es": "el la los las y es no un una con para por en del que pero o más todo nuestro su sus como".split(),
    "nl": "de het een en is niet met op voor van in wij jij zij maar of ook nog meer alle hier ons onze".split(),
    "it": "il lo la gli le e è non un una con per su di che ma o più tutto nostro come".split(),
}
NAMES = {"de": "Deutsch", "en": "Englisch", "fr": "Französisch", "es": "Spanisch", "nl": "Niederländisch", "it": "Italienisch"}


class _Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts, self.skip, self.lang, self.title = [], 0, None, ""
        self._in_title = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "html" and a.get("lang"):
            self.lang = a["lang"].lower()
        if tag in ("script", "style", "noscript", "code", "pre", "svg"):
            self.skip += 1
        if tag == "title":
            self._in_title = True

    def handle_endtag(self, tag):
        if tag in ("script", "style", "noscript", "code", "pre", "svg") and self.skip:
            self.skip -= 1
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title += data.strip()
        if not self.skip:
            self.parts.append(data)


def html_text(html: str) -> tuple[str, str | None, str]:
    p = _Text()
    try:
        p.feed(html)
    except Exception:
        pass
    return " ".join(p.parts), p.lang, p.title


def detect(text: str) -> dict:
    words = re.findall(r"[a-zäöüßéèàáíóúñ]+", text.lower())
    total = max(len(words), 1)
    scores = {l: sum(1 for w in words if w in set(s)) / total for l, s in STOP.items()}
    ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
    best, best_s = ranked[0]
    second, second_s = ranked[1]
    if best_s < 0.02 or len(words) < 8:
        return {"lang": None, "label": "unklar (zu wenig Text)", "mixed": [], "scores": scores, "words": len(words)}
    mixed = [best]
    if second_s > 0.35 * best_s and second_s > 0.03:
        mixed.append(second)
    label = " + ".join(NAMES.get(l, l) for l in mixed)
    return {"lang": best, "label": label, "mixed": mixed, "scores": scores, "words": len(words)}


def detect_html(html: str) -> dict:
    text, declared, title = html_text(html)
    res = detect(text)
    res["declared"] = declared
    res["title"] = title
    if res["lang"] is None and declared:
        code = declared.split("-")[0]
        res.update(lang=code, label=NAMES.get(code, code) + " (laut <html lang>)", mixed=[code])
    return res
