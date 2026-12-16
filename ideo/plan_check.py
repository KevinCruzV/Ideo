import math
import re
from pathlib import Path

from ideo import archive, config, illustration, openverse, photo, scene_schema, speed, voice
from ideo.common import fmt_ts, load_json, parse_ts
from ideo.sponsor import read_json, sponsor_ranges
from ideo.textmatch import SPLIT, anchor_text, closest_passage, copied_tokens, find_span, normalize, source_grams

SCENE_TYPES = frozenset({
    "key-title", "person-card", "fact-chips", "stack-list", "counter", "timeline",
    "icon-grid", "stamp", "quote", "object-state", "shape-diagram", "mascot", "map", "body", "artwork", "image", "archive", "board", "illustration", "document",
})
MAX_PARTS = 8
MAX_SCENES = 80
MIN_SECONDS = 65
MAX_SECONDS = 300
OUTRO_SECONDS = 2.7
QUOTE_WINDOW = 90.0
QUOTE_MAX_SECONDS = 15.0
EM_DASH = chr(0x2014)
CHANNEL_MIN_CHARS = 6
CHANNEL_MAX_SPOKEN = 3
RATES = {"fr": 2.6, "en": 2.8}
TRIM = 0.06
GAP_HOOK = 0.60 + TRIM
GAP_SCENE = 0.30 + TRIM
GAP_TENSION = 0.10 + TRIM
GAP_BREAK = 0.90 + TRIM
GAP_SUSPENSE = 2.0 + TRIM
MAX_SUSPENSE = 2
COPY_GRAM = 5
COPY_RUN = 10
COPY_SHARE = 0.20


def pause_seconds(scenes: list) -> float:
    def broken(scene) -> bool:
        return isinstance(scene, dict) and scene.get("break") is True

    def held(scene) -> bool:
        return isinstance(scene, dict) and scene.get("suspense") is True

    total = GAP_BREAK if broken(scenes[0]) else GAP_HOOK
    def tense(scene) -> bool:
        return isinstance(scene, dict) and scene.get("tension") is True

    total += sum(GAP_SUSPENSE if held(s) else GAP_BREAK if broken(s) else GAP_TENSION if tense(s) else GAP_SCENE for s in scenes[1:])
    return total + GAP_SCENE


def estimate_seconds(text: str, lang: str) -> float:
    return len(text.split()) / speed.rate(lang)


def _strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for v in value.values():
            yield from _strings(v)
    elif isinstance(value, list):
        for v in value:
            yield from _strings(v)


def _ts(value, where: str, field: str, errors: list[str]):
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where} : « {field} » doit être un minutage texte « mm:ss » ou « h:mm:ss », par exemple « 12:30 ».")
        return None
    try:
        return parse_ts(value)
    except ValueError:
        errors.append(f"{where} : minutage invalide « {value} » dans « {field} ». Écris « mm:ss » ou « h:mm:ss », par exemple « 12:30 ».")
        return None


def _text_field(obj: dict, key: str, where: str, errors: list[str]) -> str | None:
    value = obj.get(key)
    if not isinstance(value, str) or not value.strip():
        errors.append(f"{where} : « {key} » est manquant ou vide. Écris le texte de « {key} » en une chaîne non vide.")
        return None
    return value


def _check_tag(obj: dict, key: str, where: str, errors: list[str]) -> None:
    if key in obj and obj[key] not in config.TAGS:
        errors.append(f"{where} : « {key} » vaut {obj[key]!r}. Mets une seule balise parmi : {', '.join(config.TAGS)}, ou retire-la.")


def _check_dash(texts, where: str, errors: list[str]) -> None:
    for text in texts:
        if EM_DASH in text:
            errors.append(f"{where} : tiret cadratin interdit dans « {text[:60]} ». Remplace-le par une virgule, deux-points ou un point.")
            return


def blocked_channel(info, words: list[dict]) -> str | None:
    if not isinstance(info, dict) or not isinstance(info.get("channel"), str):
        return None
    channel = info["channel"]
    plain = _plain(channel).split()
    if len(plain) >= 2:
        return channel
    if len(plain) == 1 and len(plain[0]) >= CHANNEL_MIN_CHARS:
        spoken = sum(_plain(w["w"]).split().count(plain[0]) for w in words)
        if spoken <= CHANNEL_MAX_SPOKEN:
            return channel
    return None


def _check_channel(fields, where: str, ctx: dict, errors: list[str], quoted: tuple = ()) -> None:
    name = ctx["channel"]
    if name is None:
        return
    for field, text in fields:
        if isinstance(text, str) and find_span(text.split(), name) is not None:
            if field in quoted:
                fix = "Une citation ne se reformule pas : choisis un autre extrait qui ne nomme pas la chaîne."
            else:
                fix = "Reformule sans le reprendre : on ne nomme jamais la chaîne ni la personne qui l'anime."
            errors.append(f"{where} : « {field} » contient le nom de la chaîne YouTube (« {name} »). {fix}")
            return


def _prop_strings(kind, props: dict):
    for key, value in props.items():
        if kind == "quote" and key == "speaker":
            continue
        for text in _strings(value):
            yield f"props.{key}", text


