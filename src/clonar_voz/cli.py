"""CLI: `clonar-voz doctor` y `clonar-voz clonar`."""
from __future__ import annotations

import argparse
import importlib.util
import platform
import shutil
import sys
from pathlib import Path

import soundfile as sf

from . import __version__
from .backends import IDIOMAS, crear, elegir_backend_auto
from .textos import partir_texto, revisar_referencia, unir_audio

AVISO_CONSENTIMIENTO = (
    "Clona SOLO tu propia voz o la de alguien que te dio permiso explícito.\n"
    "Si publicas el resultado, indica que es voz generada con IA. Ver ETICA.md."
)


def _modulo(nombre: str) -> bool:
    try:
        return importlib.util.find_spec(nombre) is not None
    except (ImportError, ValueError):
        return False


def cmd_doctor(_: argparse.Namespace) -> int:
    ok = True

    def linea(bien: bool, texto: str, ayuda: str = "") -> None:
        nonlocal ok
        print(("  [OK]  " if bien else "  [!!]  ") + texto + ("" if bien or not ayuda else f"\n         → {ayuda}"))
        ok = ok and bien

    print(f"clonar-tu-voz-local {__version__} · {platform.system()} {platform.machine()} · "
          f"Python {platform.python_version()}")
    py_ok = (3, 10) <= sys.version_info[:2] <= (3, 13)
    linea(py_ok, f"Python {platform.python_version()} (se necesita 3.10 a 3.13)",
          "Instala Python 3.12 (python.org o `uv python install 3.12`).")
    backend = elegir_backend_auto()
    print(f"  Backend recomendado para esta máquina: {backend}")
    if backend == "mlx":
        linea(_modulo("mlx_audio"), "mlx-audio instalado", "pip install -e '.[mac]'")
    else:
        linea(_modulo("qwen_tts"), "qwen-tts instalado", "pip install -e '.[torch]'")
        if _modulo("torch"):
            import torch
            cuda = torch.cuda.is_available()
            print(f"  [{'OK' if cuda else '..'}]  GPU CUDA: {'sí' if cuda else 'no (funcionará en CPU, muy lento)'}")
    linea(shutil.which("ffmpeg") is not None, "ffmpeg disponible (solo para convertir tu grabación a WAV)",
          "Mac: brew install ffmpeg · Windows: winget install Gyan.FFmpeg")
    print("\nTodo listo." if ok else "\nHay puntos por resolver (arriba, marcados con [!!]).")
    return 0 if ok else 1


def cmd_clonar(a: argparse.Namespace) -> int:
    if not a.consentimiento:
        print(AVISO_CONSENTIMIENTO + "\n\nAñade --consentimiento para confirmar que cumples esto.", file=sys.stderr)
        return 2
    texto = Path(a.texto_archivo).read_text(encoding="utf-8") if a.texto_archivo else a.texto
    if not texto or not texto.strip():
        print("Falta el texto: usa --texto \"...\" o --texto-archivo guion.txt", file=sys.stderr)
        return 2
    ref_texto = Path(a.ref_texto_archivo).read_text(encoding="utf-8").strip() if a.ref_texto_archivo else a.ref_texto
    if not ref_texto:
        print("Falta la transcripción EXACTA de tu referencia: --ref-texto \"...\" o --ref-texto-archivo ref.txt",
              file=sys.stderr)
        return 2
    avisos = revisar_referencia(a.ref)
    for v in avisos:
        print(f"[aviso] {v}", file=sys.stderr)
    if avisos and not Path(a.ref).exists():
        return 2
    trozos = partir_texto(texto, a.max_chars)
    print(f"{len(trozos)} trozo(s) · backend {a.backend} · semilla {a.semilla}", file=sys.stderr)
    backend = crear(a.backend, a.modelo)
    partes, sr = [], 24000
    for i, t in enumerate(trozos, 1):
        print(f"  [{i}/{len(trozos)}] {t[:60]}{'…' if len(t) > 60 else ''}", file=sys.stderr)
        audio, sr = backend.sintetizar(t, a.ref, ref_texto, a.idioma, a.semilla)
        partes.append(audio)
    salida = Path(a.salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    sf.write(str(salida), unir_audio(partes, sr, a.hueco), sr)
    print(f"Listo: {salida}  (voz generada con IA: indícalo si lo publicas)", file=sys.stderr)
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="clonar-voz", description="Clona tu voz en local con Qwen3-TTS.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor", help="Comprueba que tu máquina está lista").set_defaults(fn=cmd_doctor)

    c = sub.add_parser("clonar", help="Sintetiza un texto con tu voz")
    c.add_argument("--ref", required=True, help="WAV con tu voz (8–20 s, limpio)")
    g = c.add_mutually_exclusive_group()
    g.add_argument("--ref-texto", help="Transcripción exacta de la referencia")
    g.add_argument("--ref-texto-archivo", help="Archivo .txt con esa transcripción")
    t = c.add_mutually_exclusive_group()
    t.add_argument("--texto", help="Texto a decir")
    t.add_argument("--texto-archivo", help="Archivo .txt con el texto a decir")
    c.add_argument("--salida", default="salidas/voz.wav", help="WAV de salida (defecto: salidas/voz.wav)")
    c.add_argument("--idioma", default="es", choices=sorted(IDIOMAS), help="Idioma del texto (defecto: es)")
    c.add_argument("--semilla", type=int, default=4, help="Misma semilla + referencia + texto = mismo audio")
    c.add_argument("--backend", default="auto", choices=["auto", "mlx", "torch"])
    c.add_argument("--modelo", help="Otro modelo (id de Hugging Face o carpeta local)")
    c.add_argument("--max-chars", type=int, default=220, help="Tamaño máximo de cada trozo de texto")
    c.add_argument("--hueco", type=float, default=0.35, help="Silencio entre trozos, en segundos")
    c.add_argument("--consentimiento", action="store_true",
                   help="Confirmo que la voz es mía o tengo permiso explícito (ver ETICA.md)")
    c.set_defaults(fn=cmd_clonar)

    a = p.parse_args(argv)
    return a.fn(a)


if __name__ == "__main__":
    raise SystemExit(main())
