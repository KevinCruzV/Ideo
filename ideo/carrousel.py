import math
import re
import shutil
import unicodedata
from datetime import date
from pathlib import Path

from ideo import common, render as remotion

TYPES = ("couverture", "bandeau", "texte", "chronologie", "portrait", "citation", "document", "chiffre", "fin")
FIRST = ("couverture", "bandeau")
WITH_PHOTO = ("couverture", "bandeau", "portrait", "document")
MIN_PAGES = 2
MAX_PAGES = 10
TITLE_MAX = 90
RUBRIQUE_MAX = 24
TEXT_WORDS = 60
DATE_WORDS = 25
QUOTE_WORDS = 40
VALUE_MAX = 12
MIN_SOURCES = 2
MAX_SOURCES = 5
CHRONO_WORDS = 50
CAPTION_WORDS = 25
ROLE_WORDS = 20
CONTEXT_WORDS = 15
FIGURE_WORDS = 30
ANNONCE_WORDS = 20
PHOTO_NAME = re.compile(r"^[\w-]+(/[\w-]+)*\.(jpe?g|png|webp)$", re.IGNORECASE | re.ASCII)
TEXT_W = 1080 - 2 * 96
TITLE_FIT = {"couverture": (TEXT_W * 0.92, 3, 48, False), "bandeau": ((TEXT_W - 40) * 0.82, 4, 44, True)}
PAD_EM = 0.6


def _char_em(c: str) -> float:
    if c in " \u00a0":
        return 0.26
    if c in "iljfrt.,:;!'\u2019|()":
        return 0.34
    if c in "mwMW":
        return 0.86
    if c.isascii() and (c.isupper() or c.isdigit()):
        return 0.66
    if c in "«»?%&@#":
        return 0.62
    return 0.56


def _width(text: str, size: float) -> float:
    return sum(_char_em(c) for c in text) * size


def _glue(text: str) -> str:
    text = re.sub(r"\s+([:;!?»%])", "\u00a0\\1", text)
    return re.sub(r"«\s+", "«\u00a0", text)


def title_fits(title: str, kind: str) -> bool:
    max_width, max_lines, size, upper = TITLE_FIT[kind]
    text = _glue((title.upper() if upper else title).strip())
    room = max_width - PAD_EM * size
    lines, current = 0, ""
    for word in text.split(" "):
        if not word:
            continue
        candidate = f"{current} {word}" if current else word
        if _width(candidate, size) <= room:
            current = candidate
            continue
        if current:
            lines += 1
        current = word
        if _width(word, size) > room:
            return False
    lines += 1 if current else 0
    return lines <= max_lines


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
        if not title_fits(title, kind):
            _fail(n, "titre trop long pour tenir sur la page, raccourcis-le")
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
        if sum(_words(item.get("texte")) for item in dates) > CHRONO_WORDS:
            _fail(n, f"chronologie de plus de {CHRONO_WORDS} mots en tout")
    if kind == "portrait" and not str(page.get("nom") or "").strip():
        _fail(n, "nom manquant")
    for field, limit in (("legende", CAPTION_WORDS), ("role", ROLE_WORDS), ("contexte", CONTEXT_WORDS)):
        if _words(page.get(field)) > limit:
            _fail(n, f"{field} de plus de {limit} mots")
    if kind == "chiffre" and _words(page.get("texte")) > FIGURE_WORDS:
        _fail(n, f"texte de plus de {FIGURE_WORDS} mots")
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
    if kind == "fin" and len(page.get("sources") or []) > MAX_SOURCES:
        _fail(n, f"{MAX_SOURCES} sources au plus")
    if kind == "fin" and _words(page.get("annonce")) > ANNONCE_WORDS:
        _fail(n, f"annonce de plus de {ANNONCE_WORDS} mots")
    photo = page.get("photo")
    if kind in WITH_PHOTO and not photo:
        _fail(n, "photo manquante")
    if photo and not PHOTO_NAME.match(str(photo)):
        _fail(n, f"nom de photo refusé : {photo} (lettres sans accent, chiffres, - et _, dans le dossier, en .jpg, .png ou .webp)")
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


def _stamp(page: dict, folder: Path) -> dict:
    photo = page.get("photo")
    return {"stamp": (folder / photo).stat().st_mtime_ns} if photo else {}


def page_props(data: dict, folder: Path) -> list[dict]:
    pages = data["pages"]
    return [dict(page, index=n, total=len(pages), **_stamp(page, folder)) for n, page in enumerate(pages, start=1)]


def resolve(arg: str) -> Path:
    for path in (Path(arg).expanduser(), common.JOBS / arg):
        if (path / "carrousel.json").is_file():
            return path.resolve()
    raise common.IdeoError(f"carrousel introuvable : {arg} (ni dossier, ni jobs/{arg} avec un carrousel.json)")


SHEET_COLUMNS = 5
SHEET_TILE = "432:540"


def _pnpm() -> str:
    return remotion._pnpm()


def _ffmpeg() -> str:
    path = shutil.which("ffmpeg")
    if not path:
        raise common.IdeoError("ffmpeg est introuvable : installez-le (brew install ffmpeg).")
    return path


def _fresh(png: Path, saved: Path, props: dict, since: float) -> bool:
    return png.exists() and saved.exists() and common.load_json(saved) == props and png.stat().st_mtime >= since


def render(folder: Path) -> list[Path]:
    folder = Path(folder)
    data = load(folder)
    out = folder / "rendu"
    out.mkdir(parents=True, exist_ok=True)
    props = page_props(data, folder)
    since = remotion._render_src_version()
    todo = [p for p in props if not _fresh(out / f"page-{p['index']:02d}.png", out / f"page-{p['index']:02d}.json", p, since)]
    for old in out.glob("page-*.*"):
        number = re.match(r"page-(\d+)\.", old.name)
        if number and int(number.group(1)) > len(props):
            old.unlink()
    log = folder / "logs" / "carrousel.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    if todo:
        pages_json = out / "pages.json"
        common.save_json(pages_json, todo)
        for p in todo:
            (out / f"page-{p['index']:02d}.json").unlink(missing_ok=True)
        common.run([_pnpm(), "--dir", str(remotion.REPO / "render"), "exec", "node", "scripts/carrousel.mjs",
                    str(pages_json.resolve()), str(out.resolve()), "--public", str(folder.resolve())], log)
        for p in todo:
            png = out / f"page-{p['index']:02d}.png"
            if not png.exists():
                raise common.IdeoError(f"la page {p['index']} n'a pas été produite : voir {log}")
            common.save_json(out / f"page-{p['index']:02d}.json", p)
    pages = [out / f"page-{p['index']:02d}.png" for p in props]
    rows = math.ceil(len(pages) / SHEET_COLUMNS)
    sheet = out / "planche.png"
    sheet.unlink(missing_ok=True)
    common.run([_ffmpeg(), "-y", "-loglevel", "error", "-i", str(out / "page-%02d.png"),
                "-vf", f"scale={SHEET_TILE},tile={SHEET_COLUMNS}x{rows}:padding=12:color=0x0d0f12", "-frames:v", "1", str(sheet)], log)
    return pages


def run(folder: Path) -> tuple[Path, str]:
    folder = Path(folder)
    pages = render(folder)
    data = load(folder)
    caption = folder / "rendu" / "legende.txt"
    caption.write_text(legende(data), encoding="utf-8")
    dest = common.ROOT / "sorties-video" / output_name(data["titre"])
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("page-*.png"):
        old.unlink()
    for item in pages + [folder / "rendu" / "planche.png", caption]:
        shutil.copy2(item, dest / item.name)
    return dest, f"{len(pages)} pages"