def end_ranges(job: Path) -> set:
    skip = read_json(job, "skip.json", {})
    entries = skip.get("hidden") if isinstance(skip, dict) else []
    out = set()
    for entry in entries if isinstance(entries, list) else []:
        if isinstance(entry, dict) and entry.get("end") is True:
            try:
                out.add((float(entry["s"]), float(entry["e"])))
            except (KeyError, TypeError, ValueError):
                continue
    return out


def _sponsored(start: float, end: float, ranges: list) -> tuple[float, float] | None:
    return next(((s, e) for s, e in ranges if start < e and end > s), None)


def _sponsor_error(where: str, what: str, hit: tuple[float, float], ends=()) -> str:
    span = f"{fmt_ts(hit[0])} à {fmt_ts(hit[1])}"
    if hit in ends:
        return (f"{where} : {what} est dans la fin de la vidéo (remerciements, appel à s'abonner), "
                f"ignorée ({span}), choisis un autre passage.")
    return f"{where} : {what} est dans un passage sponsorisé ({span}), choisis un autre passage."


def _sfx_by_ts(sfx: list) -> dict:
    out = {}
    for entry in sfx:
        if isinstance(entry, dict) and isinstance(entry.get("at"), str):
            try:
                out[round(parse_ts(entry["at"]), 2)] = entry
            except ValueError:
                continue
    return out


def _photo_errors(props: dict, where: str, ctx: dict) -> list[str]:
    found = photo.of_kind(ctx.get("photos") or [], photo.PERSON)
    if not found:
        return [f"{where} : « photo » demande une photo libre de droits dans le job : lance « ideo photo <job> \"<nom>\" » "
                "et garde « photo » seulement si la réponse n'est pas « aucune photo libre ». Sinon retire « photo »."]
    if ctx.get("mood") == "dark":
        return [f"{where} : pas de photo dans un fait divers (« mood »: \"dark\"). Retire « photo » ou « mood »."]
    name = props.get("name")
    if isinstance(name, str) and photo.match(found, name) is None:
        people = [p.get("person", "") for p in found]
        who = f"la photo du job est celle de {people[0]}" if len(people) == 1 else f"les photos du job sont celles de {' et '.join(people)}"
        return [f"{where} : {who}, pas de « {name} ». Retire « photo » sur cette carte ou lance « ideo photo <job> \"{name}\" »."]
    return []


def _artwork_errors(props: dict, where: str, ctx: dict) -> list[str]:
    found = photo.of_kind(ctx.get("photos") or [], (photo.ARTWORK, photo.LOGO))
    title = props.get("title")
    if not isinstance(title, str) or photo.match(found, title) is None:
        return [f"{where} : une scène « artwork » demande l'image libre de droits d'une œuvre ou le logo d'une marque dans le job : "
                f"lance « ideo photo <job> \"{title}\" » et garde la scène seulement si la réponse n'est pas « aucune photo libre ». "
                "Sinon remplace-la par une autre scène."]
    return []


def _image_errors(props: dict, where: str, ctx: dict) -> list[str]:
    query = props.get("query")
    if not isinstance(query, str) or openverse.stored(ctx.get("photos") or [], query) is None:
        return [f"{where} : une scène « image » demande une image trouvée pour « {query} » : lance « ideo image <job> \"{query}\" » "
                "et garde la scène seulement si la réponse n'est pas « aucune image », avec cette recherche exacte dans « query ». "
                "Sinon remplace-la par une autre scène."]
    return []


MAX_ARCHIVES_PER_ACT = 2


def _archive_clip_errors(props: dict, where: str, ctx: dict) -> list[str]:
    label = props.get("label")
    stored = {archive.slug(a["label"]) for a in ctx.get("archives") or [] if isinstance(a.get("label"), str)}
    if isinstance(label, str) and "+" in label and archive.slug(" ".join(w for w in label.split() if not w.startswith("+"))) in stored:
        plain = " ".join(w for w in label.split() if not w.startswith("+"))
        return [f"{where} : écris « label » sans l'option, qui ne sert qu'à la commande archive : « {plain} »."]
    if not isinstance(label, str) or archive.slug(label) not in stored:
        return [f"{where} : une scène « archive » demande un extrait gardé pour « {label} » : lance « ideo archive <job> \"m:ss <label>\" » "
                "et garde la scène seulement si la réponse n'est pas « aucun plan sans visage », avec cette étiquette exacte dans « label ». "
                "Sinon remplace-la par une autre scène."]
    return []


def _archive_errors(scenes: list, where: str, ctx: dict) -> list[str]:
    slots = [k for k, s in enumerate(scenes, 1) if isinstance(s, dict) and s.get("type") == "archive"]
    if not slots:
        return []
    errors = []
    for a, b in zip(slots, slots[1:]):
        if b == a + 1:
            errors.append(f"{where}, scène {b} : deux scènes archive de suite (scènes {a} et {b}). Intercale une autre scène.")
    acts = []
    for k, scene in enumerate(scenes, 1):
        if not acts or (isinstance(scene, dict) and scene.get("break") is True):
            acts.append([])
        if k in slots:
            acts[-1].append(k)
    for act in acts:
        if len(act) > MAX_ARCHIVES_PER_ACT:
            errors.append(f"{where} : {len(act)} scènes archive dans un même acte (scènes {', '.join(map(str, act))}), "
                          f"{MAX_ARCHIVES_PER_ACT} au plus. Remplace-en {len(act) - MAX_ARCHIVES_PER_ACT} par une autre scène ou ouvre un nouvel acte avec « break ».")
    seen = {}
    for k in slots:
        label = scenes[k - 1].get("props", {}).get("label") if isinstance(scenes[k - 1].get("props"), dict) else None
        if not isinstance(label, str):
            continue
        key = archive.slug(label)
        if key in seen:
            errors.append(f"{where}, scène {k} : l'extrait « {label} » est déjà utilisé en scène {seen[key]}, deux fois le même extrait. "
                          "Choisis un autre moment de la vidéo ou une autre scène.")
        else:
            seen[key] = k
    return errors


