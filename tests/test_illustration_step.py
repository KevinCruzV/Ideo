import pytest

from ideo import cli, common, illustration, pipeline, plan_check
from tests.test_cli import produce_job


@pytest.fixture(autouse=True)
def two_illustrations_fit(monkeypatch):
    monkeypatch.setattr(plan_check, "SCENES_PER_ILLUSTRATION", 3)


def plan_with_illustrations(job, prompts):
    common.save_json(job / "illustrations.json", {"possible": True, "raison": ""})
    plan = common.load_json(job / "plan.json")
    scenes = plan["parts"][0]["scenes"]
    for slot, prompt in zip((1, 3), prompts):
        scenes[slot] = {"type": "illustration", "say": scenes[slot]["say"],
                        "props": {"prompt": prompt, "style": "argile", "tag": "Le bureau"}, "items": [], "src": "0:02"}
    common.save_json(job / "plan.json", plan)
    return plan


def fake_generate(calls, fail=()):
    def generate(job, prompt, style, seed):
        calls.append((prompt, style, seed))
        if prompt in fail:
            return None
        path = job / "illustrations" / f"{illustration.key(prompt, style)}.png"
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(b"png")
        return path
    return generate


def test_the_step_generates_each_illustration_with_a_seed_from_its_key(tmp_path, monkeypatch):
    plan = {"parts": [{"n": 1, "scenes": [
        {"type": "illustration", "props": {"prompt": "a room", "style": "argile"}},
        {"type": "stamp", "props": {"text": "x"}},
        {"type": "illustration", "props": {"prompt": "a gear", "style": "trait"}},
    ]}]}
    calls = []
    monkeypatch.setattr(illustration, "generate", fake_generate(calls))
    result = pipeline.generate_illustrations(tmp_path, plan)
    assert result == {"generated": 2, "cached": 0, "failed": 0}
    assert calls[0] == ("a room", "argile", int(illustration.key("a room", "argile"), 16) % 100000)
    assert calls[1][:2] == ("a gear", "trait")


def test_the_step_counts_cached_and_failed(tmp_path, monkeypatch):
    plan = {"parts": [{"n": 1, "scenes": [
        {"type": "illustration", "props": {"prompt": "a room", "style": "argile"}},
        {"type": "illustration", "props": {"prompt": "a gear", "style": "trait"}},
        {"type": "illustration", "props": {"prompt": "a door", "style": "trait"}},
    ]}]}
    cached = tmp_path / "illustrations" / f"{illustration.key('a room', 'argile')}.png"
    cached.parent.mkdir()
    cached.write_bytes(b"png")
    calls = []
    monkeypatch.setattr(illustration, "generate", fake_generate(calls, fail=("a door",)))
    result = pipeline.generate_illustrations(tmp_path, plan)
    assert result == {"generated": 1, "cached": 1, "failed": 1}
    assert all(c[0] != "a room" for c in calls)


def test_the_step_does_nothing_without_illustration_scenes(tmp_path, monkeypatch):
    monkeypatch.setattr(illustration, "generate", lambda *a: (_ for _ in ()).throw(AssertionError("appelé")))
    plan = {"parts": [{"n": 1, "scenes": [{"type": "stamp", "props": {"text": "x"}}]}]}
    assert pipeline.generate_illustrations(tmp_path, plan) == {"generated": 0, "cached": 0, "failed": 0}


def test_produce_reports_the_illustrations_and_copies_them_to_the_part(produce_job, monkeypatch, capsys):
    job, _, _ = produce_job
    plan_with_illustrations(job, ["a quiet room", "a broken gear"])
    calls = []
    monkeypatch.setattr(illustration, "generate", fake_generate(calls, fail=("a broken gear",)))
    assert cli.main(["produce", str(job)]) == 0
    out = capsys.readouterr().out
    assert "Illustrations : 1 générées, 0 en cache, 1 ratées" in out
    name = f"illus-{illustration.key('a quiet room', 'argile')}.png"
    assert (job / "parts" / "01" / name).exists()
    timeline = common.load_json(job / "parts" / "01" / "timeline.json")
    images = [s["props"].get("image") for s in timeline["segments"] if s.get("type") == "illustration"]
    assert images == [name, None]


def test_produce_without_illustrations_prints_no_illustration_line(produce_job, capsys):
    job, _, _ = produce_job
    assert cli.main(["produce", str(job)]) == 0
    assert "Illustrations" not in capsys.readouterr().out


def test_a_late_illustration_redoes_the_part(produce_job, monkeypatch):
    job, _, renders = produce_job
    plan_with_illustrations(job, ["a quiet room", "a broken gear"])
    monkeypatch.setattr(illustration, "generate", fake_generate([], fail=("a quiet room", "a broken gear")))
    assert cli.main(["produce", str(job)]) == 0
    monkeypatch.setattr(illustration, "generate", fake_generate([]))
    assert cli.main(["produce", str(job)]) == 0
    assert renders == [1, 1]


def test_produce_shows_the_illustrations_step_while_it_runs(produce_job, monkeypatch):
    job, _, _ = produce_job
    plan_with_illustrations(job, ["a quiet room", "a broken gear"])
    seen = []
    make = fake_generate([], fail=("a broken gear",))

    def generate(job, prompt, style, seed):
        seen.append(common.load_json(job / "logs" / "en-cours.json")["step"])
        return make(job, prompt, style, seed)

    monkeypatch.setattr(illustration, "generate", generate)
    assert cli.main(["produce", str(job)]) == 0
    assert seen == ["illustrations", "illustrations"]
    progress = (job / "logs" / "progress.log").read_text(encoding="utf-8")
    assert "DÉBUT illustrations" in progress
    assert "OK illustrations : 1 générées, 0 en cache, 1 ratées" in progress


def test_produce_without_illustrations_opens_no_illustrations_step(produce_job):
    job, _, _ = produce_job
    assert cli.main(["produce", str(job)]) == 0
    assert "illustrations" not in (job / "logs" / "progress.log").read_text(encoding="utf-8")


def test_the_render_fingerprint_covers_the_clicks_and_the_faces():
    assert "clic" in pipeline.RENDER_CODE and "face" in pipeline.RENDER_CODE
