import hashlib
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

from ideo import assemble, common, config

MODEL_REPO = "dhairyashil/FLUX.1-schnell-mflux-4bit"
MFLUX_VERSION = "0.24.0"
MIN_MEMORY_GB = 24
WIDTH = 768
HEIGHT = 1344
STEPS = 4
BRIGHT_LIMIT = 0.45
YAVG = re.compile(r"YAVG=([\d.]+)")
TIMEOUT_SECONDS = 600

STYLES = {
    "argile": "3D render documentary reconstruction, all people are smooth matte grey clay mannequins with completely blank featureless faces, no eyes, no nose, no mouth, monochrome dark blue-grey palette, a single warm orange lamp as the only light source, soft volumetric haze, shallow depth of field, cinematic low key lighting, quiet and sober mood, no text",
    "trait": "sober documentary storyboard sketch, thin warm off-white chalk lines on a deep navy black background, minimal, editorial, muted, a single small warm orange light as the only color accent, generous dark empty space, no shading, no gradients, no text, no letters, no numbers",
}

DOWNLOAD_CODE = """
import sys
from huggingface_hub import snapshot_download
snapshot_download(repo_id=sys.argv[1])
"""


def python_path() -> Path:
    return common._root() / ".venv-images" / "bin" / "mflux-generate"


def model_dir() -> Path:
    return Path.home() / ".cache" / "huggingface" / "hub" / ("models--" + MODEL_REPO.replace("/", "--"))


def memory_bytes() -> int:
    try:
        out = subprocess.run(["sysctl", "-n", "hw.memsize"], capture_output=True, text=True, timeout=10)
        return int(out.stdout.strip())
    except (OSError, ValueError, subprocess.SubprocessError):
        return 0


def capability() -> dict:
    reasons = []
    if not config.illustrations_enabled():
        reasons.append("désactivé par le réglage « illustrations » de config.json")
    if platform.machine() != "arm64":
        reasons.append("il faut un Mac à puce Apple")
    gigabytes = memory_bytes() // 1024 ** 3
    if gigabytes < MIN_MEMORY_GB:
        reasons.append(f"mémoire de {gigabytes} Go, il en faut {MIN_MEMORY_GB}")
    if not python_path().exists() or not model_dir().exists():
        reasons.append("moteur d'images à installer avec « python -m ideo setup-images »")
    return {"possible": not reasons, "raison": "; ".join(reasons)}


def key(prompt: str, style: str) -> str:
    return hashlib.sha256(f"{style}|{STYLES[style]}|{prompt}".encode("utf-8")).hexdigest()[:16]


def _attempt(prompt: str, style: str, seed: int, target: Path, log: Path) -> bool:
    tmp = target.with_name(target.stem + ".tmp.png")
    cmd = [str(python_path()), "--model", MODEL_REPO, "--base-model", "schnell", "--steps", str(STEPS),
           "--width", str(WIDTH), "--height", str(HEIGHT), "--seed", str(seed),
           "--prompt", f"{prompt}. {STYLES[style]}", "--output", str(tmp)]
    with log.open("ab") as f:
        f.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} seed {seed} {target.name}\n".encode("utf-8"))
        f.flush()
        try:
            done = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                                  timeout=TIMEOUT_SECONDS)
        except (OSError, subprocess.SubprocessError) as err:
            f.write(f"échec : {err}\n".encode("utf-8"))
            return False
        if done.returncode != 0 or not tmp.exists() or tmp.stat().st_size == 0:
            f.write(f"échec : code {done.returncode}\n".encode("utf-8"))
            tmp.unlink(missing_ok=True)
            return False
    tmp.replace(target)
    return True


def _measure(path: Path) -> float | None:
    try:
        done = subprocess.run(
            [assemble._ffmpeg(), "-nostdin", "-hide_banner", "-nostats", "-i", str(path), "-vf",
             "signalstats,metadata=print:key=lavfi.signalstats.YAVG", "-f", "null", "-"],
            capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        values = [float(v) for v in YAVG.findall(done.stderr)]
    except (OSError, ValueError, subprocess.SubprocessError, common.IdeoError):
        return None
    if done.returncode != 0 or not values:
        return None
    return sum(values) / len(values) / 255


def _invert(path: Path, log: Path) -> None:
    tmp = path.with_name(path.stem + ".inv.tmp.png")
    try:
        done = subprocess.run(
            [assemble._ffmpeg(), "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-i", str(path),
             "-vf", "negate", str(tmp)],
            capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60)
        if done.returncode == 0 and tmp.exists() and tmp.stat().st_size > 0:
            tmp.replace(path)
            with log.open("ab") as f:
                f.write(f"image claire inversée : {path.name}\n".encode("utf-8"))
    except (OSError, subprocess.SubprocessError, common.IdeoError):
        pass
    finally:
        tmp.unlink(missing_ok=True)


def _fit_dark(path: Path, log: Path) -> None:
    luminance = _measure(path)
    if luminance is not None and luminance > BRIGHT_LIMIT:
        _invert(path, log)


def generate(job: Path, prompt: str, style: str, seed: int) -> Path | None:
    job = Path(job)
    target = job / "illustrations" / f"{key(prompt, style)}.png"
    if target.exists():
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    log = job / "logs" / "illustrations.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    for attempt_seed in (seed, seed + 1):
        if _attempt(prompt, style, attempt_seed, target, log):
            if style == "trait":
                _fit_dark(target, log)
            return target
    return None


def _run(cmd: list, log: Path, step: str) -> None:
    try:
        common.run([str(c) for c in cmd], log)
    except common.IdeoError as err:
        raise common.IdeoError(
            f"{step} a échoué ({err}). Vérifie la connexion internet puis relance « python -m ideo setup-images »."
        ) from err


def setup() -> str:
    if platform.machine() != "arm64":
        raise common.IdeoError("les illustrations demandent un Mac à puce Apple. La vidéo se fait sans illustrations.")
    start = time.time()
    root = common._root()
    log = root / "logs" / "setup-images.log"
    log.parent.mkdir(parents=True, exist_ok=True)
    env = root / ".venv-images"
    tools = root / ".venv-tools"
    steps = [
        (tools / "bin" / "python", [sys.executable, "-m", "venv", tools], "la création de l'outil d'installation"),
        (tools / "bin" / "uv", [tools / "bin" / "pip", "install", "-q", "uv"], "l'installation de uv"),
        (env / "bin" / "python", [tools / "bin" / "uv", "venv", "--python", "3.11", env], "la création de l'environnement d'images"),
        (python_path(), [tools / "bin" / "uv", "pip", "install", "--python", env / "bin" / "python", f"mflux=={MFLUX_VERSION}"],
         "l'installation de mflux"),
    ]
    fresh = not model_dir().exists()
    for target, cmd, step in steps:
        if not target.exists():
            fresh = True
            _run(cmd, log, step)
    _run([env / "bin" / "python", "-c", DOWNLOAD_CODE, MODEL_REPO], log, "le téléchargement du modèle d'images")
    state = capability()
    if not state["possible"]:
        raise common.IdeoError(f"installation terminée mais les illustrations restent impossibles : {state['raison']}")
    seconds = round(time.time() - start)
    return f"moteur d'images installé et modèle téléchargé ({seconds} s)" if fresh else f"moteur d'images prêt ({seconds} s)"
