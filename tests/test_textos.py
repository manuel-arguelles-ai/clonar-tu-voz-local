import wave
from pathlib import Path

import numpy as np

from clonar_voz.textos import duracion_wav, partir_texto, revisar_referencia, unir_audio


def _wav(ruta: Path, segundos: float, sr: int = 24000):
    with wave.open(str(ruta), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
        w.writeframes(b"\x00\x00" * int(sr * segundos))


def test_partir_respeta_frases_y_limite():
    t = "Hola, soy yo. ¿Cómo estás? Esto es una prueba larga " + "palabra " * 60 + "fin."
    trozos = partir_texto(t, 80)
    assert all(len(x) <= 80 for x in trozos)
    assert trozos[0].startswith("Hola, soy yo.")


def test_partir_vacio():
    assert partir_texto("   ") == []


def test_unir_inserta_silencio():
    a = np.ones(100, dtype=np.float32)
    out = unir_audio([a, a], 1000, hueco_s=0.1)
    assert len(out) == 100 + 100 + 100


def test_referencia_corta_avisa(tmp_path):
    p = tmp_path / "r.wav"; _wav(p, 2)
    assert abs(duracion_wav(p) - 2) < 0.01
    assert any("corta" in v for v in revisar_referencia(p))


def test_referencia_buena(tmp_path):
    p = tmp_path / "r.wav"; _wav(p, 10)
    assert revisar_referencia(p) == []


def test_referencia_no_wav(tmp_path):
    p = tmp_path / "r.mp3"; p.write_bytes(b"x")
    assert "ffmpeg" in revisar_referencia(p)[0]


def test_referencia_inexistente(tmp_path):
    assert "No existe" in revisar_referencia(tmp_path / "no.wav")[0]
