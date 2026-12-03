# Adapted from NVDA's _espeak.py, release-2026.3.2.
# Copyright (C) NV Access Limited and the NVDA eSpeak driver contributors.
# Mespeak adaptation copyright (C) Patryk (Pates2004).
# SPDX-License-Identifier: GPL-3.0-or-later

"""Classic Mespeak ABI, synchronous synthesis and streaming Sonic output."""

import ctypes as C
from pathlib import Path


_RATE = 1
_VOLUME = 2
_PITCH = 3
_INFLECTION = 4
_WORD_GAP = 7


class Voice(C.Structure):
    _fields_ = [
        ("name", C.c_char_p),
        ("languages", C.c_char_p),
        ("identifier", C.c_char_p),
        ("gender", C.c_ubyte),
        ("age", C.c_ubyte),
        ("variant", C.c_ubyte),
        ("xx1", C.c_ubyte),
        ("score", C.c_int),
        ("spare", C.c_void_p),
    ]


_Callback = C.CFUNCTYPE(C.c_int, C.c_void_p, C.c_int, C.c_void_p)
_ROOT = Path(__file__).resolve().parent


def rate_for(percent, mode, multiplier):
    """Return normal core rate and an optional target above that rate."""
    percent = min(100, max(0, percent))
    base = round(80 + percent * 3.7)
    if multiplier == 1 or mode == "standard":
        return base, 0
    if mode == "smooth":
        if percent <= 50:
            return round(80 + percent * 4.4), 0
        return 300, round(300 * ((450 * multiplier) / 300) ** ((percent - 50) / 50))
    target = base * multiplier
    return min(target, 450), target if target > 450 else 0


