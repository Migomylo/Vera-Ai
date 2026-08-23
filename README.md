# Vera-AI

Vera is a modular offline-first assistant for Windows (wake-word, STT, TTS, local LLM inference, plugin system, and memory). This repository is an initial prototype skeleton. It requires local model files and some manual setup.

Important safety notes
- This project supports signed plugins and auto-install for signed plugins per the configured policy. You must manage plugin signing keys.
- Vera will request elevation for privileged actions; the default configuration runs as a normal user and elevates per action.
- Do NOT enable unsigned plugin auto-install unless you understand the risks.

Quick start (developer prototype)
1. Install Python 3.11+ and Git for Windows.
2. Install NVIDIA drivers and CUDA compatible with your PyTorch / llama-cpp-python setup. Example tested setup: NVIDIA driver 535+, CUDA 12.x. Update drivers from NVIDIA.
3. Clone this repo:
   git clone https://github.com/Migomylo/Vera-Ai.git
   cd Vera-Ai
4. Create a virtual environment and install dependencies:
   python -m venv .venv
   .\.venv\Scripts\activate
   pip install -r requirements.txt

5. Download a compatible GGUF LLM model (7B recommended). Place the model file at models/llama-7b.gguf (create the models/ directory).
   - Example providers: Hugging Face model hub (ensure license terms are followed).

6. Install whisper.cpp (for STT) and put the executable in tools/whisper_cpp/ or use the bundled path.
   - See https://github.com/ggerganov/whisper.cpp for builds.

7. (Optional) Install Porcupine wake-word engine or use hotkey fallback.

8. Configure public key for plugin signature verification: put your public key at config/public_key.pem

9. Run Vera in dev mode:
   python -m vera.main --model models/llama-7b.gguf

Build an .exe (Windows)
- A GitHub Actions workflow is included to produce a Windows build artifact. You can also build locally with PyInstaller:
  pip install pyinstaller
  pyinstaller pyinstaller.spec

Files of interest
- vera/main.py — orchestrator
- vera/llm.py — LLM wrapper
- vera/stt.py — STT wrapper (whisper.cpp)
- vera/tts.py — TTS wrapper (Coqui / pyttsx3 fallback)
- vera/wakeword.py — wake-word integration (Porcupine)
- vera/plugin_manager.py — plugin install & signature verification
- vera/memory.py — SQLite + vector store (Chroma)
- plugins/example_plugin — example plugin demonstrating structure and signing

License & contribution
- This prototype is provided as-is. Review all code before running with elevated privileges. Contributions welcome via pull requests.