PROMPT_MAX = 300
SCENES_PER_ILLUSTRATION = 6
ILLUSTRATION_IMPOSSIBLE = "cette machine ne peut pas générer d'illustrations : retire les scènes illustration"


def _prompt_errors(props: dict, where: str, ctx: dict) -> list[str]:
    prompt = props.get("prompt")
    if not isinstance(prompt, str):
        return []
    errors = []
    if len(prompt) > PROMPT_MAX:
        errors.append(f"{where} : « props.prompt » fait {len(prompt)} caractères, {PROMPT_MAX} au plus. Raccourcis la consigne.")
    if any(c.isdigit() for c in prompt):
        errors.append(f"{where} : « props.prompt » contient un chiffre : le générateur invente des chiffres faux. "
                      "Décris la scène sans nombre, en toutes lettres si besoin (« a single clock »).")
    words = {normalize(w) for w in SPLIT.split(prompt)}
    for name in ctx.get("names", ()):
        parts = [p for p in SPLIT.split(name) if p]
        if parts and len(normalize(parts[-1])) >= 3 and normalize(parts[-1]) in words:
            errors.append(f"{where} : « props.prompt » contient le nom « {name} » : le générateur ne dessine jamais une personne "
                          "réelle. Décris un rôle ou une silhouette anonyme (« a lawyer », « a man in a suit »).")
            break
    return errors


def _plan_names(plan: dict) -> list[str]:
    names = []
    for part in plan.get("parts") or []:
        for scene in (part.get("scenes") or []) if isinstance(part, dict) else []:
            props = scene.get("props") if isinstance(scene, dict) else None
            if not isinstance(props, dict):
                continue
            if scene.get("type") == "person-card" and isinstance(props.get("name"), str):
                names.append(props["name"])
            if scene.get("type") == "board" and isinstance(props.get("nodes"), list):
                names += [n["label"] for n in props["nodes"] if isinstance(n, dict) and isinstance(n.get("label"), str)]
    return names


def _list(value) -> list:
    return value if isinstance(value, list) else []


def _has_illustrations(plan: dict) -> bool:
    return any(isinstance(scene, dict) and scene.get("type") == "illustration"
               for part in _list(plan.get("parts")) if isinstance(part, dict)
               for scene in _list(part.get("scenes")))


def _illustrations_possible(job: Path) -> bool:
    saved = read_json(job, "illustrations.json", None)
    if isinstance(saved, dict):
        return bool(saved.get("possible", True))
    try:
        return bool(illustration.capability()["possible"])
    except Exception:
        return False


def _illustration_errors(scenes: list, where: str, ctx: dict) -> list[str]:
    slots = [k for k, s in enumerate(scenes, 1) if isinstance(s, dict) and s.get("type") == "illustration"]
    if not slots:
        return []
    errors = []
    if not ctx.get("illustrations", True):
        errors.append(f"{where} : {ILLUSTRATION_IMPOSSIBLE}.")
    most = math.ceil(len(scenes) / SCENES_PER_ILLUSTRATION)
    if len(slots) > most:
        errors.append(f"{where} : {len(slots)} illustrations pour {len(scenes)} scènes, {most} au plus (une pour six scènes, contre l'étiquette IA). "
                      f"Remplace-en {len(slots) - most} par une autre scène.")
    for a, b in zip(slots, slots[1:]):
        if b == a + 1:
            errors.append(f"{where}, scène {b} : deux illustrations de suite (scènes {a} et {b}). Intercale une autre scène.")
    return errors