class Engine:
    @staticmethod
    def available():
        return C.sizeof(C.c_void_p) == 8 and (_ROOT / "espeak_lib.dll").is_file()

    def __init__(self):
        if not self.available():
            raise OSError("Mespeak requires the bundled x64 runtime")
        # The classic engine opens the installed data with the Windows ANSI
        # filesystem APIs. Preserve the exact path or fail before synthesis.
        data_path = str(_ROOT).encode("mbcs", errors="strict")
        if not (_ROOT / "espeak-data" / "phontab").is_file():
            raise OSError("Mespeak voice data is missing")
        self.dll = C.CDLL(str(_ROOT / "espeak_lib.dll"))
        pointer = C.c_void_p
        integer = C.c_int
        chars = C.c_char_p
        self._bind("espeak_Initialize", integer, integer, integer, chars, integer)
        self._bind("espeak_SetVoiceByName", integer, chars)
        self._bind("espeak_ListVoices", C.POINTER(C.POINTER(Voice)), C.POINTER(Voice))
        self._bind("espeak_SetSynthCallback", None, _Callback)
        self._bind("espeak_SetParameter", integer, integer, integer, integer)
        self._bind("espeak_SetSonicRate", integer, integer)
        self._bind("espeak_Synth", integer, chars, C.c_size_t, C.c_uint, integer,
                   C.c_uint, C.c_uint, C.POINTER(C.c_uint), pointer)
        self._bind("espeak_Cancel", integer)
        self._bind("espeak_Terminate", integer)
        self._bind("sonicCreateStream", pointer, integer, integer)
        self._bind("sonicDestroyStream", None, pointer)
        self._bind("sonicSetSpeed", None, pointer, C.c_float)
        self._bind("sonicWriteShortToStream", integer, pointer, pointer, integer)
        self._bind("sonicReadShortFromStream", integer, pointer, pointer, integer)
        self._bind("sonicFlushStream", integer, pointer)
        self.sample_rate = self.dll.espeak_Initialize(2, 80, data_path, 0)
        if self.sample_rate <= 0:
            self.dll.espeak_Terminate()
            raise OSError("Could not initialize Mespeak voice data")
        self._callback = _Callback(self._on_samples)
        self.dll.espeak_SetSynthCallback(self._callback)
        self._stream = None
        self._samples = (C.c_short * 2048)()
        self._consumer = None
        self._active = None
        self._callback_error = None
        self._selected = None

    def _bind(self, name, result, *arguments):
        fn = getattr(self.dll, name)
        fn.restype = result
        fn.argtypes = arguments

    def voices(self):
        # Adapted from NVDA's built-in eSpeak driver. Classic Mespeak identifiers
        # are case sensitive, so keep the exact identifier for voice selection.
        voices = self.dll.espeak_ListVoices(None)
        if not voices:
            raise OSError("Could not read the Mespeak voice catalog")
        for voice in voices:
            if not voice:
                break
            data = voice.contents
            if data.identifier and data.languages:
                yield (data.identifier.decode("utf-8"), data.name.decode("utf-8", "replace"),
                       data.languages[1:].decode("ascii").replace("_", "-"))

    def variants(self):
        # Adapted from NVDA's getVariantDict for the classic voice layout.
        for file in sorted((_ROOT / "espeak-data" / "voices" / "!v").iterdir()):
            if file.is_file():
                for line in file.read_text(encoding="latin-1").splitlines():
                    if line.startswith("name "):
                        yield file.name, line[5:].strip()
                        break

    def new_utterance(self):
        self._selected = None

    def select_voice(self, voice, variant):
        selection = (voice, variant)
        if selection == self._selected:
            return
        suffix = "+" + variant if variant != "none" else ""
        if self.dll.espeak_SetVoiceByName((voice + suffix).encode("utf-8")) != 0:
            raise OSError(f"Could not select Mespeak voice {voice + suffix}")
        self._selected = selection

    def render(self, text, rate, target, smooth, pitch, inflection, volume,
               word_gap, active, consumer):
        self._active = active
        self._consumer = consumer
        self._callback_error = None
        try:
            for kind, value in ((_RATE, rate), (_PITCH, pitch), (_INFLECTION, inflection),
                                (_VOLUME, volume), (_WORD_GAP, word_gap)):
                if self.dll.espeak_SetParameter(kind, value, 0) != 0:
                    raise OSError(f"Could not set Mespeak parameter {kind}")
            prepared = self.dll.espeak_SetSonicRate(0 if smooth else target)
            ratio = target / 300 if smooth and target else prepared / 175
            if ratio > 1:
                self._stream = self.dll.sonicCreateStream(self.sample_rate, 1)
                if not self._stream:
                    raise MemoryError("Could not allocate a Sonic stream")
                self.dll.sonicSetSpeed(self._stream, ratio)
            if not active():
                return
            # NVDA resolves its speech commands in the driver. Text is plain
            # Unicode, with no interpolation into XML or control tags.
            raw = text.replace("\0", " ").encode("utf-8", "replace")
            status = self.dll.espeak_Synth(raw, len(raw) + 1, 0, 1, 0, 1, None, None)
            if self._callback_error:
                raise self._callback_error
            if status != 0 and active():
                raise OSError(f"Mespeak synthesis failed with status {status}")
            if self._stream and active():
                if not self.dll.sonicFlushStream(self._stream):
                    raise OSError("Sonic could not flush the final samples")
                self._drain()
        finally:
            if self._stream:
                self.dll.sonicDestroyStream(self._stream)
                self._stream = None
            self.dll.espeak_SetSonicRate(0)
            if not active() or self._callback_error:
                self.dll.espeak_Cancel()
                self._selected = None
            self._consumer = self._active = None

    def _drain(self):
        while self._active():
            count = self.dll.sonicReadShortFromStream(self._stream, self._samples, len(self._samples))
            if count <= 0:
                break
            self._consumer(C.string_at(self._samples, count * 2))

    def _on_samples(self, audio, count, events):
        if not self._active or not self._active():
            return 1
        try:
            if audio and count > 0:
                if self._stream:
                    if not self.dll.sonicWriteShortToStream(self._stream, audio, count):
                        raise OSError("Sonic rejected the incoming samples")
                    self._drain()
                else:
                    self._consumer(C.string_at(audio, count * 2))
        except Exception as error:
            self._callback_error = error
            return 1
        return 0 if self._active() else 1

    def close(self):
        self.dll.espeak_Terminate()
