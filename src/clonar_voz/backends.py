"""Backends de síntesis. Se importan de forma perezosa: cada uno trae sus propias dependencias."""
from __future__ import annotations

import platform
import sys
from typing import Protocol

import numpy as np

MODELO_MLX = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit"
MODELO_TORCH = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"

# Nombre del idioma por código corto, para cada backend.
IDIOMAS = {"es": "Spanish", "en": "English", "zh": "Chinese", "fr": "French",
           "de": "German", "it": "Italian", "pt": "Portuguese", "ja": "Japanese", "ko": "Korean",
           "ru": "Russian"}


class Backend(Protocol):
    nombre: str

    def sintetizar(self, texto: str, ref: str, ref_texto: str, idioma: str, semilla: int
                   ) -> tuple[np.ndarray, int]: ...


def es_mac_apple_silicon() -> bool:
    return sys.platform == "darwin" and platform.machine() == "arm64"


def elegir_backend_auto() -> str:
    """mlx en Mac Apple Silicon; torch en cualquier otro caso."""
    return "mlx" if es_mac_apple_silicon() else "torch"


class BackendMLX:
    nombre = "mlx"

    def __init__(self, modelo: str | None = None):
        if not es_mac_apple_silicon():
            raise RuntimeError("El backend 'mlx' solo funciona en Mac con Apple Silicon. "
                               "Usa --backend torch.")
        try:
            from mlx_audio.tts.utils import load
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("Falta mlx-audio. Ejecuta: pip install -e '.[mac]'") from e
        self.modelo = load(modelo or MODELO_MLX)

    def sintetizar(self, texto, ref, ref_texto, idioma, semilla):
        import mlx.core as mx
        mx.random.seed(semilla)
        partes = []
        sr = getattr(self.modelo, "sample_rate", 24000)
        for r in self.modelo.generate(text=texto, ref_audio=ref, ref_text=ref_texto,
                                      lang_code=idioma, verbose=False):
            partes.append(np.array(r.audio, dtype=np.float32).reshape(-1))
            sr = getattr(r, "sample_rate", sr)
        return np.concatenate(partes), int(sr)


class BackendTorch:
    nombre = "torch"

    def __init__(self, modelo: str | None = None):
        try:
            import torch
            from qwen_tts import Qwen3TTSModel
        except ImportError as e:  # pragma: no cover
            raise RuntimeError("Faltan torch/qwen-tts. Ejecuta: pip install -e '.[torch]'") from e
        self.torch = torch
        if torch.cuda.is_available():
            dispositivo, dtype = "cuda:0", torch.bfloat16
        else:
            dispositivo, dtype = "cpu", torch.float32
        print(f"[torch] dispositivo: {dispositivo}"
              + ("  (en CPU es lento: espera minutos por frase)" if dispositivo == "cpu" else ""),
              file=sys.stderr)
        self.modelo = Qwen3TTSModel.from_pretrained(modelo or MODELO_TORCH,
                                                    device_map=dispositivo, dtype=dtype)

    def sintetizar(self, texto, ref, ref_texto, idioma, semilla):
        self.torch.manual_seed(semilla)
        if self.torch.cuda.is_available():
            self.torch.cuda.manual_seed_all(semilla)
        wavs, sr = self.modelo.generate_voice_clone(
            text=texto, language=IDIOMAS.get(idioma, idioma),
            ref_audio=ref, ref_text=ref_texto)
        return np.asarray(wavs[0], dtype=np.float32).reshape(-1), int(sr)


def crear(nombre: str, modelo: str | None = None) -> Backend:
    if nombre == "auto":
        nombre = elegir_backend_auto()
    if nombre == "mlx":
        return BackendMLX(modelo)
    if nombre == "torch":
        return BackendTorch(modelo)
    raise ValueError(f"Backend desconocido: {nombre}")