def _check_scene(scene, where: str, ctx: dict, errors: list[str], part_state: dict) -> None:
    if not isinstance(scene, dict):
        errors.append(f"{where} : la scène doit être un objet JSON avec « type », « say » et « props ».")
        part_state["usable"] = False
        return
    kind = scene.get("type")
    if kind == "versus":
        errors.append(f"{where} : le type versus n'existe plus. Deux valeurs à comparer : un shape-diagram ; deux camps ou deux époques : deux scènes qui se suivent, chacune avec sa photo.")
    elif not isinstance(kind, str) or kind not in SCENE_TYPES:
        errors.append(f"{where} : type inconnu « {kind} ». Types possibles : {', '.join(sorted(SCENE_TYPES))}.")
    say = _text_field(scene, "say", where, errors)
    if say is None:
        part_state["usable"] = False
    else:
        part_state["seconds"] += estimate_seconds(say, ctx["lang"])
        _check_dash([say], where, errors)
    props = scene.get("props", {})
    if not isinstance(props, dict):
        errors.append(f"{where} : « props » doit être un objet JSON.")
        props = {}
    _check_dash(_strings(props), where, errors)
    known = isinstance(kind, str) and kind in SCENE_TYPES
    if known:
        errors.extend(scene_schema.check_props(kind, props, where))
    if kind == "person-card" and props.get("photo") is True:
        errors.extend(_photo_errors(props, where, ctx))
    if kind == "artwork" and known:
        errors.extend(_artwork_errors(props, where, ctx))
    if kind == "image" and known:
        errors.extend(_image_errors(props, where, ctx))
    if kind == "archive" and known:
        errors.extend(_archive_clip_errors(props, where, ctx))
    if kind == "illustration" and known:
        errors.extend(_prompt_errors(props, where, ctx))
    quoted = ("props.text",) if kind == "quote" else ()
    _check_channel([("say", say)] + list(_prop_strings(kind, props)), where, ctx, errors, quoted)
    _check_copy(say, where, "say", ctx, errors, part_state)

    _check_tag(scene, "jeu", where, errors)
    if "break" in scene and not isinstance(scene["break"], bool):
        errors.append(f"{where} : « break » doit être true ou false (nouvel acte, pause avant la scène). Retire-le ou corrige-le.")
    if "tension" in scene and not isinstance(scene["tension"], bool):
        errors.append(f"{where} : « tension » doit être true ou false (passage tendu : phrases courtes, pause presque nulle). Retire-le ou corrige-le.")
    if "suite" in scene and not isinstance(scene["suite"], bool):
        errors.append(f"{where} : « suite » doit être true ou false (cliffhanger où couper un Reel Instagram). Retire-le ou corrige-le.")
    if "fondu_fin" in scene and not isinstance(scene["fondu_fin"], bool):
        errors.append(f"{where} : « fondu_fin » doit être true ou false (fondu sur la fin de phrase coupée par la voix). Retire-le ou corrige-le.")
    if "fond" in scene and (not isinstance(scene["fond"], str) or scene["fond"] not in {e.get("image") for e in ctx.get("photos", [])}):
        errors.append(f"{where} : « fond » doit être le nom d'une photo déjà téléchargée pour ce job (ex. photo-img-....jpg). Retire-le ou corrige-le.")
    if "coupe_debut" in scene and not isinstance(scene["coupe_debut"], bool):
        errors.append(f"{where} : « coupe_debut » doit être true ou false (retire un claquement avant le premier mot). Retire-le ou corrige-le.")
    if "suspense" in scene and not isinstance(scene["suspense"], bool):
        errors.append(f"{where} : « suspense » doit être true ou false (silence de 2 s avant une révélation). Retire-le ou corrige-le.")

    items = scene.get("items", [])
    if not isinstance(items, list):
        errors.append(f"{where} : « items » doit être une liste d'objets {{\"el\": ..., \"on\": ...}}.")
        items = []
    spoken = []
    for item in items:
        anchor = anchor_text(item.get("on")) if isinstance(item, dict) else None
        if anchor is None:
            errors.append(f"{where} : chaque élément de « items » doit avoir « el » et un « on » non vide (texte ou nombre) qui apparaît dans « say ».")
            continue
        if known:
            errors.extend(scene_schema.check_el(kind, props, item.get("el"), where))
        span = find_span(say.split(), anchor) if say is not None else None
        if say is not None and span is None:
            errors.append(f"{where} : « {anchor} » n'est pas dans le texte de « say ». Recopie dans « on » un mot ou une suite de mots exacts de « say », ou corrige « say ».")
        elif span is not None:
            spoken.append((span[0], item))
    _check_order(spoken, where, errors)

    src_seconds = None
    if "src" not in scene:
        errors.append(f"{where} : « src » est manquant. Recopie le « mm:ss » du paragraphe de la transcription compacte qui justifie cette scène.")
    else:
        src_seconds = _ts(scene["src"], where, "src", errors)
        if src_seconds is not None and ctx["duration"] is not None and src_seconds > ctx["duration"]:
            errors.append(f"{where} : « src » {scene['src']} dépasse la durée de la vidéo ({fmt_ts(ctx['duration'])}). Utilise le minutage d'un paragraphe de la transcription compacte.")
        if src_seconds is not None:
            hit = next(((a, b) for a, b in ctx["hidden"] if a <= src_seconds < int(b)), None)
            if hit:
                errors.append(_sponsor_error(where, f"« src » {scene['src']}", hit, ctx["ends"]))

    if "sfx" in scene and kind == "quote":
        errors.append(f"{where} : « sfx » sur une scène « quote » ne serait pas joué, la citation joue déjà la vraie voix. Retire « sfx » ou mets-le sur une autre scène.")
        part_state["unresolved"] += 1
    elif "sfx" in scene:
        at = _ts(scene["sfx"], where, "sfx", errors)
        if at is None:
            part_state["unresolved"] += 1
        else:
            entry = ctx["sfx"].get(round(at, 2))
            if entry is None:
                part_state["unresolved"] += 1
                available = ", ".join(e["at"] for e in ctx["sfx"].values()) or "aucun"
                errors.append(f"{where} : le son {scene['sfx']} n'est pas dans sfx.json. Repères disponibles : {available}. Prends l'un d'eux ou retire « sfx ».")
            else:
                try:
                    part_state["seconds"] += max(0.0, float(entry["e"]) - float(entry["s"]))
                    hit = _sponsored(float(entry["s"]), float(entry["e"]), ctx["sponsor"])
                except (KeyError, TypeError, ValueError):
                    hit = None
                if hit:
                    errors.append(_sponsor_error(where, f"le son {scene['sfx']}", hit, ctx["ends"]))
                part_state["clips"].append(("sfx", scene["sfx"], "", ""))

    if kind == "quote":
        _check_quote(scene, props, src_seconds, where, ctx, errors, part_state)


