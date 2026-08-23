import os
import logging

try:
    from llama_cpp import Llama
    _HAS_LLAMA = True
except Exception:
    _HAS_LLAMA = False

LOG = logging.getLogger("vera.llm")

class LLM:
    def __init__(self, model_path: str, n_threads: int = 8, n_ctx: int = 2048):
        self.model_path = model_path
        self.n_threads = n_threads
        self.n_ctx = n_ctx
        if _HAS_LLAMA:
            LOG.info(f"Loading Llama model from {model_path}")
            try:
                self.model = Llama(model_path=model_path, n_threads=n_threads)
            except Exception as e:
                LOG.exception("Failed to load local Llama model")
                self.model = None
        else:
            LOG.warning("llama_cpp not available; LLM calls will use a fallback")
            self.model = None

    def chat(self, prompt: str, max_tokens: int = 256) -> str:
        """Return a text response for the given prompt. Uses local model if available, otherwise a simple echo fallback."""
        if self.model:
            try:
                resp = self.model.create(prompt=prompt, max_tokens=max_tokens)
                # llama-cpp-python returns dict with 'choices'
                text = resp['choices'][0]['text']
                return text
            except Exception:
                LOG.exception("Error during model inference")
                return "Sorry, I couldn't process that."
        # Fallback: very simple canned response (for development only)
        LOG.debug("Using fallback LLM response")
        if "open" in prompt.lower() and "notepad" in prompt.lower():
            return "ACTION: open_notepad\nI'll open Notepad for you."
        return "I understand. (Fallback reply)"
