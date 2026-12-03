# Adapted from NVDA's espeak.py and _espeak.py, release-2026.3.2.
# Copyright (C) 2007-2026 NV Access Limited, Peter Vágner, Aleksey Sadovoy,
# Leonard de Ruijter, and other NVDA contributors.
# Mespeak adaptation copyright (C) Patryk (Pates2004).
# SPDX-License-Identifier: GPL-3.0-or-later

from collections import OrderedDict
from queue import Queue
import re
import threading

from autoSettingsUtils.driverSetting import DriverSetting
import config
from languageHandler import getLanguage
from logHandler import log
import nvwave
from speech.commands import (BreakCommand, CharacterModeCommand, IndexCommand, LangChangeCommand,
                             PhonemeCommand, PitchCommand, RateCommand, VolumeCommand)
from synthDriverHandler import (SynthDriver as BaseSynth, VoiceInfo,
                                synthDoneSpeaking, synthIndexReached)

from ._engine import Engine, rate_for


_BOUNDARY = re.compile(r"""(?P<ending>(?P<mark>[.!?…,:;])["'”’»)\]}]*)(?:\s+|$)""")
_PAUSE_STEP_MS = 10
_PHRASE_PAUSE_MAX_MS = 500
_SENTENCE_PAUSE_MAX_MS = 1000


def _label(en, pl):
    return pl if getLanguage().replace("-", "_").split("_")[0] == "pl" else en


def _numeric_choices(values, label):
    return OrderedDict((str(value), VoiceInfo(str(value), label(value))) for value in values)


def _bounded_int(value, minimum, maximum, default):
    try:
        return min(maximum, max(minimum, int(value)))
    except (TypeError, ValueError):
        return default


def _pause_choices(maximum):
    return _numeric_choices(range(0, maximum + 1, _PAUSE_STEP_MS), lambda value: f"{value} ms")