def _check_copy(text, where: str, field: str, ctx: dict, errors: list[str], part_state: dict) -> None:
    if not ctx["grams"] or not isinstance(text, str):
        return
    tokens, hits = copied_tokens(text, ctx["grams"], COPY_GRAM)
    part_state["copy"][0] += sum(hits)
    part_state["copy"][1] += len(tokens)
    best, run = [], []
    for token, hit in zip(tokens, hits):
        run = run + [token] if hit else []
        if len(run) > len(best):
            best = run
    if len(best) >= COPY_RUN:
        passage = closest_passage(ctx["words"], " ".join(best))
        errors.append(f"{where} : « {field} » recopie la vidéo d'origine mot pour mot ({len(best)} mots d'affilée, "
                      f"source : {passage}). Reformule avec tes mots et une autre construction de phrase, "
                      "en gardant les chiffres, les noms et les faits.")


def _check_order(spoken: list, where: str, errors: list[str]) -> None:
    for (before, first), (after, second) in zip(spoken, spoken[1:]):
        if after < before:
            order = ", ".join(str(item.get("el")) for _, item in sorted(spoken, key=lambda pair: pair[0]))
            errors.append(f"{where} : l'item « {second.get('el')} » (« {anchor_text(second['on'])} ») est dit avant l'item « {first.get('el')} » (« {anchor_text(first['on'])} »). "
                          f"Échange ces deux items : les items suivent l'ordre des mots dans « say ». Ordre attendu : {order}.")
            return


def _plain(value) -> str:
    if not isinstance(value, str):
        return ""
    return " ".join(n for n in (normalize(t) for t in SPLIT.split(value)) if n)


def _check_quote(scene, props, src_seconds, where, ctx, errors, part_state) -> None:
    speaker = props.get("speaker")
    speaker = speaker.strip() if isinstance(speaker, str) else ""
    named = ctx["channel"] is not None and find_span(speaker.split(), ctx["channel"]) is not None
    if speaker and (named or _plain(speaker) in ctx["publisher"]):
        errors.append(f"{where} : « speaker » doit nommer la personne ou le média qu'on entend, pas la chaîne YouTube. Laisse-le vide si la transcription ne le dit pas.")
    text = props.get("text")
    if not isinstance(text, str) or not text.strip():
        errors.append(f"{where} : une scène « quote » demande « props.text », la citation exacte dite dans la vidéo.")
        part_state["unresolved"] += 1
        return
    if src_seconds is None:
        part_state["unresolved"] += 1
        return
    words = ctx["words"]
    window = [w for w in words if abs(w["s"] - src_seconds) <= QUOTE_WINDOW]
    span = find_span([w["w"] for w in window], text) if window else None
    if span is None:
        hint = closest_passage(words, text) if words else "transcription vide"
        errors.append(f"{where} : citation introuvable à ± 90 s de {scene['src']}. Passage le plus proche : {hint}. Recopie la citation exacte de ce passage dans « props.text », ou corrige « src ».")
        part_state["unresolved"] += 1
        return
    clip = window[span[1]]["e"] - window[span[0]]["s"]
    if clip > QUOTE_MAX_SECONDS:
        errors.append(f"{where} : la citation dure {round(clip)} s, {QUOTE_MAX_SECONDS:.0f} s au plus. Choisis une suite de mots plus courte dans le même passage.")
    hit = _sponsored(window[span[0]]["s"], window[span[1]]["e"], ctx["sponsor"])
    if hit:
        errors.append(_sponsor_error(where, "la citation", hit, ctx["ends"]))
    part_state["seconds"] += clip
    part_state["clips"].append(("citation", fmt_ts(window[span[0]]["s"]), text, speaker or "voix non identifiée"))


def _check_cover(part: dict, where: str, errors: list[str]) -> None:
    cover = part.get("cover")
    if cover is None:
        return
    queries = {
        scene["props"].get("query")
        for scene in part.get("scenes") or []
        if isinstance(scene, dict) and scene.get("type") == "image" and isinstance(scene.get("props"), dict)
    }
    if not isinstance(cover, str) or cover not in queries:
        errors.append(f"{where} : « cover » doit recopier exactement la « query » d'une scène image de la partie.")


