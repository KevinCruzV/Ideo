import re
import unicodedata
from datetime import date
from pathlib import Path

from ideo import common

TYPES = ("couverture", "bandeau", "texte", "chronologie", "portrait", "citation", "document", "chiffre", "fin")
FIRST = ("couverture", "bandeau")
WITH_PHOTO = ("couverture", "bandeau", "portrait", "document")
MIN_PAGES = 2
MAX_PAGES = 10
TITLE_MAX = 90
RUBRIQUE_MAX = 16
TEXT_WORDS = 60
DATE_WORDS = 25
QUOTE_WORDS = 40
VALUE_MAX = 12
MIN_SOURCES = 2


def _words(text) -> int:
    return len(str(text or "").split())


def _fail(n: int, message: str) -> None:
    raise common.IdeoError(f"carrousel.json, page {n} : {message}")


def _check_page(n: int, page: dict, folder: Path) -> None:
    kind = page.get("type")
    if kind not in TYPES:
        _fail(n, f"type « {kind} » inconnu (types possibles : {', '.join(TYPES)})")
    if len(str(page.get("rubrique") or "")) > RUBRIQUE_MAX:
        _fail(n, f"rubrique de plus de {RUBRIQUE_MAX} caractères")
    if kind in FIRST:
        title = str(page.get("titre") or "").strip()
        if not title:
            _fail(n, "titre manquant")
        if len(title) > TITLE_MAX:
            _fail(n, f"titre de plus de {TITLE_MAX} caractères ({len(title)})")
    if kind == "texte":
        if not str(page.get("texte") or "").strip():
            _fail(n, "texte manquant")
        if _words(page.get("texte")) > TEXT_WORDS:
            _fail(n, f"texte de plus de {TEXT_WORDS} mots ({_words(page.get('texte'))})")
    if kind == "chronologie":
        dates = page.get("dates") or []
        if not 2 <= len(dates) <= 5:
            _fail(n, f"une chronologie a 2 à 5 dates ({len(dates)})")
        for item in dates:
            if not str(item.get("date") or "").strip() or not str(item.get("texte") or "").strip():
                _fail(n, "chaque date a une « date » et un « texte »")
            if _words(item.get("texte")) > DATE_WORDS:
                _fail(n, f"texte de date de plus de {DATE_WORDS} mots")
    if kind == "portrait" and not str(page.get("nom") or "").strip():
        _fail(n, "nom manquant")
    if kind == "citation":
        if not str(page.get("texte") or "").strip() or not str(page.get("auteur") or "").strip():
            _fail(n, "une citation a un « texte » et un « auteur »")
        if _words(page.get("texte")) > QUOTE_WORDS:
            _fail(n, f"citation de plus de {QUOTE_WORDS} mots")
    if kind == "chiffre":
        value = str(page.get("valeur") or "").strip()
        if not value or not str(page.get("texte") or "").strip():
            _fail(n, "un chiffre a une « valeur » et un « texte »")
        if len(value) > VALUE_MAX:
            _fail(n, f"valeur de plus de {VALUE_MAX} caractères")
    if kind == "fin" and len(page.get("sources") or []) < MIN_SOURCES:
        _fail(n, "il faut au moins deux sources")
    photo = page.get("photo")
    if kind in WITH_PHOTO and not photo:
        _fail(n, "photo manquante")
    if photo and not (folder / photo).is_file():
        _fail(n, f"photo introuvable : {photo}")


def load(folder: Path) -> dict:
    folder = Path(folder)
    path = folder / "carrousel.json"
    if not path.is_file():
        raise common.IdeoError(f"carrousel.json introuvable dans {folder}")
    try:
        data = common.load_json(path)
    except ValueError as err:
        raise common.IdeoError(f"carrousel.json illisible ({err})")
    if not str(data.get("titre") or "").strip():
        raise common.IdeoError("carrousel.json : titre manquant")
    pages = data.get("pages") or []
    if not MIN_PAGES <= len(pages) <= MAX_PAGES:
        raise common.IdeoError(f"un carrousel a 2 à 10 pages ({len(pages)})")
    if pages[0].get("type") not in FIRST:
        _fail(1, "la première page est une couverture ou un bandeau")
    if pages[-1].get("type") != "fin":
        _fail(len(pages), "la dernière page est la page « fin »")
    for n, page in enumerate(pages, start=1):
        _check_page(n, page, folder)
    return data


def output_name(titre: str) -> str:
    plain = unicodedata.normalize("NFKD", titre).encode("ascii", "ignore").decode("ascii")
    words = re.findall(r"[A-Za-z0-9]+", plain)
    return "-".join(words + ["carrousel"])


def _french_date(value: str) -> str:
    try:
        return date.fromisoformat(str(value)).strftime("%d/%m/%Y")
    except ValueError:
        return str(value)


def legende(data: dict) -> str:
    sources = data["pages"][-1].get("sources") or []
    lines = [str(data.get("legende") or "").strip(), "", "Sources :"]
    lines += [f"- {s.get('media')} ({_french_date(s.get('date'))})" for s in sources]
    tags = " ".join(f"#{t.lstrip('#')}" for t in data.get("hashtags") or [])
    if tags:
        lines += ["", tags]
    return "\n".join(lines) + "\n"


def page_props(data: dict, folder: Path) -> list[dict]:
    pages = data["pages"]
    return [dict(page, index=n, total=len(pages)) for n, page in enumerate(pages, start=1)]
