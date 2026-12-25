import json
from pathlib import Path

import pytest

from ideo import carrousel, common


def _sources():
    return [{"media": "franceinfo", "date": "2026-12-17"}, {"media": "Reuters", "date": "2026-12-07"}]


def _write(folder: Path, pages, **extra) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "photos").mkdir(exist_ok=True)
    if not (folder / "photos" / "a.jpg").exists():
        (folder / "photos" / "a.jpg").write_bytes(b"jpg")
    data = {"titre": "Bolloré giflé au tribunal", "date": "2026-12-18", "pages": pages,
            "legende": "Le procès est fini.", "hashtags": ["bollore", "justice"]}
    data.update(extra)
    (folder / "carrousel.json").write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return folder


def _cover(**kw):
    page = {"type": "couverture", "rubrique": "PROCÈS", "titre": "Bolloré giflé au tribunal", "photo": "photos/a.jpg", "credit": "AFP"}
    page.update(kw)
    return page


def _fin(sources=None):
    return {"type": "fin", "sources": _sources() if sources is None else sources}


def _ok_pages():
    return [_cover(), {"type": "texte", "texte": "Le parquet a **requis** du sursis."}, _fin()]


def test_carrousel_valide(tmp_path):
    data = carrousel.load(_write(tmp_path / "c", _ok_pages()))
    assert len(data["pages"]) == 3


def test_trop_peu_de_pages(tmp_path):
    with pytest.raises(common.IdeoError, match="2 à 10 pages"):
        carrousel.load(_write(tmp_path / "c", [_cover()]))


