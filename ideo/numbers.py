import re
from dataclasses import dataclass

from num2words import num2words

from ideo import align

COVERED = ("fr", "en", "es", "de", "it", "pt", "nl", "pl")
YEAR_FORM = ("en", "de", "nl")
YEAR_MIN, YEAR_MAX = 1100, 2099
LIMIT = 10 ** 12
PERCENT = {"fr": "pour cent", "en": "percent", "es": "por ciento", "de": "Prozent", "it": "per cento", "pt": "por cento",
           "nl": "procent", "pl": "procent"}
FR_YEAR_CONTEXT = frozenset({"en", "depuis", "des", "dès", "vers", "avant", "apres", "après", "puis", "entre", "an", "annee",
                             "année", "jusqu'en"})
CURRENCY = {
    "fr": {"€": ("euro", "euros"), "$": ("dollar", "dollars")},
    "en": {"€": ("euro", "euros"), "$": ("dollar", "dollars")},
}
UNITS = {
    "fr": {"cm": ("centimètre", "centimètres"), "mm": ("millimètre", "millimètres"), "km": ("kilomètre", "kilomètres"),
           "kg": ("kilogramme", "kilogrammes"), "Md$": ("milliard de dollars", "milliards de dollars"),
           "M$": ("million de dollars", "millions de dollars"), "Md€": ("milliard d'euros", "milliards d'euros"),
           "M€": ("million d'euros", "millions d'euros"), "km/h": ("kilomètre par heure", "kilomètres par heure"),
           "°C": ("degré Celsius", "degrés Celsius")},
    "en": {"cm": ("centimeter", "centimeters"), "mm": ("millimeter", "millimeters"), "km": ("kilometer", "kilometers"),
           "kg": ("kilogram", "kilograms"), "km/h": ("kilometer per hour", "kilometers per hour"),
           "°C": ("degree Celsius", "degrees Celsius")},
}
FR_ORDINAL = re.compile(r"^(er|re|ère|e|ème|nd|nde|d)$")
EN_ORDINAL = re.compile(r"^(st|nd|rd|th)$")
TOKEN = re.compile(r"^(?P<pre>[«\u00a0\"“(\[‘']*)(?P<num>\d[\d.,]*\d|\d)(?P<suf>[%€$]?)(?P<ord>[a-zèé]{1,3})?(?P<post>[^\w%€$]*)$")
GROUP = re.compile(r"^(?P<num>\d{3}(?:,\d+)?)(?P<suf>[%€$]?)(?P<post>[^\w%€$]*)$")
CURRENCY_WORDS = {"euros": "€", "euro": "€", "dollars": "$", "dollar": "$"}
TWO_DECIMALS = re.compile(r",\d{2}$")
PRICE_NEXT = frozenset({"chez", "contre", "à", "au", "aux", "et", "ou", "puis", "dans", "sur", "avec", "sans", "en", "le", "la", "les", "un", "une", "soit"})
SENTENCE_END = (".", "!", "?", "…")
CENTS = {"en": ("cent", "cents")}
AND = {"en": "and"}
HEAD = re.compile(r"^\d{1,3}$")


@dataclass
class Normalized:
    text: str
    units: list | None


def _spell(value, lang: str, **kw) -> str | None:
    try:
        words = num2words(value, lang=lang, **kw)
    except (NotImplementedError, OverflowError, ValueError, KeyError):
        return None
    return " ".join(words.replace(",", " ").split()) if words else None


def parse(raw: str, lang: str):
    if re.fullmatch(r"\d+", raw):
        if len(raw) > 1 and raw.startswith("0") or int(raw) >= LIMIT:
            return None
        return int(raw)
    if lang == "en":
        if re.fullmatch(r"\d{1,3}(,\d{3})+", raw):
            return int(raw.replace(",", ""))
        if re.fullmatch(r"\d+\.\d+", raw):
            return float(raw)
        return None
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", raw):
        return int(raw.replace(".", ""))
    if re.fullmatch(r"\d+[,.]\d+", raw):
        return float(raw.replace(",", "."))
    return None


def cardinal(value, lang: str, year: bool = False, context: str = "") -> str | None:
    if isinstance(value, float):
        return _spell(value, lang)
    if year and lang in YEAR_FORM and YEAR_MIN <= value <= YEAR_MAX:
        words = _spell(value, lang, to="year")
        if words:
            return words
    words = _spell(value, lang)
    if words and lang == "fr" and YEAR_MIN <= value <= YEAR_MAX and context in FR_YEAR_CONTEXT:
        words = re.sub(r"\bcents$", "cent", words)
        words = re.sub(r"\bvingts$", "vingt", words)
    return words


def ordinal(value: int, suffix: str, lang: str, feminine: bool = False) -> str | None:
    if lang == "fr" and FR_ORDINAL.match(suffix):
        if value == 1:
            return "première" if feminine or suffix in ("re", "ère") else "premier"
        if value == 2 and suffix in ("nd", "nde", "d"):
            return "seconde" if suffix == "nde" else "second"
        if suffix in ("er", "re", "ère", "nd", "nde", "d"):
            return None
        return _spell(value, "fr", to="ordinal")
    if lang == "en" and EN_ORDINAL.match(suffix):
        return _spell(value, "en", to="ordinal")
    return None


def _decorate(words: list[str], pre: str, post: str) -> list[str]:
    words = list(words)
    words[0] = pre + words[0]
    words[-1] = words[-1] + post
    return words


def _unit_key(token: str) -> tuple[str, str] | None:
    match = re.match(r"^(?P<unit>.*?)(?P<post>[.,;:!?…»”\")\]]*)$", token)
    return (match.group("unit"), match.group("post")) if match else None


