import subprocess
import logging
import os

LOG = logging.getLogger("vera.stt")

class WhisperCPP:
    def __init__(self, exe_path="tools/stt/whisper.cpp/whisper.exe", model_path=None):
        self.exe_path = exe_path
        self.model_path = model_path or "tools/stt/models/whisper-model.bin"

    def record_and_transcribe(self, duration=5):
        """Record audio and transcribe using whisper.cpp if available.
        Falls back to a simple console input prompt when the binary isn't available (dev mode).
        Returns the transcribed text or empty string.
        """
        if os.path.exists(self.exe_path):
            try:
                # whisper.cpp CLI usage varies; this is a best-effort call
                cmd = [self.exe_path, "-m", self.model_path, "-t", str(duration)]
                LOG.info("Calling whisper.cpp: %s", " ".join(cmd))
                out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True, timeout=duration+10)
                # The actual output format depends on the build; use the last line as transcript
                lines = out.strip().splitlines()
                if lines:
                    return lines[-1]
                return ""
            except Exception:
                LOG.exception("whisper.cpp failed; falling back to console input")
        # Fallback for development: ask user to type what they said
        try:
            return input("[STT fallback] Type the transcribed text: ")
        except Exception:
            return ""