def test_trop_de_pages(tmp_path):
    pages = [_cover()] + [{"type": "texte", "texte": "x"}] * 9 + [_fin()]
    with pytest.raises(common.IdeoError, match="2 à 10 pages"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_premiere_page_doit_etre_couverture(tmp_path):
    pages = [{"type": "texte", "texte": "x"}, _fin()]
    with pytest.raises(common.IdeoError, match="page 1"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_derniere_page_doit_etre_fin(tmp_path):
    pages = [_cover(), {"type": "texte", "texte": "x"}]
    with pytest.raises(common.IdeoError, match="fin"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_fin_exige_deux_sources(tmp_path):
    pages = [_cover(), _fin(_sources()[:1])]
    with pytest.raises(common.IdeoError, match="deux sources"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_type_inconnu(tmp_path):
    pages = [_cover(), {"type": "video"}, _fin()]
    with pytest.raises(common.IdeoError, match="page 2.*video"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_titre_trop_long(tmp_path):
    pages = [_cover(titre="a" * 91), _fin()]
    with pytest.raises(common.IdeoError, match="90"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_texte_trop_long(tmp_path):
    pages = [_cover(), {"type": "texte", "texte": " ".join(["mot"] * 61)}, _fin()]
    with pytest.raises(common.IdeoError, match="page 2.*60 mots"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_chronologie_bornes(tmp_path):
    pages = [_cover(), {"type": "chronologie", "dates": [{"date": "2017", "texte": "x"}]}, _fin()]
    with pytest.raises(common.IdeoError, match="page 2.*2 à 5"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_photo_requise(tmp_path):
    pages = [_cover(photo=None), _fin()]
    with pytest.raises(common.IdeoError, match="page 1.*photo"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_photo_manquante(tmp_path):
    pages = [_cover(photo="photos/x.jpg"), _fin()]
    with pytest.raises(common.IdeoError, match="photos/x.jpg"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_fichier_absent(tmp_path):
    with pytest.raises(common.IdeoError, match="carrousel.json"):
        carrousel.load(tmp_path)


def test_nom_de_sortie():
    assert carrousel.output_name("Bolloré giflé au tribunal") == "Bollore-gifle-au-tribunal-carrousel"
    assert carrousel.output_name("L'affaire de l'État, enfin") == "L-affaire-de-l-Etat-enfin-carrousel"


def test_legende(tmp_path):
    data = carrousel.load(_write(tmp_path / "c", _ok_pages()))
    assert carrousel.legende(data) == (
        "Le procès est fini.\n\nSources :\n- franceinfo (17/12/2026)\n- Reuters (07/12/2026)\n\n#bollore #justice\n"
    )


def test_page_props_numerote(tmp_path):
    folder = _write(tmp_path / "c", _ok_pages())
    props = carrousel.page_props(carrousel.load(folder), folder)
    assert [p["index"] for p in props] == [1, 2, 3]
    assert all(p["total"] == 3 for p in props)
    assert props[0]["photo"] == "photos/a.jpg"
    assert props[0]["type"] == "couverture"


def _fake_node(calls):
    def run(cmd, log):
        calls.append(cmd)
        if "carrousel.mjs" in " ".join(map(str, cmd)):
            pages_json, out_dir = Path(cmd[cmd.index("scripts/carrousel.mjs") + 1]), Path(cmd[cmd.index("scripts/carrousel.mjs") + 2])
            for page in common.load_json(pages_json):
                (out_dir / f"page-{page['index']:02d}.png").write_bytes(b"png")
        else:
            Path(cmd[-1]).write_bytes(b"planche")
    return run


def _patched(monkeypatch, calls):
    monkeypatch.setattr(common, "run", _fake_node(calls))
    monkeypatch.setattr(carrousel, "_pnpm", lambda: "pnpm")
    monkeypatch.setattr(carrousel, "_ffmpeg", lambda: "ffmpeg")


def _node_calls(calls):
    return [c for c in calls if "scripts/carrousel.mjs" in c]


def test_rendu_seulement_pages_changees(tmp_path, monkeypatch):
    calls = []
    _patched(monkeypatch, calls)
    folder = _write(tmp_path / "c", _ok_pages())
    carrousel.render(folder)
    assert len(_node_calls(calls)) == 1
    calls.clear()
    carrousel.render(folder)
    assert _node_calls(calls) == []
    pages = _ok_pages()
    pages[1]["texte"] = "Autre texte."
    _write(folder, pages)
    calls.clear()
    carrousel.render(folder)
    node = _node_calls(calls)
    assert len(node) == 1
    sent = common.load_json(Path(node[0][node[0].index("scripts/carrousel.mjs") + 1]))
    assert [p["index"] for p in sent] == [2]


def test_pages_en_trop_supprimees(tmp_path, monkeypatch):
    calls = []
    _patched(monkeypatch, calls)
    pages = [_cover(), {"type": "texte", "texte": "a"}, {"type": "texte", "texte": "b"}, _fin()]
    folder = _write(tmp_path / "c", pages)
    carrousel.run(folder)
    _write(folder, [pages[0], pages[1], pages[3]])
    out, _ = carrousel.run(folder)
    assert not (folder / "rendu" / "page-04.png").exists()
    assert not (out / "page-04.png").exists()
    assert (out / "page-03.png").exists()


def test_run_copie_dans_sorties(tmp_path, monkeypatch):
    calls = []
    _patched(monkeypatch, calls)
    out, note = carrousel.run(_write(tmp_path / "c", _ok_pages()))
    assert out == common.ROOT / "sorties-video" / "Bollore-gifle-au-tribunal-carrousel"
    assert {p.name for p in out.iterdir()} == {"page-01.png", "page-02.png", "page-03.png", "planche.png", "legende.txt"}
    assert "#bollore" in (out / "legende.txt").read_text(encoding="utf-8")
    assert note == "3 pages"


def test_cli_carrousel(tmp_path, monkeypatch, capsys):
    from ideo import cli
    calls = []
    _patched(monkeypatch, calls)
    folder = _write(tmp_path / "c", _ok_pages())
    assert cli.main(["carrousel", str(folder)]) == 0
    assert capsys.readouterr().out.startswith("OK carrousel : ")
    assert (folder / "logs" / "cli.log").exists()


def test_cli_carrousel_sans_dossier():
    from ideo import cli
    with pytest.raises(cli.UsageError):
        cli.parse(["carrousel"])


def test_titre_qui_ne_tient_pas_refuse(tmp_path):
    long = "Le Conseil constitutionnel MAINTIENT l'inéligibilité immédiate de Marine Le Pen avant 2027"
    assert len(long) <= 90
    with pytest.raises(common.IdeoError, match="page 1.*titre"):
        carrousel.load(_write(tmp_path / "c", [_cover(titre=long), _fin()]))


def test_bandeau_qui_ne_tient_pas_refuse(tmp_path):
    pages = [{"type": "bandeau", "titre": "Le Conseil constitutionnel maintient l'inéligibilité immédiate", "photo": "photos/a.jpg"}, _fin()]
    with pytest.raises(common.IdeoError, match="page 1.*titre"):
        carrousel.load(_write(tmp_path / "c", pages))


def test_titres_courts_acceptes(tmp_path):
    pages = [_cover(titre="Vincent Bolloré giflé à l'entrée de son procès pour corruption"),
             {"type": "bandeau", "titre": "La gifle au tribunal", "photo": "photos/a.jpg"}, _fin()]
    carrousel.load(_write(tmp_path / "c", pages))


@pytest.mark.parametrize("name", ["../a.jpg", "photos/élysée.jpg", "photos/AFP 2026.jpg", "photos/img.v2.jpg", "photos/a.gif"])
def test_nom_de_photo_refuse(tmp_path, name):
    folder = _write(tmp_path / "c", _ok_pages())
    target = (folder / name).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"x")
    pages = _ok_pages()
    pages[0]["photo"] = name
    with pytest.raises(common.IdeoError, match="page 1.*nom de photo"):
        carrousel.load(_write(folder, pages))


@pytest.mark.parametrize("page", [
    {"type": "chronologie", "dates": [{"date": str(y), "texte": " ".join(["mot"] * 12)} for y in range(2020, 2025)]},
    {"type": "document", "photo": "photos/a.jpg", "legende": " ".join(["mot"] * 26)},
    {"type": "portrait", "nom": "X", "photo": "photos/a.jpg", "role": " ".join(["mot"] * 21)},
    {"type": "citation", "texte": "oui", "auteur": "X", "contexte": " ".join(["mot"] * 16)},
    {"type": "chiffre", "valeur": "3", "texte": " ".join(["mot"] * 31)},
])
def test_textes_qui_debordent_refuses(tmp_path, page):
    with pytest.raises(common.IdeoError, match="page 2"):
        carrousel.load(_write(tmp_path / "c", [_cover(), page, _fin()]))


def test_trop_de_sources_refusees(tmp_path):
    sources = [{"media": f"m{i}", "date": "2026-12-01"} for i in range(6)]
    with pytest.raises(common.IdeoError, match="sources"):
        carrousel.load(_write(tmp_path / "c", [_cover(), _fin(sources)]))


def test_photo_remplacee_refait_la_page(tmp_path, monkeypatch):
    import os
    calls = []
    _patched(monkeypatch, calls)
    folder = _write(tmp_path / "c", _ok_pages())
    carrousel.render(folder)
    photo = folder / "photos" / "a.jpg"
    photo.write_bytes(b"autre")
    os.utime(photo, (photo.stat().st_atime + 10, photo.stat().st_mtime + 10))
    calls.clear()
    carrousel.render(folder)
    node = _node_calls(calls)
    assert len(node) == 1
    sent = common.load_json(Path(node[0][node[0].index("scripts/carrousel.mjs") + 1]))
    assert [p["index"] for p in sent] == [1]


def test_cli_nom_court_cherche_dans_jobs(monkeypatch, capsys):
    from ideo import cli
    calls = []
    _patched(monkeypatch, calls)
    _write(common.JOBS / "carrousel-x", _ok_pages())
    assert cli.main(["carrousel", "carrousel-x"]) == 0
    assert capsys.readouterr().out.startswith("OK carrousel")


def test_cli_dossier_absent_ne_cree_rien(tmp_path, monkeypatch, capsys):
    from ideo import cli
    monkeypatch.chdir(tmp_path)
    assert cli.main(["carrousel", "faute-de-frappe"]) == 1
    assert not (tmp_path / "faute-de-frappe").exists()
    assert "introuvable" in capsys.readouterr().out


def test_fin_refuse_une_annonce_trop_longue(tmp_path):
    fin = dict(_fin(), annonce=" ".join(["mot"] * 21))
    pages = [_cover(), fin]
    with pytest.raises(common.IdeoError, match="annonce"):
        carrousel.load(_write(tmp_path / "c", pages))