def _check_accent(part: dict, where: str, errors: list[str]) -> None:
    accent = part.get("accent")
    if accent is None:
        return
    if not isinstance(accent, str) or not accent.strip():
        errors.append(f"{where} : « accent » doit être un texte non vide, le mot du titre à surligner sur la couverture.")
        return
    accent = accent.strip()
    error = scene_schema.cap_error(where, "accent", accent, scene_schema.PART_CAPS["accent"])
    if error:
        errors.append(error)
    title = part.get("title")
    if isinstance(title, str) and accent.lower() not in title.lower():
        errors.append(f"{where} : « accent » ({accent!r}) doit apparaître dans « title » ({title!r}). Choisis un mot du titre.")


TEXT_SCREENS = frozenset({"key-title", "mascot", "stamp", "object-state", "stack-list"})
ACT_KICKER = re.compile(r"^\s*(actes?|acts?|chapitres?|chapters?|parties|partie|parts?)\s+[\w]+\s*(:|$)", re.IGNORECASE)
STAMP_MIN_WORDS = 4
MAX_TIMELINES = 1
NUMBER_SCREENS = frozenset({"counter", "shape-diagram", "timeline"})
MIN_NUMBER_SCREENS = 6
SECONDS_PER_NUMBER_SCREEN = 30


def number_screen_limit(seconds: float) -> int:
    return max(MIN_NUMBER_SCREENS, round(seconds / SECONDS_PER_NUMBER_SCREEN))


def _number_errors(scenes: list, where: str, seconds: float) -> list[str]:
    found = [k for k, scene in enumerate(scenes, 1) if isinstance(scene, dict) and scene.get("type") in NUMBER_SCREENS]
    limit = number_screen_limit(seconds)
    if len(found) <= limit:
        return []
    return [f"{where} : {len(found)} écrans de chiffres ou de dates (counter, shape-diagram, timeline : scènes "
            f"{', '.join(map(str, found))}), {limit} au plus pour cette durée. Le spectateur ne suit plus : garde les montants "
            "et les dates qui font l'histoire, dis les autres dans les « say » sur des images, ou réunis deux montants "
            "dans un seul shape-diagram."]


def _flow_errors(scenes: list, where: str) -> list[str]:
    errors = []
    kinds = [scene.get("type") if isinstance(scene, dict) else None for scene in scenes]
    for k in range(1, len(kinds)):
        if kinds[k] in TEXT_SCREENS and kinds[k - 1] in TEXT_SCREENS:
            errors.append(f"{where}, scène {k + 1} : deux écrans de texte seul de suite ({kinds[k - 1]} puis {kinds[k]}). "
                          "Intercale une photo, une illustration, un chiffre sur document, une citation ou un schéma, ou fusionne les deux scènes.")
    timelines = [k for k, kind in enumerate(kinds, 1) if kind == "timeline"]
    if len(timelines) > MAX_TIMELINES:
        errors.append(f"{where} : {len(timelines)} scènes « timeline » (scènes {', '.join(map(str, timelines))}), une seule par vidéo. "
                      "Réunis les dates dans une seule frise, ou dis-les dans les « say » sur d'autres visuels.")
    for k, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict) or not isinstance(scene.get("props"), dict):
            continue
        kicker = scene["props"].get("kicker")
        if isinstance(kicker, str) and ACT_KICKER.match(kicker):
            errors.append(f"{where}, scène {k} : pas de numéro d'acte dans « kicker » ({kicker!r}). Garde seulement le titre court "
                          "(« Les tableaux ») ou une date.")
        text = scene["props"].get("text")
        if scene.get("type") == "stamp" and isinstance(text, str) and len(text.split()) < STAMP_MIN_WORDS:
            errors.append(f"{where}, scène {k} : le tampon {text!r} ne se comprend pas seul. Écris une phrase complète de "
                          f"{STAMP_MIN_WORDS} mots au moins, avec un verbe ou un sujet (« PAYÉ EN MOINS D'UN MOIS », « LE MÊME COMPTE SAOUDIEN »).")
    return errors


