# clonar-tu-voz-local

[![CI](https://github.com/manuel-arguelles-ai/clonar-tu-voz-local/actions/workflows/ci.yml/badge.svg)](https://github.com/manuel-arguelles-ai/clonar-tu-voz-local/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%E2%80%933.13-blue)
![Platforms](https://img.shields.io/badge/macOS%20Apple%20Silicon%20%7C%20Windows%20%7C%20Linux-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

🇪🇸 [Español](README.md) · 🇺🇸 **English**

**Clone your own voice on your own computer — no audio sent to any server, no accounts, no API keys.** Record a few seconds, write some text, get a WAV of your voice saying it. Works on **macOS (Apple Silicon)**, **Windows** and **Linux**, using the open [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) model (1.7B, Spanish plus 9 other languages).

| | |
|---|---|
| **Private** | Everything runs locally. The network is used **once**, to download the model; afterwards it works offline |
| **Keyless** | No account, API key or credit card. A Hugging Face token is **optional** and you create it yourself ([how](#keys-and-accounts-none-required)) |
| **Reproducible** | Same reference + text + seed = same audio (on the same machine) |
| **Cross-platform** | One backend per OS behind the same interface: **MLX** on Mac, **PyTorch** (CUDA or CPU) on Windows and Linux |
| **Long scripts** | Text is split by sentence and stitched back with natural pauses |
| **Agent-ready** | [`AGENTS.md`](AGENTS.md) lets Claude Code, Codex, Cursor or any coding agent install and guide you end to end |

## Contents

[Quick start](#quick-start) · [Recording a good reference](#recording-a-good-reference) · [Usage](#usage) · [How it works](#how-it-works) · [Requirements](#requirements) · [Keys and accounts](#keys-and-accounts-none-required) · [Troubleshooting](#troubleshooting) · [What is verified](#what-is-verified) · [Responsible use](#responsible-use) · [Limitations](#limitations)

## Quick start

**macOS (Apple Silicon: M1 or later)**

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
.\scripts\setup.ps1            # CPU only (slow)
# .\scripts\setup.ps1 -Cuda    # NVIDIA GPU (recommended)
.\.venv\Scripts\Activate.ps1
clonar-voz doctor
```

> If PowerShell blocks the script: `Set-ExecutionPolicy -Scope Process Bypass`, then run it again.

**Linux:** same as macOS (`bash scripts/setup.sh`); uses the PyTorch backend.

Then, with your reference ([how to record it](#recording-a-good-reference)):

```bash
clonar-voz clonar --ref refs/ref.wav --ref-texto-archivo refs/ref.txt \
  --texto "Hello, this is my cloned voice running on my own computer." \
  --idioma en --salida salidas/test.wav --consentimiento
```

The **first run** downloads the model (several GB, once). For long scripts use `--texto-archivo script.txt`.

> **Prefer an agent to do it?** Open your coding agent in this folder and say: *"Read AGENTS.md and help me install this and clone my voice."*

> CLI flags are in Spanish (`--texto`, `--salida`, `--consentimiento`…) because that is the project's primary audience; the table below translates them.

## Recording a good reference

Clone quality depends **mostly on the reference**, not on the model.

1. **8 to 20 seconds** of a single voice: yours.
2. Quiet room, no music or echo, microphone close. Speak naturally and expressively; a monotone reference yields a monotone clone.
3. Save a **mono WAV**. For other formats (m4a, mp3…), convert:
   ```bash
   ffmpeg -i recording.m4a -ac 1 -ar 24000 refs/ref.wav
   ```
   (ffmpeg: `brew install ffmpeg` on Mac · `winget install Gyan.FFmpeg` on Windows.)
4. Write in `refs/ref.txt` **exactly what you said**, punctuation included. Errors here degrade the result.
5. **Don't** apply aggressive noise reduction: it makes the voice robotic. A nasal reference produces a nasal clone.

`refs/` and every `*.wav` are in `.gitignore`, so your voice isn't committed by accident.

## Usage

```text
clonar-voz doctor                 Check your machine is ready
clonar-voz clonar [options]       Synthesize text with your voice
```

| Option | Meaning |
|---|---|
| `--ref` | WAV with your voice (required) |
| `--ref-texto` / `--ref-texto-archivo` | Exact transcript of the reference, inline or file (required) |
| `--texto` / `--texto-archivo` | What it should say, inline or file (required) |
| `--salida` | Output WAV (default `salidas/voz.wav`) |
| `--idioma` | `es` (default), `en`, `fr`, `de`, `it`, `pt`, `ja`, `ko`, `ru`, `zh` |
| `--semilla` | Changes the "take": another seed gives different intonation (default 4) |
| `--backend` | `auto` (default), `mlx` or `torch` |
| `--modelo` | Another model (Hugging Face id or local folder) |
| `--max-chars`, `--hueco` | Max size of each text chunk, and silence between chunks |
| `--consentimiento` | **Required.** You confirm the voice is yours or you have permission ([responsible use](#responsible-use)) |

## How it works

```mermaid
flowchart LR
    R["Your reference<br/>WAV 8–20 s + transcript"] --> C
    T["Your text"] --> P["Split by sentence"] --> C
    C{"clonar-voz<br/>--backend auto"}
    C -- "Apple Silicon Mac" --> M["MLX<br/>Qwen3-TTS 4-bit"]
    C -- "Windows / Linux" --> X["PyTorch (CUDA or CPU)<br/>Qwen3-TTS"]
    M --> U["Stitch chunks<br/>+ pauses"]
    X --> U
    U --> W[("salidas/voz.wav")]
```

| OS | Backend | Model | Package |
|---|---|---|---|
| macOS Apple Silicon | MLX · `mlx-audio` 0.4.1 | `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit` | extra `[mac]` |
| Windows / Linux | PyTorch · `qwen-tts` 0.1.1 | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | extra `[torch]` |

Dependencies are **pinned** in [`pyproject.toml`](pyproject.toml) (`requirements-mac.txt` and `requirements-windows.txt` are shortcuts), so today's install is tomorrow's install.

## Requirements

| | Mac | Windows / Linux |
|---|---|---|
| OS | macOS with **Apple Silicon** (M1+) | Windows 10/11 or x86-64 Linux |
| Python | 3.10 – 3.13 | 3.10 – 3.13 |
| Memory | **Measured:** 12.3 GB peak unified memory while synthesizing → 16 GB recommended (8 GB may swap) | NVIDIA GPU with **≥ 8 GB VRAM** (estimated: bf16 weights ≈ 4.5 GB + activations). On CPU: about 9 GB RAM (estimated, model loads in float32) and minutes per sentence |
| Disk | **Measured:** model 2.2 GB + Python env 0.7 GB ≈ **3 GB** | Model 4.5 GB (measured on Hugging Face) + env: PyTorch CPU ≈ 2 GB, with CUDA ≈ 6 GB (estimated) → **≈ 7 GB CPU / ≈ 11 GB with GPU** |
| Extra | `ffmpeg` (only to convert your recording) | `ffmpeg` (same) |

Intel Macs have no MLX: use `--backend torch` on CPU (very slow).

## Keys and accounts: none required

This project **ships with and needs no API key**, and depends on no paid service. The models are public.

The only optional item is a **Hugging Face token**, useful if downloads get rate-limited:

1. Create a free account at <https://huggingface.co>.
2. Go to <https://huggingface.co/settings/tokens> → *Create new token* → type **Read**.
3. Copy `.env.example` to `.env` (git-ignored) and paste the token after `HF_TOKEN=`. Or run `huggingface-cli login`.

The token is **yours**: never share it, paste it in issues or chats, or commit it.

## Troubleshooting

| Symptom | What to do |
|---|---|
| `clonar-voz: command not found` | Activate the environment: `source .venv/bin/activate` (Mac/Linux) or `.\.venv\Scripts\Activate.ps1` (Windows) |
| `pip` can't find `mlx-audio` | You need an Apple Silicon Mac and Python 3.10–3.13 (not 3.14) |
| Very slow on Windows | You are on CPU. Reinstall with `.\scripts\setup.ps1 -Cuda` if you have an NVIDIA GPU. `clonar-voz doctor` reports whether the GPU is visible |
| `CUDA out of memory` | Close other GPU apps; the model needs roughly 6–8 GB VRAM (estimate) |
| Robotic or nasal voice | Check your [reference](#recording-a-good-reference); don't filter it |
| Different audio on Mac vs Windows | Expected: the seed is reproducible within the same machine and backend, not across systems |
| Cuts off or repeats at the end | Lower `--max-chars` (e.g. 150) or change `--semilla` |

## What is verified

- ✅ **Unit tests** (text splitting, audio stitching, reference validation, CLI) on **Windows, macOS and Linux**, Python 3.10 and 3.12, in [CI](.github/workflows/ci.yml).
- ✅ **Real end-to-end cloning on Apple Silicon macOS** with the MLX backend (see [result](#result-of-the-mac-test)).
- ⚠️ **PyTorch backend / Windows: implemented against the official `qwen-tts` API, but real synthesis has not been tested yet** (CI does not download the model). If you try it and it fails, open an issue with the exact error and your GPU, **without attaching audio or keys**.

### Result of the Mac test

Real run with the MLX backend (Apple Silicon Mac, Python 3.12, `mlx-audio` 0.4.1, 4-bit model), an 11 s reference and the sentence "Hola, esta es una prueba de clonación de voz local. Funciona sin enviar nada a internet.":

| Measure | Result |
|---|---|
| Generated audio | 5.68 s, 24 kHz mono, peak 0.53 (no clipping) |
| Total time with the model already downloaded | 13.6 s |
| Reproducibility | two runs with the same seed produced **the same SHA-256** |
| Perceived quality | not measured automatically: judge it by ear, not by metric |

## Responsible use

Clone **only your own voice**, or one whose owner gave explicit permission. No impersonation or deception, and disclose when you publish generated audio ("AI-cloned voice"). Output has no embedded watermark, so transparency is up to you. See [`ETICA.md`](ETICA.md).

## Limitations

- Quality is tied to the reference; a clone can't reproduce emotions the reference doesn't show.
- The model embeds no watermark in the audio.
- 4-bit on Mac is a quantization: slight loss versus the full PyTorch model.
- Very long texts are split by sentence; intonation between chunks may vary slightly.
- Qwen3-TTS has its own license: check it in its repository before commercial use.

## License and credits

MIT. Author: Manuel Argüelles. Model: [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) (Alibaba Qwen Team). Mac backend: [mlx-audio](https://github.com/Blaizzy/mlx-audio).
