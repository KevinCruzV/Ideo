import json
from pathlib import Path

import pytest

from ideo import carrousel, common


def _sources():
    return [{"media": "franceinfo", "date": "2026-12-17"}, {"media": "Reuters", "date": "2026-12-07"}]


def _write(folder: Path, pages, **extra) -> Path:
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "photos").mkdir(exist_ok=True)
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