def _check_part(part, index: int, ctx: dict, errors: list[str]) -> tuple[list, float | None]:
    where = f"Partie {index}"
    if not isinstance(part, dict):
        errors.append(f"{where} : la partie doit être un objet JSON avec « n », « title », « hook » et « scenes ».")
        return [], None
    if part.get("n") != index:
        errors.append(f"{where} : numéro « n » = {part.get('n')!r}, attendu {index}. Numérote les parties 1, 2, 3, dans l'ordre.")
    _text_field(part, "title", where, errors)
    hook = part.get("hook")
    state = {"seconds": OUTRO_SECONDS, "clips": [], "usable": True, "unresolved": 0, "copy": [0, 0]}
    if not isinstance(hook, str) or not hook.strip():
        errors.append(f"{where} : l'accroche « hook » est manquante ou vide. Écris une phrase d'accroche qui donne envie de regarder.")
        state["usable"] = False
    else:
        state["seconds"] += estimate_seconds(hook, ctx["lang"])
        _check_dash([hook], where, errors)
    if any(isinstance(part.get(key), str) and part[key].strip() for key in ("question", "jeu_question")):
        errors.append(f"{where} : plus de question de fin : retire « question » et finis sur la dernière scène.")
    if isinstance(part.get("title"), str):
        _check_dash([part["title"]], where, errors)
    _check_tag(part, "jeu_hook", where, errors)
    for field in ("title", "hook"):
        if isinstance(part.get(field), str):
            error = scene_schema.cap_error(where, field, part[field], scene_schema.PART_CAPS[field])
            if error:
                errors.append(error)
    _check_accent(part, where, errors)
    _check_cover(part, where, errors)
    _check_channel([("title", part.get("title")), ("hook", hook)], where, ctx, errors)
    _check_copy(hook, where, "hook", ctx, errors, state)
    scenes = part.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        errors.append(f"{where} : « scenes » doit être une liste d'au moins une scène.")
        return [], None
    if len(scenes) > MAX_SCENES:
        errors.append(f"{where} : {len(scenes)} scènes, {MAX_SCENES} au plus par vidéo. Retire ou fusionne {len(scenes) - MAX_SCENES} scène(s), ou découpe en plusieurs parties.")
    for k, scene in enumerate(scenes, 1):
        _check_scene(scene, f"{where}, scène {k}", ctx, errors, state)
    errors.extend(_illustration_errors(scenes, where, ctx))
    errors.extend(_archive_errors(scenes, where, ctx))
    errors.extend(_flow_errors(scenes, where))
    held = [k for k, scene in enumerate(scenes, 1) if isinstance(scene, dict) and scene.get("suspense") is True]
    if held[:1] == [1]:
        errors.append(f"{where}, scène 1 : pas de « suspense » sur la première scène, l'accroche vient d'être dite. Retire-le.")
    if len(held) > MAX_SUSPENSE:
        errors.append(f"{where} : {len(held)} scènes avec « suspense », {MAX_SUSPENSE} au plus par vidéo (scènes {', '.join(map(str, held))}). Garde les révélations les plus fortes.")
    state["seconds"] += pause_seconds(scenes)
    copied, total_tokens = state["copy"]
    if total_tokens and copied / total_tokens > COPY_SHARE:
        errors.append(f"{where} : {round(100 * copied / total_tokens)} % du texte reprend des suites de {COPY_GRAM} mots "
                      f"de la vidéo d'origine (maximum {round(100 * COPY_SHARE)} %). Ne suis pas la source phrase par phrase : "
                      "reformule, regroupe et change l'ordre des idées, en gardant les faits.")
    if not state["usable"]:
        return state["clips"], None
    total = round(state["seconds"])
    errors.extend(_number_errors(scenes, where, state["seconds"]))
    note = ""
    if state["unresolved"]:
        note = f" (sans la durée de {state['unresolved']} extrait(s) source non résolu(s), corrige-les d'abord)"
    if total < MIN_SECONDS:
        errors.append(f"{where} : durée estimée {total} s{note}, trop courte (minimum {MIN_SECONDS} s). Ajoute environ {MIN_SECONDS - total} s de texte « say » ou une scène.")
    elif total > MAX_SECONDS:
        errors.append(f"{where} : durée estimée {total} s{note}, trop longue (maximum {MAX_SECONDS} s). Coupe environ {total - MAX_SECONDS} s de texte « say » ou une scène, ou découpe en plusieurs parties.")
    return state["clips"], state["seconds"]


def pace_line(seconds: int, scenes: int) -> str:
    rhythm = str(round(scenes / (seconds / 60), 1) if seconds else 0.0).replace(".", ",")
    return f"Durée estimée : environ {seconds} s, {scenes} scènes, {rhythm} scènes par minute."


def _write_md(job: Path, plan: dict, clips_by_part: list, stats: dict) -> None:
    lines = [f"# {plan['series_title']}" if plan.get("series_title") else "# Plan", "",
             pace_line(stats["seconds"], stats["scenes"]), ""]
    for part, clips in zip(plan["parts"], clips_by_part):
        lines += [f"## Partie {part['n']} : {part['title']}", "", f"Accroche : {part['hook']}", ""]
        lines += [f"- [{s['type']}] {s['say']}" for s in part["scenes"]]
        lines += ["", "Extraits audio source conservés :"]
        lines += [f"- {kind} à {ts}" + (f" ({who})" if who else "") + (f" : {text}" if text else "")
                  for kind, ts, text, who in clips] or ["- aucun"]
        lines.append("")
    (job / "plan.md").write_text("\n".join(lines), encoding="utf-8")


MOODS = ("dark",)
PAPERS = ("creme", "kraft", "journal", "millimetre", "album")
TONS = ("dynamique", "pose")


def _check_mood(plan: dict, errors: list[str]) -> None:
    if "mood" in plan and plan["mood"] not in MOODS:
        errors.append("Plan : « mood » doit valoir \"dark\" (fait divers, horreur, catastrophe) ou être absent. Retire le champ pour les couleurs habituelles.")


MAX_WISHES = 5
WISH_CAP = 40


def _check_paper(plan: dict, errors: list[str]) -> None:
    if "paper" in plan and plan["paper"] not in PAPERS:
        errors.append("Plan : « paper » doit valoir creme, kraft, journal, millimetre ou album, ou être absent.")


def _check_ton(plan: dict, errors: list[str]) -> None:
    if "ton" in plan and plan["ton"] not in TONS:
        errors.append("Plan : « ton » doit valoir dynamique ou pose, ou être absent.")


