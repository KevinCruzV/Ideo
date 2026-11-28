import json
import shutil
import subprocess

import pytest

from ideo import illustration


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("IDEO_HOME", str(tmp_path))
    return tmp_path


def ready_machine(monkeypatch, home):
    monkeypatch.setattr(illustration.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(illustration, "memory_bytes", lambda: 32 * 1024 ** 3)
    exe = illustration.python_path()
    exe.parent.mkdir(parents=True)
    exe.write_text("", encoding="utf-8")
    model = home / "hf" / "models--dhairyashil--FLUX.1-schnell-mflux-4bit"
    model.mkdir(parents=True)
    monkeypatch.setattr(illustration, "model_dir", lambda: model)


def test_capability_possible(home, monkeypatch):
    ready_machine(monkeypatch, home)
    assert illustration.capability() == {"possible": True, "raison": ""}


def test_capability_memory(home, monkeypatch):
    ready_machine(monkeypatch, home)
    monkeypatch.setattr(illustration, "memory_bytes", lambda: 8 * 1024 ** 3)
    result = illustration.capability()
    assert result["possible"] is False
    assert "mémoire" in result["raison"] and "8 Go" in result["raison"] and "24" in result["raison"]


def test_capability_not_apple(home, monkeypatch):
    ready_machine(monkeypatch, home)
    monkeypatch.setattr(illustration.platform, "machine", lambda: "x86_64")
    result = illustration.capability()
    assert result["possible"] is False and "Apple" in result["raison"]


def test_capability_setting_off(home, monkeypatch):
    ready_machine(monkeypatch, home)
    (home / "config.json").write_text(json.dumps({"illustrations": False}), encoding="utf-8")
    result = illustration.capability()
    assert result["possible"] is False and "réglage" in result["raison"]


def test_capability_missing_install(home, monkeypatch):
    ready_machine(monkeypatch, home)
    illustration.python_path().unlink()
    result = illustration.capability()
    assert result["possible"] is False and "setup-images" in result["raison"]


def test_python_path_under_root(home):
    assert illustration.python_path() == home / ".venv-images" / "bin" / "mflux-generate"


def test_key_stable_and_style_dependent():
    assert illustration.key("a cat", "argile") == illustration.key("a cat", "argile")
    assert len(illustration.key("a cat", "argile")) == 16
    assert illustration.key("a cat", "argile") != illustration.key("a cat", "trait")


def test_styles_keys():
    assert set(illustration.STYLES) == {"argile", "trait"}


def test_generate_returns_existing_without_process(tmp_path, monkeypatch):
    out = tmp_path / "illustrations"
    out.mkdir()
    existing = out / f"{illustration.key('p', 'trait')}.png"
    existing.write_bytes(b"png")

    def boom(*a, **k):
        raise AssertionError("no process expected")

    monkeypatch.setattr(subprocess, "run", boom)
    assert illustration.generate(tmp_path, "p", "trait", 3) == existing


def test_generate_two_attempts_then_none(tmp_path, home, monkeypatch):
    calls = []

    def fail(cmd, **kwargs):
        calls.append([str(c) for c in cmd])
        return subprocess.CompletedProcess(cmd, 1)

    monkeypatch.setattr(subprocess, "run", fail)
    assert illustration.generate(tmp_path, "a room", "argile", 10) is None
    assert len(calls) == 2
    seeds = [c[c.index("--seed") + 1] for c in calls]
    assert seeds == ["10", "11"]
    for cmd in calls:
        assert cmd[cmd.index("--prompt") + 1] == f"a room. {illustration.STYLES['argile']}"
    assert (tmp_path / "logs" / "illustrations.log").exists()


def test_generate_success_writes_file(tmp_path, home, monkeypatch):
    monkeypatch.setattr(illustration, "_measure", lambda path: None)
    def ok(cmd, **kwargs):
        cmd = [str(c) for c in cmd]
        out = cmd[cmd.index("--output") + 1]
        with open(out, "wb") as f:
            f.write(b"png")
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", ok)
    path = illustration.generate(tmp_path, "a room", "trait", 1)
    assert path == tmp_path / "illustrations" / f"{illustration.key('a room', 'trait')}.png"
    assert path.read_bytes() == b"png"


def test_generate_second_attempt_succeeds(tmp_path, home, monkeypatch):
    monkeypatch.setattr(illustration, "_measure", lambda path: None)
    state = {"n": 0}

    def flaky(cmd, **kwargs):
        cmd = [str(c) for c in cmd]
        state["n"] += 1
        if state["n"] == 1:
            return subprocess.CompletedProcess(cmd, 1)
        with open(cmd[cmd.index("--output") + 1], "wb") as f:
            f.write(b"png")
        return subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(subprocess, "run", flaky)
    assert illustration.generate(tmp_path, "x", "trait", 5) is not None
    assert state["n"] == 2


def setup_machine(monkeypatch, home, installed, model):
    monkeypatch.setattr(illustration.platform, "machine", lambda: "arm64")
    monkeypatch.setattr(illustration, "capability", lambda: {"possible": True, "raison": ""})
    model_path = home / "hf" / "models--x"
    monkeypatch.setattr(illustration, "model_dir", lambda: model_path)
    if installed:
        for path in (home / ".venv-tools" / "bin" / "python", home / ".venv-tools" / "bin" / "uv",
                     home / ".venv-images" / "bin" / "python", illustration.python_path()):
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("", encoding="utf-8")
    if model:
        model_path.mkdir(parents=True)
    calls = []

    def run(cmd, log, step):
        calls.append(step)
        if illustration.DOWNLOAD_CODE in [str(c) for c in cmd]:
            model_path.mkdir(parents=True, exist_ok=True)

    monkeypatch.setattr(illustration, "_run", run)
    return calls


def test_setup_with_everything_in_place_says_ready_and_still_checks_the_model(home, monkeypatch):
    calls = setup_machine(monkeypatch, home, installed=True, model=True)
    message = illustration.setup()
    assert calls == ["le téléchargement du modèle d'images"]
    assert message.startswith("moteur d'images prêt")


def test_setup_from_scratch_says_installed_and_downloaded(home, monkeypatch):
    calls = setup_machine(monkeypatch, home, installed=False, model=False)
    message = illustration.setup()
    assert calls[-1] == "le téléchargement du modèle d'images" and len(calls) == 5
    assert message.startswith("moteur d'images installé et modèle téléchargé")


def test_setup_with_a_missing_model_says_downloaded(home, monkeypatch):
    calls = setup_machine(monkeypatch, home, installed=True, model=False)
    message = illustration.setup()
    assert calls == ["le téléchargement du modèle d'images"]
    assert message.startswith("moteur d'images installé et modèle téléchargé")


def _fake_png_run(monkeypatch, ffmpeg_calls, stats):
    def run(cmd, **kwargs):
        cmd = [str(c) for c in cmd]
        if "--output" in cmd:
            with open(cmd[cmd.index("--output") + 1], "wb") as f:
                f.write(b"orig")
            return subprocess.CompletedProcess(cmd, 0)
        ffmpeg_calls.append(cmd)
        if "negate" in cmd:
            with open(cmd[-1], "wb") as f:
                f.write(b"inverted")
            return subprocess.CompletedProcess(cmd, 0, "", "")
        return subprocess.CompletedProcess(cmd, stats[0], "", stats[1])

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr(shutil, "which", lambda name: "/usr/bin/ffmpeg")


def test_key_depends_on_style_text(monkeypatch):
    before = illustration.key("a cat", "trait")
    monkeypatch.setitem(illustration.STYLES, "trait", illustration.STYLES["trait"] + " more")
    assert illustration.key("a cat", "trait") != before


def test_trait_style_text():
    assert illustration.STYLES["trait"] == (
        "sober documentary storyboard sketch, thin warm off-white chalk lines on a deep navy black background, "
        "minimal, editorial, muted, a single small warm orange light as the only color accent, generous dark empty space, "
        "no shading, no gradients, no text, no letters, no numbers"
    )


def test_bright_trait_image_is_inverted(tmp_path, home, monkeypatch):
    calls = []
    _fake_png_run(monkeypatch, calls, (0, "lavfi.signalstats.YAVG=200.0\n"))
    path = illustration.generate(tmp_path, "a room", "trait", 1)
    assert path.read_bytes() == b"inverted"
    assert any("negate" in c for c in calls)
    assert not list(path.parent.glob("*.tmp*"))


def test_dark_trait_image_is_kept(tmp_path, home, monkeypatch):
    calls = []
    _fake_png_run(monkeypatch, calls, (0, "lavfi.signalstats.YAVG=20.0\n"))
    path = illustration.generate(tmp_path, "a room", "trait", 1)
    assert path.read_bytes() == b"orig"
    assert not any("negate" in c for c in calls)


def test_threshold_is_forty_five_percent(tmp_path, home, monkeypatch):
    calls = []
    _fake_png_run(monkeypatch, calls, (0, "lavfi.signalstats.YAVG=114.0\n"))
    assert illustration.generate(tmp_path, "a room", "trait", 1).read_bytes() == b"orig"
    _fake_png_run(monkeypatch, calls, (0, "lavfi.signalstats.YAVG=116.0\n"))
    assert illustration.generate(tmp_path, "another", "trait", 1).read_bytes() == b"inverted"


def test_measure_failure_keeps_image(tmp_path, home, monkeypatch):
    calls = []
    _fake_png_run(monkeypatch, calls, (1, ""))
    path = illustration.generate(tmp_path, "a room", "trait", 1)
    assert path.read_bytes() == b"orig"


def test_missing_ffmpeg_keeps_image(tmp_path, home, monkeypatch):
    calls = []
    _fake_png_run(monkeypatch, calls, (0, "lavfi.signalstats.YAVG=250.0\n"))
    monkeypatch.setattr(shutil, "which", lambda name: None)
    assert illustration.generate(tmp_path, "a room", "trait", 1).read_bytes() == b"orig"


def test_clay_image_is_never_measured(tmp_path, home, monkeypatch):
    calls = []
    _fake_png_run(monkeypatch, calls, (0, "lavfi.signalstats.YAVG=250.0\n"))
    path = illustration.generate(tmp_path, "a room", "argile", 1)
    assert path.read_bytes() == b"orig"
    assert calls == []
