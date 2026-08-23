"""
Vera main orchestrator.
Starts wake-word listener, STT, LLM, plugin manager, executor, and TTS.
Run: python -m vera.main --model models/llama-7b.gguf
"""
import argparse
import asyncio
import logging
import signal
from vera import llm, stt, tts, wakeword, plugin_manager, executor, memory
from vera.logging import audit

LOG = logging.getLogger("vera")

class VeraApp:
    def __init__(self, model_path):
        self.model_path = model_path
        self.loop = asyncio.get_event_loop()
        logging.basicConfig(level=logging.INFO)
        audit.init_db()
        self.mem = memory.MemoryStore("data/vera_memory.db")
        self.llm = llm.LLM(model_path)
        self.stt = stt.WhisperCPP()
        self.speech = tts.TTS()
        self.wake = wakeword.Wakeword("Vera")
        self.plugins = plugin_manager.PluginManager("config/public_key.pem", "plugins")
        self.exec = executor.Executor(self.plugins)
        self.running = False

    async def handle_query(self, text):
        LOG.info(f"User said: {text}")
        audit.log_event("user_query", text)
        # Simple planning: ask LLM for intent and action
        prompt = f"You are Vera, an assistant. The user said: {text}\nRespond with JSON: {\"action\": \"<action>\", \"args\": {}}\nAlso include a natural language reply."
        resp = self.llm.chat(prompt)
        audit.log_event("llm_response", resp)
        # naive parse: expect the LLM to include 'ACTION:' prefix. fallback to speak text
        if "ACTION:" in resp:
            # Example: ACTION: open_notepad
            try:
                action_line = [l for l in resp.splitlines() if l.strip().startswith("ACTION:")][0]
                action = action_line.split("ACTION:",1)[1].strip()
                await self.exec.execute(action, text)
            except Exception as e:
                LOG.exception("Failed to execute action")
                await self.speech.say("I couldn't perform that action")
        else:
            await self.speech.say(resp)

    async def run(self):
        self.running = True
        LOG.info("Vera starting main loop")
        # Wakeword loop
        async for _ in self.wake.detect():
            LOG.info("Wakeword detected")
            await self.speech.say("Yes?")
            audio = self.stt.record_and_transcribe()
            if audio:
                await self.handle_query(audio)

    def stop(self):
        self.running = False
        LOG.info("Stopping Vera")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", required=True, help="Path to GGUF model")
    args = parser.parse_args()
    app = VeraApp(args.model)

    loop = asyncio.get_event_loop()
    def _stop(*_):
        app.stop()
        loop.stop()
    for s in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(s, lambda: _stop())

    try:
        loop.run_until_complete(app.run())
    finally:
        LOG.info("Vera exited")

if __name__ == '__main__':
    main()
