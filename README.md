# Mespeak dla NVDA / Mespeak for NVDA

## Polski

Mespeak r4 jest syntezatorem dla 64-bitowego NVDA 2026.1 lub nowszego na Windows x64.
Pakiet zawiera silnik i dane Mespeak SAPI x64 r41. Instalacja SAPI nie jest wymagana.

Po zainstalowaniu dodatku wybierz **Mespeak** w oknie wyboru syntezatora.
W ustawieniach głosu i pierścieniu ustawień możesz wybrać język, wariant, tempo,
tryb przyspieszania, mnożnik ×1–×10, wysokość, intonację i głośność. Możesz też
dodać przerwy między słowami, frazami i zdaniami. Domyślne ustawienia pozostawiają
przyspieszenie wyłączone i zapamiętują mnożnik ×3. Tryb płynny wprowadza Sonic
powyżej 300 słów/min. Tryb podkręcania mnoży tempo wybrane na suwaku. Przy ×1
oba tryby używają zwykłego zakresu. Bardzo wysokie wartości skracają głoski i
obniżają zrozumiałość mowy.

Ustawienia przerw podają wartości co 10 ms. Przerwa między słowami ma zakres
0–300 ms przy domyślnym tempie, po frazie 0–500 ms, a po zdaniu 0–1000 ms.
Zapisane wartości są wczytywane jako najbliższa wartość na nowej skali.
Wartości w połowie kroku są zaokrąglane w górę.

[Alternatywny polski słownik i instrukcja podmiany](https://github.com/Pates2004/Mespeak-NVDA/tree/r4/mydict)

## English

Mespeak r4 is a speech synthesizer for 64-bit NVDA 2026.1 or later on Windows x64.
The package includes the Mespeak SAPI x64 r41 engine and voice data. It requires
no system SAPI installation.

After installing the add-on, choose **Mespeak** as your synthesizer. Voice
Settings and the synth settings ring have language, variant, rate, speed mode,
a ×1–×10 multiplier, pitch, inflection and volume. You can also add pauses
between words, phrases and sentences. The default configuration leaves boost
off and remembers ×3. Smooth mode introduces Sonic above 300 WPM. Boost mode
multiplies the selected rate. At ×1 both modes use the ordinary range. Very
high speeds shorten speech sounds and can reduce intelligibility.

Pause settings use 10 ms steps. Word gaps range from 0 to 300 ms at the default
speaking rate, phrase pauses from 0 to 500 ms, and sentence pauses from 0 to
1000 ms. Saved values round to the nearest available value on load, with
midpoints rounded up.

[Optional Polish dictionary and replacement instructions](https://github.com/Pates2004/Mespeak-NVDA/tree/r4/mydict#english)

The driver handles NVDA speech commands and sends plain text to Mespeak.
NVDA controls symbol pronunciation in the usual way.

## Build and source

Run the normal Release x64 build of [Mespeak SAPI r41](https://github.com/Pates2004/espeak-1.44.05-x64/tree/v1.44.05-r41),
then run `python build.py --source <sapi-source> --dll <x64-release>/espeak_lib.dll`.
The resulting package is in `installfiles`.

The driver adapts the built-in eSpeak driver of [NVDA 2026.3.2](https://github.com/nvaccess/nvda/tree/4bdd1e4cacb85f9c9d04bcfd465341abaa53cd42/source/synthDrivers),
including its voice metadata, settings, and background audio queue approach.
The add-on is GPL-3.0-or-later. The NVDA source terms and the engine and Sonic
licenses are included under `licenses`.