def _round_pause(value, maximum):
    milliseconds = _bounded_int(value, 0, maximum, 0)
    steps = (milliseconds + _PAUSE_STEP_MS // 2) // _PAUSE_STEP_MS
    return steps * _PAUSE_STEP_MS


def _speech_parts(text, phrase_pause, sentence_pause):
    start = 0
    if phrase_pause or sentence_pause:
        for boundary in _BOUNDARY.finditer(text):
            duration = sentence_pause if boundary["mark"] in ".!?…" else phrase_pause
            if duration:
                yield text[start:boundary.end("ending")], duration
                start = boundary.end()
    if start < len(text):
        yield text[start:], 0


class SynthDriver(BaseSynth):
    name = "mespeak"
    description = "Mespeak"
    supportedSettings = (
        DriverSetting("voice", _label("&Language", "&Język"), availableInSettingsRing=True),
        BaseSynth.VariantSetting(),
        BaseSynth.RateSetting(),
        DriverSetting("speedMode", _label("Speed &mode", "Try&b prędkości"),
                      availableInSettingsRing=True, defaultVal="standard"),
        DriverSetting("speedMultiplier", _label("Speed m&ultiplier", "&Mnożnik przyspieszenia"),
                      availableInSettingsRing=True, defaultVal="3"),
        BaseSynth.PitchSetting(),
        BaseSynth.InflectionSetting(),
        BaseSynth.VolumeSetting(),
        DriverSetting("wordGap", _label("Extra gap between &words", "Dodatkowa przerwa między &słowami"),
                      availableInSettingsRing=True, defaultVal="0"),
        DriverSetting("phrasePause", _label("Extra &phrase pause", "Dodatkowa przerwa po &frazie"),
                      availableInSettingsRing=True, defaultVal="0"),
        DriverSetting("sentencePause", _label("Extra &sentence pause", "Dodatkowa przerwa po &zdaniu"),
                      availableInSettingsRing=True, defaultVal="0"),
    )
    supportedCommands = {
        IndexCommand, CharacterModeCommand, LangChangeCommand, BreakCommand,
        PitchCommand, RateCommand, VolumeCommand, PhonemeCommand,
    }
    supportedNotifications = {synthIndexReached, synthDoneSpeaking}

    @classmethod
    def check(cls):
        return Engine.available()

    def __init__(self):
        super().__init__()
        self._engine = Engine()
        try:
            self._voices = OrderedDict((key, VoiceInfo(key, name, lang))
                                       for key, name, lang in self._engine.voices())
            if not self._voices:
                raise OSError("No Mespeak voices are available")
            self._variants = OrderedDict(none=VoiceInfo("none", _label("Default", "Domyślny")))
            self._variants.update((key, VoiceInfo(key, name)) for key, name in self._engine.variants())
            self._voice = self._voiceFor(getLanguage()) or next(iter(self._voices))
            self._variant = "none"
            self._rate, self._pitch, self._inflection, self._volume = 30, 50, 50, 100
            self._speedMode, self._speedMultiplier = "standard", 3
            self._wordGap, self._phrasePause, self._sentencePause = 0, 0, 0
            self._player = nvwave.WavePlayer(channels=1, samplesPerSec=self._engine.sample_rate,
                                             bitsPerSample=16, outputDevice=config.conf["audio"]["outputDevice"])
        except Exception:
            self._engine.close()
            raise
        self._jobs = Queue()
        self._generation = 0
        self._worker = threading.Thread(target=self._run, name="Mespeak synthesis", daemon=True)
        self._worker.start()

    def _getAvailableVoices(self):
        return self._voices

    def _getAvailableVariants(self):
        return self._variants

    def _get_availableSpeedmodes(self):
        return OrderedDict((key, VoiceInfo(key, name)) for key, name in (
            ("standard", _label("No boost", "Bez podkręcania")),
            ("smooth", _label("Smooth", "Płynny")),
            ("boost", _label("Multiplier", "Podkręcanie")),
        ))

    def _get_availableSpeedmultipliers(self):
        return _numeric_choices(range(1, 11), lambda value: f"×{value}")

    def _get_availableWordgaps(self):
        # eSpeak counts units of 10 ms at its default speaking rate.
        return _numeric_choices(range(31), lambda value: f"{value * 10} ms")

    def _get_availablePhrasepauses(self):
        return _pause_choices(_PHRASE_PAUSE_MAX_MS)

    def _get_availableSentencepauses(self):
        return _pause_choices(_SENTENCE_PAUSE_MAX_MS)

    def _get_voice(self):
        return self._voice

    def _set_voice(self, value):
        if value in self._voices:
            self._voice = value

    def _get_variant(self):
        return self._variant

    def _set_variant(self, value):
        if value in self._variants:
            self._variant = value

    def _get_rate(self):
        return self._rate

    def _set_rate(self, value):
        self._rate = min(100, max(0, value))

    def _get_pitch(self):
        return self._pitch

    def _set_pitch(self, value):
        self._pitch = min(100, max(0, value))

    def _get_inflection(self):
        return self._inflection

    def _set_inflection(self, value):
        self._inflection = min(100, max(0, value))

    def _get_volume(self):
        return self._volume

    def _set_volume(self, value):
        self._volume = min(100, max(0, value))

    def _get_speedMode(self):
        return self._speedMode

    def _set_speedMode(self, value):
        if value in self.availableSpeedmodes:
            self._speedMode = value

    def _get_speedMultiplier(self):
        return str(self._speedMultiplier)

    def _set_speedMultiplier(self, value):
        self._speedMultiplier = _bounded_int(value, 1, 10, 3)

    def _get_wordGap(self):
        return str(self._wordGap)

    def _set_wordGap(self, value):
        self._wordGap = _bounded_int(value, 0, 30, 0)

    def _get_phrasePause(self):
        return str(self._phrasePause)

    def _set_phrasePause(self, value):
        self._phrasePause = _round_pause(value, _PHRASE_PAUSE_MAX_MS)

    def _get_sentencePause(self):
        return str(self._sentencePause)

    def _set_sentencePause(self, value):
        self._sentencePause = _round_pause(value, _SENTENCE_PAUSE_MAX_MS)

    def _voiceFor(self, language):
        if not language:
            return None
        language = language.lower().replace("_", "-")
        for voice in self._voices.values():
            if voice.language.lower() == language:
                return voice.id
        base = language.partition("-")[0]
        for voice in self._voices.values():
            if voice.language.lower().partition("-")[0] == base:
                return voice.id
        return None

    def speak(self, speechSequence):
        # Freeze settings at enqueue time. Native operations are serialized
        # in the worker, including when a language or rate changes mid-sequence.
        self._jobs.put((self._generation, tuple(speechSequence), self._voice, self._variant,
                        self._rate, self._speedMode, self._speedMultiplier, self._pitch,
                        self._inflection, self._volume, self._wordGap, self._phrasePause, self._sentencePause))

    def _run(self):
        # Adapted from the NVDA eSpeak driver queue. A generation prevents
        # stale commands and indices from a canceled utterance being delivered.
        while True:
            job = self._jobs.get()
            if job is None:
                return
            generation = job[0]
            if generation != self._generation:
                continue
            try:
                self._speak(*job)
                if generation == self._generation and self._jobs.empty():
                    self._player.idle()
            except Exception:
                log.exception("Mespeak speech failed")
            if generation == self._generation and self._jobs.empty():
                synthDoneSpeaking.notify(synth=self)

    def _speak(self, generation, sequence, voice, variant, rate, mode, multiplier, pitch,
               inflection, volume, word_gap, phrase_pause, sentence_pause):
        def active():
            return generation == self._generation

        def feed(audio):
            if active():
                self._player.feed(audio)
                if not active():
                    # A stop can race a blocking feed. The same worker
                    # clears the feed before it starts a later utterance.
                    self._player.stop()

        def pause(ms):
            while ms > 0 and active():
                duration = min(ms, 100)
                feed(bytes(2 * round(self._engine.sample_rate * duration / 1000)))
                ms -= duration

        chars = False
        lang_voice = voice
        changes = {RateCommand: 1.0, PitchCommand: 1.0, VolumeCommand: 1.0}
        pending = []
        pending_pause = 0

        def flush():
            nonlocal pending_pause
            if not pending or not active():
                return
            text = "".join(pending)
            pending.clear()
            if not text.strip():
                return
            self._engine.select_voice(lang_voice, variant)
            native, target = rate_for(round(rate * changes[RateCommand]), mode, multiplier)
            for item, pause_after in _speech_parts(text, phrase_pause, sentence_pause):
                if not active():
                    return
                if not item.strip():
                    continue
                if pending_pause:
                    pause(pending_pause)
                    pending_pause = 0
                    if not active():
                        return
                self._engine.render(item, native, target, mode == "smooth",
                                    min(99, round(pitch * changes[PitchCommand])), inflection,
                                    min(100, round(volume * changes[VolumeCommand])), word_gap, active, feed)
                pending_pause = pause_after

        self._engine.new_utterance()
        for item in sequence:
            if not active():
                return
            if isinstance(item, str):
                pending.append(" ".join(item) + " " if chars else item)
                continue
            flush()
            if isinstance(item, IndexCommand):
                self._player.sync()
                if active():
                    synthIndexReached.notify(synth=self, index=item.index)
            elif isinstance(item, LangChangeCommand):
                lang_voice = self._voiceFor(item.lang) or voice
            elif isinstance(item, CharacterModeCommand):
                chars = item.state
            elif isinstance(item, BreakCommand):
                pause(item.time)
            elif type(item) in changes:
                changes[type(item)] = item.multiplier
            elif isinstance(item, PhonemeCommand) and item.text:
                pending.append(item.text)
        flush()

    def cancel(self):
        self._generation += 1
        self._player.stop()

    def pause(self, switch):
        self._player.pause(switch)

    def terminate(self):
        self.cancel()
        self._jobs.put(None)
        self._worker.join()
        try:
            self._player.close()
        finally:
            self._engine.close()
