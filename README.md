# clonar-tu-voz-local

[![CI](https://github.com/manuel-arguelles-ai/clonar-tu-voz-local/actions/workflows/ci.yml/badge.svg)](https://github.com/manuel-arguelles-ai/clonar-tu-voz-local/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)
![Platforms](https://img.shields.io/badge/macOS%20Apple%20Silicon%20%7C%20Windows%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

🇪🇸 **Español** · 🇺🇸 [English](README.en.md)

**Clona tu propia voz en tu computadora, sin enviar tu audio a ningún servidor, sin cuentas y sin llaves de API.** Grabas unos segundos, escribes un texto y obtienes un WAV con tu voz diciéndolo. Funciona en **macOS (Apple Silicon)**, **Windows** y **Linux**, con el modelo abierto [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) (1.7B, español y otros 9 idiomas).

| | |
|---|---|
| **Privado** | Todo corre en tu equipo. Internet solo se usa **una vez** para descargar el modelo; después funciona sin conexión |
| **Sin llaves** | No necesita cuenta, API key ni tarjeta. Un token de Hugging Face es **opcional** y lo creas tú ([cómo](#llaves-y-cuentas-no-hacen-falta)) |
| **Reproducible** | Misma referencia + texto + semilla = mismo audio (en la misma máquina) |
| **Multiplataforma** | Un backend por sistema con la misma interfaz: **MLX** en Mac, **PyTorch** (CUDA o CPU) en Windows y Linux |
| **Guiones largos** | El texto se parte por frases y se une solo, con silencios naturales entre ellas |
| **Pensado para agentes** | [`AGENTS.md`](AGENTS.md) permite que Claude Code, Codex, Cursor u otro agente te instale y guíe de principio a fin |

## Contenido

[Inicio rápido](#inicio-rápido) · [Cómo grabar una buena referencia](#cómo-grabar-una-buena-referencia) · [Uso](#uso) · [Cómo funciona](#cómo-funciona) · [Requisitos](#requisitos) · [Llaves y cuentas](#llaves-y-cuentas-no-hacen-falta) · [Solución de problemas](#solución-de-problemas) · [Qué está verificado](#qué-está-verificado) · [Uso responsable](#uso-responsable) · [Limitaciones](#limitaciones)

## Inicio rápido

**macOS (Apple Silicon: M1 o posterior)**

```bash
git clone https://github.com/manuel-arguelles-ai/clonar-tu-voz-local.git
cd clonar-tu-voz-local
bash scripts/setup.sh
source .venv/bin/activate
clonar-voz doctor
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/manuel-arguelles-ai/clonar-tu-voz-local.git
cd clonar-tu-voz-local
.\scripts\setup.ps1            # solo CPU (lento)
# .\scripts\setup.ps1 -Cuda    # si tienes GPU NVIDIA (recomendado)
.\.venv\Scripts\Activate.ps1
clonar-voz doctor
```

> Si PowerShell bloquea el script: `Set-ExecutionPolicy -Scope Process Bypass` y vuelve a ejecutarlo.

**Linux:** igual que macOS (`bash scripts/setup.sh`); usa el backend PyTorch.

Después, con tu referencia ([cómo grabarla](#cómo-grabar-una-buena-referencia)):

```bash
clonar-voz clonar --ref refs/ref.wav --ref-texto-archivo refs/ref.txt \
  --texto "Hola, esta es mi voz clonada, funcionando en mi propia computadora." \
  --salida salidas/prueba.wav --consentimiento
```

La **primera vez** descarga el modelo (varios GB, solo una vez). Para un guion largo usa `--texto-archivo guion.txt`.

> **¿Prefieres que lo haga un agente?** Abre tu agente de código en esta carpeta y dile: *«Lee AGENTS.md y ayúdame a instalar y clonar mi voz»*.

## Cómo grabar una buena referencia

La calidad del clon depende **sobre todo** de la referencia, no del modelo.

1. **8 a 20 segundos** de una sola voz: la tuya.
2. Lugar silencioso, sin música ni eco, micrófono cerca. Habla natural y con expresión; leer en tono monótono da un clon monótono.
3. Guarda un **WAV mono**. Si tu grabadora da otro formato (m4a, mp3…), conviértelo:
   ```bash
   ffmpeg -i grabacion.m4a -ac 1 -ar 24000 refs/ref.wav
   ```
   (ffmpeg: `brew install ffmpeg` en Mac · `winget install Gyan.FFmpeg` en Windows.)
4. Escribe en `refs/ref.txt` **exactamente lo que dijiste**, con su puntuación. Un error aquí degrada el resultado.
5. **No** le pases filtros de ruido agresivos: vuelven la voz robótica. Una referencia nasal produce un clon nasal.

La carpeta `refs/` y todo `*.wav` están en `.gitignore`: tu voz no se sube por accidente.

## Uso

```text
clonar-voz doctor                 Comprueba que tu equipo está listo
clonar-voz clonar [opciones]      Sintetiza un texto con tu voz
```

| Opción | Qué hace |
|---|---|
| `--ref` | WAV con tu voz (obligatorio) |
| `--ref-texto` / `--ref-texto-archivo` | Transcripción exacta de la referencia (obligatoria) |
| `--texto` / `--texto-archivo` | Qué debe decir (obligatorio) |
| `--salida` | WAV de salida (defecto `salidas/voz.wav`) |
| `--idioma` | `es` (defecto), `en`, `fr`, `de`, `it`, `pt`, `ja`, `ko`, `ru`, `zh` |
| `--semilla` | Cambia la «toma»: otra semilla da otra entonación (defecto 4) |
| `--backend` | `auto` (defecto), `mlx` o `torch` |
| `--modelo` | Otro modelo (id de Hugging Face o carpeta local) |
| `--max-chars`, `--hueco` | Tamaño de cada trozo de texto y silencio entre trozos |
| `--consentimiento` | **Obligatorio.** Confirmas que la voz es tuya o tienes permiso ([uso responsable](#uso-responsable)) |

## Cómo funciona

```mermaid
flowchart LR
    R["Tu referencia<br/>WAV 8–20 s + transcripción"] --> C
    T["Tu texto"] --> P["Partir por frases"] --> C
    C{"clonar-voz<br/>--backend auto"}
    C -- "Mac Apple Silicon" --> M["MLX<br/>Qwen3-TTS 4-bit"]
    C -- "Windows / Linux" --> X["PyTorch (CUDA o CPU)<br/>Qwen3-TTS"]
    M --> U["Unir trozos<br/>+ silencios"]
    X --> U
    U --> W[("salidas/voz.wav")]
```

| Sistema | Backend | Modelo | Paquete |
|---|---|---|---|
| macOS Apple Silicon | MLX · `mlx-audio` 0.4.1 | `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit` | extra `[mac]` |
| Windows / Linux | PyTorch · `qwen-tts` 0.1.1 | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | extra `[torch]` |

Las dependencias están **fijadas** en [`pyproject.toml`](pyproject.toml) (con `requirements-mac.txt` y `requirements-windows.txt` como atajo) para que la instalación de hoy sea la de mañana.

## Requisitos

| | Mac | Windows / Linux |
|---|---|---|
| Sistema | macOS con **Apple Silicon** (M1+) | Windows 10/11 o Linux x86-64 |
| Python | 3.10 – 3.13 | 3.10 – 3.13 |
| Memoria | **Medido:** pico de 12,3 GB de memoria unificada al sintetizar → 16 GB recomendados (con 8 GB puede usar swap) | GPU NVIDIA con **≥ 8 GB VRAM** (estimado: pesos bf16 ≈ 4,5 GB + activaciones). En CPU: unos 9 GB de RAM (estimado, el modelo se carga en float32) y minutos por frase |
| Disco | **Medido:** modelo 2,2 GB + entorno Python 0,7 GB ≈ **3 GB** | Modelo 4,5 GB (medido en Hugging Face) + entorno: PyTorch CPU ≈ 2 GB, con CUDA ≈ 6 GB (estimado) → **≈ 7 GB CPU / ≈ 11 GB con GPU** |
| Extra | `ffmpeg` (solo para convertir tu grabación) | `ffmpeg` (ídem) |

Mac con procesador Intel: no hay MLX; usa `--backend torch` en CPU (muy lento).

## Llaves y cuentas: no hacen falta

Este proyecto **no incluye ni necesita ninguna llave de API**, y no depende de ningún servicio de pago. Los modelos son públicos.

Lo único opcional es un **token de Hugging Face**, útil si te limitan la velocidad de descarga:

1. Crea una cuenta gratis en <https://huggingface.co>.
2. Ve a <https://huggingface.co/settings/tokens> → *Create new token* → tipo **Read**.
3. Copia `.env.example` a `.env` (Git lo ignora) y pega tu token en `HF_TOKEN=`. O en la terminal: `huggingface-cli login`.

El token es **tuyo**: no lo compartas, no lo pegues en issues ni en chats, y no lo subas a Git.

## Solución de problemas

| Síntoma | Qué hacer |
|---|---|
| `clonar-voz: command not found` | Activa el entorno: `source .venv/bin/activate` (Mac/Linux) o `.\.venv\Scripts\Activate.ps1` (Windows) |
| `pip` no encuentra `mlx-audio` | Necesitas Mac con Apple Silicon y Python 3.10–3.13 (no 3.14) |
| En Windows corre muy lento | Estás en CPU. Reinstala con `.\scripts\setup.ps1 -Cuda` si tienes GPU NVIDIA. `clonar-voz doctor` te dice si ve la GPU |
| `CUDA out of memory` | Cierra otras apps que usen la GPU; el modelo necesita unos 6–8 GB de VRAM (estimación) |
| La voz suena robótica o nasal | Revisa la [referencia](#cómo-grabar-una-buena-referencia); no la filtres |
| Distinto audio en Mac y en Windows | Es normal: la semilla es reproducible dentro de la misma máquina y backend, no entre sistemas |
| Se corta o repite al final | Baja `--max-chars` (p. ej. 150) o cambia `--semilla` |

## Qué está verificado

Honestidad sobre el estado real:

- ✅ **Pruebas unitarias** (partición de texto, unión de audio, validación de la referencia, CLI) en **Windows, macOS y Linux** con Python 3.10 y 3.12, en [CI](.github/workflows/ci.yml).
- ✅ **Clonación real de punta a punta en macOS Apple Silicon** con el backend MLX (ver [resultado](#resultado-de-la-prueba-en-mac)).
- ⚠️ **Backend PyTorch / Windows: implementado según la API oficial de `qwen-tts`, pero la síntesis real no se ha probado todavía** (el CI no descarga el modelo). Si lo pruebas y algo falla, abre un *issue* con el error exacto y tu GPU, **sin adjuntar audios ni llaves**.

### Resultado de la prueba en Mac

Prueba real con el backend MLX (Mac Apple Silicon, Python 3.12, `mlx-audio` 0.4.1, modelo 4-bit), con una referencia de 11 s y la frase «Hola, esta es una prueba de clonación de voz local. Funciona sin enviar nada a internet.»:

| Medida | Resultado |
|---|---|
| Audio generado | 5,68 s, 24 kHz mono, pico 0,53 (sin recorte) |
| Tiempo total con el modelo ya descargado | 13,6 s |
| Reproducibilidad | dos corridas con la misma semilla dieron **el mismo SHA-256** |
| Calidad percibida | no medida automáticamente: la valida tu oído, no una métrica |

## Uso responsable

Clona **solo tu voz** o la de alguien que te dio permiso explícito. No suplantes, no engañes, y avisa cuando publiques audio generado («voz clonada con IA»). El audio no lleva marca de agua incrustada, así que la transparencia depende de ti. Detalle en [`ETICA.md`](ETICA.md).

## Limitaciones

- Calidad ligada a la referencia; un clon no replica emociones que la referencia no muestra.
- El modelo no inserta marca de agua en el audio.
- 4-bit en Mac es una cuantización: ligera pérdida frente al modelo completo de PyTorch.
- Textos muy largos se parten por frases; la entonación entre trozos puede variar un poco.
- Qwen3-TTS tiene su propia licencia: revísala en su repositorio antes de uso comercial.

## Licencia y autoría

MIT. Autor: Manuel Argüelles. Modelo: [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) (Alibaba Qwen Team). Backend Mac: [mlx-audio](https://github.com/Blaizzy/mlx-audio).
