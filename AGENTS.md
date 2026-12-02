# AGENTS.md — handoff para agentes de código

Este archivo es para ti, agente (Claude Code, Codex, Cursor, Copilot, etc.). Léelo completo antes de tocar nada. Tu trabajo puede ser **(A) ayudar a una persona a instalar y clonar su voz** o **(B) modificar el repositorio**.

## Qué es
CLI en Python que clona la voz de la persona **100 % en local** con Qwen3-TTS (12 Hz, 1.7B, modelo *Base*). Dos backends con la misma interfaz:

| Sistema | Backend | Modelo | Extra de pip |
|---|---|---|---|
| macOS Apple Silicon (M1+) | `mlx` (mlx-audio 0.4.1) | `mlx-community/Qwen3-TTS-12Hz-1.7B-Base-4bit` | `.[mac]` |
| Windows, Linux (y Mac Intel) | `torch` (qwen-tts 0.1.1) | `Qwen/Qwen3-TTS-12Hz-1.7B-Base` | `.[torch]` |

`--backend auto` (defecto) elige según la máquina. **Mac Intel no tiene MLX**: va por `torch` en CPU (muy lento).

## Reglas duras (no negociables)
1. **Nunca pongas llaves, tokens, rutas personales ni datos de nadie en el repo**, ni en commits, issues, PRs o logs. No hay ninguna llave del autor en este proyecto y no debe haberla.
2. **No hace falta ninguna cuenta ni API key** para usar la herramienta: los modelos son públicos. Lo único opcional es un `HF_TOKEN` de Hugging Face (descargas más rápidas). **Lo crea la persona usuaria**, en https://huggingface.co/settings/tokens (permiso *Read*), y lo pone en un `.env` local (ver `.env.example`). Tú **no lo inventes, no lo pidas pegado en el chat si hay otra vía, y nunca lo imprimas ni lo commitees**. Si algo nuevo exigiera una llave, documenta en `README.md`, `README.en.md` y aquí qué crear, dónde y con qué permisos mínimos.
3. **Voz = dato personal y consentimiento.** Clona solo la voz de la persona que te lo pide y que confirma que es suya o tiene permiso. No hagas `git add` de `*.wav`/`refs/`/`salidas/` (el `.gitignore` los excluye; no lo debilites). Ver `ETICA.md`. Mantén el flag `--consentimiento`.
4. **Local por diseño.** No añadas llamadas a servicios de TTS en la nube ni telemetría.
5. **Sin atribuciones de IA** en commits ni PRs (sin `Co-Authored-By`, sin «Generated with…»): el autor visible es quien commitea.

## (A) Flujo para ayudar a una persona a clonar su voz
1. **Detecta el sistema**: `uname -sm` (Mac/Linux) o `$PSVersionTable` / `systeminfo` (Windows).
2. **Instala**:
   - Mac/Linux: `bash scripts/setup.sh` · Windows PowerShell: `.\scripts\setup.ps1` (añade `-Cuda` si tiene GPU NVIDIA; confírmalo con `nvidia-smi`).
   - Python soportado: **3.10–3.13** (no 3.14). Si no lo tiene: `brew install python@3.12` / `winget install Python.Python.3.12`.
3. **Activa el entorno** (`source .venv/bin/activate` / `.\.venv\Scripts\Activate.ps1`) y corre **`clonar-voz doctor`**. Resuelve cada `[!!]` antes de seguir.
4. **Ayúdale a grabar la referencia** (esto decide el 80 % de la calidad):
   - 8–20 s, una sola voz, sin música, sin eco, micrófono cerca, ritmo natural y expresivo (no leer monótono).
   - Debe ser **WAV mono**. Si tiene otro formato: `ffmpeg -i entrada.m4a -ac 1 -ar 24000 refs/ref.wav`.
   - Necesita la **transcripción exacta** de lo que dijo (`refs/ref.txt`), con puntuación. Un error en la transcripción degrada el clon.
   - **No** limpies el audio con filtros de ruido agresivos (p. ej. `afftdn`): vuelven la voz robótica. Una referencia nasal da un clon nasal.
5. **Clona**:
   ```bash
   clonar-voz clonar --ref refs/ref.wav --ref-texto-archivo refs/ref.txt \
     --texto "Hola, esta es mi voz clonada." --salida salidas/prueba.wav --consentimiento
   ```
   Para guiones largos: `--texto-archivo guion.txt` (se parte por frases y se une solo).
6. **Verifica de oído con la persona**, no solo con métricas. Si suena mal: otra `--semilla` (misma semilla + referencia + texto = mismo audio), mejor referencia, o texto más corto.
7. Recuérdale declarar «voz generada con IA» si publica.

### Primera ejecución
Descarga el modelo (~1–3 GB según backend) a la caché de Hugging Face; necesita internet **solo esa vez**. Después funciona offline. En `torch` sin GPU es muy lento (minutos por frase): avísalo.

### Problemas conocidos
| Síntoma | Causa y arreglo |
|---|---|
| `El backend 'mlx' solo funciona en Mac con Apple Silicon` | Estás en Intel/Windows/Linux: usa `--backend torch` o `auto`. |
| `pip` no encuentra `mlx-audio` | Python 3.14, o Mac Intel. Usa 3.10–3.13 y Apple Silicon. |
| Torch instala solo CPU en Windows | Instala antes torch CUDA: `.\scripts\setup.ps1 -Cuda`. |
| `ModuleNotFoundError: sox`/`onnxruntime` en Windows | Reinstala con `pip install -e ".[torch]"` dentro del venv activo. |
| `CUDA out of memory` | Cierra otras apps de GPU; el modelo 1.7B necesita unos 6–8 GB de VRAM (estimación, sin medir). Si no alcanza, CPU. |
| Voz robótica/nasal | Mala referencia (ver paso 4). No filtres el audio. |
| El audio cambia entre máquinas | Esperado: la semilla es reproducible **dentro** de una misma máquina/backend, no entre Mac y Windows. |
| `[Errno 13]` / ruta con espacios en Windows | Usa comillas en las rutas. |

## (B) Flujo para modificar el repo
- Estructura: `src/clonar_voz/{cli,backends,textos}.py`, `tests/`, `scripts/`, `.github/workflows/ci.yml`.
- `textos.py` y `cli.py` **no deben importar** torch/mlx en el nivel superior: los backends se cargan perezosamente para que `pytest` y el CI corran sin descargar modelos en los 3 sistemas.
- Pruebas: `pip install -e ".[dev]" && pytest -q`. Toda función nueva de texto/audio lleva prueba.
- Compatibilidad Windows: usa `pathlib`, nada de rutas con `/` fijas, nada de comandos de shell específicos en Python; los scripts de instalación existen en `.sh` y `.ps1` y deben mantenerse **en paridad**.
- Cambiar versiones de `mlx-audio`/`qwen-tts` implica volver a probar de verdad la clonación (no solo `pytest`) en cada backend y actualizar README + este archivo.
- Idioma: README en español (`README.md`) con espejo en inglés (`README.en.md`); mantén ambos sincronizados.

## Estado de verificación (sé honesto con la persona)
Ver la sección «Qué está verificado» del `README.md`. Resumen: el backend `mlx` se probó de punta a punta en un Mac con Apple Silicon; el backend `torch` y el flujo de Windows están implementados siguiendo la API oficial de `qwen-tts` y el CI corre las pruebas unitarias en Windows/macOS/Linux, pero **la síntesis real en Windows no se ha probado**. Si la persona usa Windows y algo falla, reporta el error exacto: es información valiosa (abre un issue sin datos personales).
