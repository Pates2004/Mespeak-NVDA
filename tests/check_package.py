"""Test the packaged native driver with NVDA's automation property and settings APIs."""

import argparse
import builtins
import logging
from pathlib import Path
import sys
import threading
from types import ModuleType, SimpleNamespace
import wave
import zipfile


def module(name, **attributes):
    value = ModuleType(name)
    vars(value).update(attributes)
    sys.modules[name] = value
    return value


class RecordingPlayer:
    def __init__(self, *, channels, samplesPerSec, bitsPerSample, outputDevice):
        assert channels == 1 and bitsPerSample == 16
        self.rate = samplesPerSec
        self.output = bytearray()
        self.stopped = threading.Event()
        self.blocked = None

    def feed(self, data):
        self.output.extend(data)
        if self.blocked is not None:
            self.blocked.set()
            assert self.stopped.wait(3)

    def stop(self):
        self.stopped.set()

    def sync(self):
        pass

    idle = close = sync


def configure_nvda(library, target):
    sys.path.append(str(library))
    # Keep the installed configuration, keyboard and audio devices out of the
    # fixture. Driver settings and the settings ring load from NVDA's own zip.
    builtins._ = lambda value: value
    builtins.pgettext = lambda context, value: value
    log = logging.getLogger("mespeak-fixture")
    log.debugWarning = log.debug
    module("logHandler", log=log)
    config = module("config", conf={"audio": {"outputDevice": "fixture"}, "speech": {"mespeak": {}}})
    module("globalVars")
    module("queueHandler")
    module("speechDictHandler")
    module("languageHandler", getLanguage=lambda: "pl", getLanguageDescription=lambda value: value)
    module("nvwave", WavePlayer=RecordingPlayer)
    module("synthDrivers", __path__=[str(target / "synthDrivers")])
    module("speech", __path__=[str(library) + "/speech"])
    from extensionPoints import Action
    config.pre_configSave = Action()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("nvda", type=Path)
    parser.add_argument("work", type=Path)
    args = parser.parse_args()
    args.work.mkdir()
    with zipfile.ZipFile(args.package) as archive:
        assert archive.testzip() is None
        assert not any(name.startswith("mydict/") for name in archive.namelist())
        archive.extractall(args.work)
    configure_nvda(args.nvda / "library.zip", args.work)
    from speech.commands import BreakCommand, IndexCommand, LangChangeCommand
    from synthDriverHandler import synthDoneSpeaking, synthIndexReached
    from synthSettingsRing import StringSynthSetting
    from synthDrivers.mespeak import SynthDriver
    assert SynthDriver.check()
    driver = SynthDriver()
    done = threading.Event()
    indices = []

    def finished(synth):
        assert synth is driver
        done.set()

    def reached(synth, index):
        assert synth is driver
        indices.append(index)

    def capture(sequence):
        driver._player.output.clear()
        done.clear()
        driver.speak(sequence)
        assert done.wait(8), "Speech failed to finish"
        return bytes(driver._player.output)

    synthDoneSpeaking.register(finished)
    synthIndexReached.register(reached)
    try:
        assert driver.availableVoices[driver.voice].language.startswith("pl")
        assert "m2" in driver.availableVariants
        mode = next(setting for setting in driver.supportedSettings if setting.id == "speedMode")
        mode_ring = StringSynthSetting(driver, mode)
        assert mode_ring.max == 2
        mode_ring.last()
        assert driver.speedMode == "boost"
        settings = {setting.id: setting for setting in driver.supportedSettings}
        multiplier = StringSynthSetting(driver, settings["speedMultiplier"])
        assert multiplier.reportValue == "×3"
        multiplier.last()
        assert multiplier.reportValue == "×10" and driver.speedMultiplier == "10"
        multiplier.first()
        assert multiplier.reportValue == "×1"
        word_gap = StringSynthSetting(driver, settings["wordGap"])
        word_gap.increase()
        assert word_gap.reportValue == "10 ms" and driver.wordGap == "1"
        word_gap.first()
        phrase_pause = StringSynthSetting(driver, settings["phrasePause"])
        phrase_pause.increase()
        assert phrase_pause.reportValue == "25 ms" and driver.phrasePause == "25"
        sentence_pause = StringSynthSetting(driver, settings["sentencePause"])
        driver.sentencePause = 137
        assert sentence_pause.reportValue == "137 ms" and driver.sentencePause == "137"
        driver.phrasePause = driver.sentencePause = 0
        driver.pitch = 100
        assert driver.pitch == 100
        driver.pitch = 50
        driver.variant = "m2"
        driver.rate = 52
        sentence = ["Paulina powiedziała: szpital psychiatryczny, via centrum.", IndexCommand(1)]
        pcm = {}
        for multiplier in (1, 3, 10):
            driver.speedMultiplier = multiplier
            pcm[multiplier] = capture(sentence)
            assert any(pcm[multiplier])
        assert len(pcm[1]) > len(pcm[3]) > len(pcm[10]) > 1000
        assert indices == [1, 1, 1]
        driver.speedMode = "smooth"
        assert any(capture([LangChangeCommand("en"), "A short switch to English.",
                            LangChangeCommand("pl"), "Powrót do polskiego."]))
        silence = capture([BreakCommand(150)])
        assert len(silence) == 2 * (round(driver._player.rate * .1) + round(driver._player.rate * .05))
        assert not any(silence)
        words = ["Pierwszy drugi trzeci czwarty piąty."]
        no_word_gap = capture(words)
        driver.wordGap = "20"
        assert len(capture(words)) > len(no_word_gap)
        driver.wordGap = "0"
        phrased = ["Pierwsza fraza, druga fraza.", IndexCommand(4), "Następne zdanie."]
        no_extra_pause = capture(phrased)
        driver.phrasePause = "250"
        with_phrase_pause = capture(phrased)
        driver.phrasePause, driver.sentencePause = "0", "500"
        with_sentence_pause = capture(phrased)
        assert len(with_sentence_pause) > len(with_phrase_pause) > len(no_extra_pause)
        driver.phrasePause = driver.sentencePause = 0

        driver._player.blocked = threading.Event()
        done.clear()
        driver.speak(["To jest próba przerwania odczytu.", IndexCommand(2)])
        assert driver._player.blocked.wait(5)
        driver.cancel()
        driver._player.blocked = None
        recovered = capture(["Kolejny odczyt po przerwaniu.", IndexCommand(3)])
        assert any(recovered) and indices[-1] == 3 and 2 not in indices
        for multiplier, audio in pcm.items():
            with wave.open(str(args.work / f"multiplier-{multiplier}.wav"), "wb") as file:
                file.setparams((1, 2, driver._player.rate, 0, "NONE", "not compressed"))
                file.writeframes(audio)
        print(f"NVDA settings and Mespeak x64 PCM verified for {len(driver.availableVoices)} voices "
              f"and {len(driver.availableVariants)} variant choices.")
    finally:
        driver.terminate()


if __name__ == "__main__":
    main()