def _check_wishes(plan: dict, errors: list[str]) -> None:
    if "wishes" not in plan:
        return
    wishes = plan["wishes"]
    if not isinstance(wishes, list) or len(wishes) > MAX_WISHES:
        errors.append(f"Plan : « wishes » doit être une liste de 0 à {MAX_WISHES} textes courts (les images qui t'ont manqué). "
                      "Retire les souhaits en trop ou supprime le champ.")
        return
    for i, wish in enumerate(wishes):
        if not isinstance(wish, str) or not wish.strip():
            errors.append(f"Plan : « wishes.{i} » doit être un texte non vide. Écris l'image voulue en quelques mots ou retire-le.")
            continue
        _check_dash([wish], "Plan", errors)
        error = scene_schema.cap_error("Plan", f"wishes.{i}", wish, WISH_CAP)
        if error:
            errors.append(error)


def _analyze(job: Path) -> tuple[list[str], dict | None]:
    job = Path(job)
    path = job / "plan.json"
    (job / "plan.md").unlink(missing_ok=True)
    if not path.exists():
        return ["Plan : plan.json est introuvable. Écris-le dans le dossier du job avant de lancer la validation."], None
    try:
        plan = load_json(path)
    except ValueError as exc:
        return [f"Plan : plan.json n'est pas un JSON valide ({exc}). Corrige la syntaxe puis relance."], None
    except OSError as exc:
        return [f"Plan : plan.json est illisible ({exc}). Vérifie le fichier puis relance."], None
    if not isinstance(plan, dict):
        return ["Plan : plan.json doit contenir un objet JSON avec « version », « lang », « series_title » et « parts »."], None

    errors: list[str] = []
    lang_file = job / "lang.txt"
    job_lang = lang_file.read_text(encoding="utf-8").strip() if lang_file.exists() else None
    if plan.get("version") != 1:
        errors.append(f"Plan : version {plan.get('version')!r} non supportée. Mets « version »: 1.")
    lang = plan.get("lang")
    if not isinstance(lang, str) or (job_lang is not None and lang != job_lang):
        errors.append(f"Plan : langue « {lang} » différente de celle de la vidéo (« {job_lang} »). Mets « lang »: « {job_lang} » et écris tous les textes dans cette langue.")
    elif voice.unsupported(lang):
        errors.append(f"Plan : {voice.unsupported(lang)}")
    if "series_title" in plan:
        _check_dash([plan["series_title"]] if isinstance(plan["series_title"], str) else [], "Plan", errors)

    _check_wishes(plan, errors)
    _check_mood(plan, errors)
    _check_paper(plan, errors)
    _check_ton(plan, errors)
    parts = plan.get("parts")
    if not isinstance(parts, list):
        errors.append("Plan : « parts » doit être une liste de parties.")
        return errors, None
    if not parts:
        errors.append("Plan : il faut au moins 1 partie dans « parts ».")
    if len(parts) > MAX_PARTS:
        errors.append(f"Plan : {len(parts)} parties, {MAX_PARTS} parties au maximum. Regroupe ou retire des parties.")

    info = read_json(job, "info.json", {})
    duration = info.get("duration") if isinstance(info, dict) else None
    words = read_json(job, "words.json", [])
    if not isinstance(words, list):
        words = []
    words = [w for w in words if isinstance(w, dict) and isinstance(w.get("w"), str) and "s" in w and "e" in w]
    sfx = read_json(job, "sfx.json", [])
    hidden, sponsor = sponsor_ranges(job, info)
    publisher = {_plain(info.get(k)) for k in ("channel", "title")} if isinstance(info, dict) else set()
    ctx = {
        "publisher": publisher - {""},
        "channel": blocked_channel(info, words),
        "lang": lang if isinstance(lang, str) else (job_lang or "fr"),
        "duration": float(duration) if isinstance(duration, (int, float)) else None,
        "words": words,
        "sfx": _sfx_by_ts(sfx if isinstance(sfx, list) else []),
        "hidden": hidden,
        "ends": end_ranges(job),
        "sponsor": sponsor,
        "grams": source_grams(words, COPY_GRAM),
        "photos": photo.all_stored(job),
        "archives": archive.all_stored(job),
        "mood": plan.get("mood"),
        "names": _plan_names(plan),
        "illustrations": _illustrations_possible(job) if _has_illustrations(plan) else True,
    }
    _check_channel([("series_title", plan.get("series_title"))], "Plan", ctx, errors)
    results = [_check_part(part, i, ctx, errors) for i, part in enumerate(parts, 1)]
    clips_by_part = [clips for clips, _ in results]
    seconds = [sec for _, sec in results]
    if len(parts) > 1 and all(sec is not None for sec in seconds) and sum(seconds) <= MAX_SECONDS:
        errors.append(f"Plan : le contenu tient en une seule vidéo (durée estimée totale {round(sum(seconds))} s). Fusionne les parties en une seule.")
    stats = None
    if not errors:
        total = round(sum(seconds))
        count = sum(len(part["scenes"]) for part in parts)
        stats = {"seconds": total, "scenes": count, "plan": plan, "lang": lang, "source": ctx["duration"]}
        _write_md(job, plan, clips_by_part, stats)
    return errors, stats


def check_plan(job: Path) -> list[str]:
    return analyze(job)["errors"]


def analyze(job: Path) -> dict:
    errors, stats = _analyze(job)
    return {"errors": errors, "stats": stats}
