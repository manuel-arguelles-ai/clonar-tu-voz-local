"""Utilidades de texto y audio sin dependencias pesadas (probables sin el modelo)."""
from __future__ import annotations

import re
import wave
from pathlib import Path

import numpy as np

_FIN = re.compile(r"(?<=[.!?¡¿…])\s+|\n+")


def partir_texto(texto: str, max_chars: int = 220) -> list[str]:
    """Parte `texto` en trozos de a lo sumo `max_chars`, respetando frases.

    Los modelos TTS se degradan con textos largos; sintetizar por frases y unir
    da mejor resultado y permite regenerar solo un trozo.
    """
    texto = texto.strip()
    if not texto:
        return []
    frases = [f.strip() for f in _FIN.split(texto) if f.strip()]
    trozos: list[str] = []
    actual = ""
    for f in frases:
        while len(f) > max_chars:  # frase enorme: cortar en la última coma/espacio
            corte = max(f.rfind(",", 0, max_chars), f.rfind(" ", 0, max_chars))
            corte = corte if corte > 0 else max_chars
            if actual:
                trozos.append(actual)
                actual = ""
            trozos.append(f[:corte].strip(" ,"))
            f = f[corte:].strip(" ,")
        if actual and len(actual) + 1 + len(f) > max_chars:
            trozos.append(actual)
            actual = f
        else:
            actual = f"{actual} {f}".strip()
    if actual:
        trozos.append(actual)
    return trozos


def unir_audio(partes: list[np.ndarray], sr: int, hueco_s: float = 0.35) -> np.ndarray:
    """Concatena partes mono con un silencio entre ellas."""
    if not partes:
        return np.zeros(0, dtype=np.float32)
    silencio = np.zeros(int(sr * hueco_s), dtype=np.float32)
    salida: list[np.ndarray] = []
    for i, p in enumerate(partes):
        if i:
            salida.append(silencio)
        salida.append(np.asarray(p, dtype=np.float32).reshape(-1))
    return np.concatenate(salida)


def duracion_wav(ruta: str | Path) -> float:
    """Duración en segundos de un WAV (stdlib; no requiere ffmpeg)."""
    with wave.open(str(ruta), "rb") as w:
        return w.getnframes() / float(w.getframerate())


def revisar_referencia(ruta: str | Path) -> list[str]:
    """Devuelve avisos sobre la calidad de la referencia (lista vacía = bien)."""
    ruta = Path(ruta)
    avisos: list[str] = []
    if not ruta.exists():
        return [f"No existe el archivo de referencia: {ruta}"]
    if ruta.suffix.lower() != ".wav":
        return [f"La referencia debe ser .wav (recibido {ruta.suffix}); convierte con ffmpeg: "
                f"ffmpeg -i entrada -ac 1 -ar 24000 ref.wav"]
    try:
        d = duracion_wav(ruta)
    except wave.Error as e:
        return [f"WAV ilegible ({e}). Usa PCM de 16 bits: ffmpeg -i entrada -ac 1 -ar 24000 ref.wav"]
    if d < 5:
        avisos.append(f"Referencia de {d:.1f} s: muy corta; apunta a 8–20 s.")
    elif d > 30:
        avisos.append(f"Referencia de {d:.1f} s: larga; recorta a 8–20 s de voz limpia.")
    return avisos