def _amount(value: float, raw: str, suf: str, lang: str) -> list[str] | None:
    names = CURRENCY.get(lang, {}).get(suf)
    fraction = re.split(r"[.,]", raw)[-1]
    if not names or not fraction.isdigit():
        return None
    whole = int(value)
    cents = int((fraction + "0")[:2])
    spoken = _spell(whole, lang)
    if not spoken:
        return None
    words = spoken.split() + (names[0] if whole in (0, 1) else names[1]).split()
    if cents:
        said = _spell(cents, lang)
        if not said:
            return None
        words += AND.get(lang, "").split() + said.split()
        if lang in CENTS:
            words += CENTS[lang][0 if cents == 1 else 1].split()
    return words


def _convert(words: list[str], i: int, lang: str, amounts_only: bool = False, implied: str | None = None) -> tuple[list[str], int] | None:
    token = words[i]
    consumed = 1
    match = TOKEN.match(token)
    if match is None:
        return None
    pre, raw, suf, ending, post = (match.group(k) for k in ("pre", "num", "suf", "ord", "post"))
    if HEAD.match(raw) and not suf and not ending and not post and not pre:
        j = i + 1
        groups = []
        while j < len(words) and GROUP.match(words[j]):
            groups.append(GROUP.match(words[j]))
            j += 1
            if groups[-1].group("post"):
                break
        if groups and all(not g.group("post") and not g.group("suf") and "," not in g.group("num") for g in groups[:-1]):
            raw = raw + "".join(g.group("num") for g in groups)
            suf = groups[-1].group("suf")
            post = groups[-1].group("post")
            consumed = 1 + len(groups)
    value = parse(raw, lang)
    if value is None:
        return None
    previous = re.sub(r"[^\w']", "", words[i - 1].lower()) if i else ""
    if ending:
        if suf or not isinstance(value, int) or consumed > 1:
            return None
        spoken = ordinal(value, ending, lang)
        return (_decorate(spoken.split(), pre, post), 1) if spoken else None
    nxt = words[i + consumed] if i + consumed < len(words) else None
    key = _unit_key(nxt) if nxt else None
    if isinstance(value, float) and not suf and not ending and not post and key and key[0].lower() in CURRENCY_WORDS:
        spoken_amount = _amount(value, raw, CURRENCY_WORDS[key[0].lower()], lang)
        if spoken_amount:
            return _decorate(spoken_amount, pre, key[1]), consumed + 1
    if suf in ("€", "$") and isinstance(value, float):
        spoken_amount = _amount(value, raw, suf, lang)
        if spoken_amount:
            return _decorate(spoken_amount, pre, post), consumed
    after = re.sub(r"[^\w]", "", nxt.lower()) if nxt else ""
    priced = post or not after or after in PRICE_NEXT
    if implied and isinstance(value, float) and not suf and TWO_DECIMALS.search(raw) and priced:
        spoken_amount = _amount(value, raw, implied, lang)
        if spoken_amount:
            return _decorate(spoken_amount, pre, post), consumed
    if amounts_only:
        if suf == "%" and lang in PERCENT and not ending:
            return _decorate([raw] + PERCENT[lang].split(), pre, post), consumed
        return None
    year = len(raw) == 4 and consumed == 1 and isinstance(value, int)
    spoken = cardinal(value, lang, year=year, context=previous)
    if not spoken:
        return None
    result = spoken.split()
    if suf == "%":
        phrase = PERCENT.get(lang)
        if not phrase:
            return None
        return _decorate(result + phrase.split(), pre, post), consumed
    if suf in ("€", "$"):
        names = CURRENCY.get(lang, {}).get(suf)
        if not names:
            return None
        unit = names[0] if value == 1 else names[1]
        return _decorate(result + unit.split(), pre, post), consumed
    table = UNITS.get(lang, {})
    if key and key[0] in table and not post:
        singular, plural = table[key[0]]
        unit = singular if value == 1 else plural
        return _decorate(result + unit.split(), pre, key[1]), consumed + 1
    return _decorate(result, pre, post), consumed


def _bare_word(word: str) -> str:
    return re.sub(r"[^\w]", "", re.sub(r"^[dl][\'’]", "", word.lower()))


def _implied_currency(words: list[str]) -> list[str | None]:
    out: list[str | None] = []
    sentence: list[str] = []
    for word in words + [""]:
        sentence.append(word)
        if not word or word.rstrip("»”\"')]").endswith(SENTENCE_END):
            found = next((CURRENCY_WORDS[_bare_word(w)] for w in sentence if _bare_word(w) in CURRENCY_WORDS), None)
            out.extend([found] * len(sentence))
            sentence = []
    return out[:len(words)]


def normalize(text: str, lang: str, amounts_only: bool = False) -> Normalized:
    if lang not in COVERED or not re.search(r"\d", text):
        return Normalized(text, None)
    words = align.script_words(text)
    implied_at = _implied_currency(words)
    units: list = []
    spoken: list[str] = []
    changed = False
    i = 0
    while i < len(words):
        converted = _convert(words, i, lang, amounts_only, implied_at[i])
        if converted:
            said, used = converted
            units.append({"orig": used, "said": len(said), "numeric": True})
            spoken.extend(said)
            changed = True
            i += used
        else:
            units.append({"orig": 1, "said": 1, "numeric": False})
            spoken.append(words[i])
            i += 1
    if not changed:
        return Normalized(text, None)
    return Normalized(" ".join(spoken).replace(align.NBSP, " "), units)


def plain_words(spoken: str, units: list | None) -> str:
    if not units:
        return spoken
    words = spoken.split()
    out, k = [], 0
    for unit in units:
        chunk = words[k:k + unit["said"]]
        k += unit["said"]
        if not unit["numeric"]:
            out.extend(chunk)
    return " ".join(out)
