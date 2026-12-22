# Alternatywny polski słownik Mespeak

Ten pełny słownik zawiera starszą wymowę liczb 30, 40 i 200 oraz uzgodnione
potoczne akcentowanie, np. „fiZYka” i „muZYka”. Plik `pl_dict` jest gotowy
do użycia z silnikiem dołączonym do Mespeak NVDA r16. Katalog `dictsource`
zawiera jego źródła. Słownik literuje AMD, MSI, IBM, CPU, GPU, NPU, FPU, APU, SD, RSMMC, eMMC, SDIO, CNVi, AHCI i ACPI oraz SDSC, SDHC, SDXC i SDUC. W nazwach microSD i pokrewnych „micro” brzmi tak samo jak samodzielny zapis „micro” w polskim głosie, a oznaczenie SD jest literowane. W nazwach miniSD przedrostek brzmi „mini”. SATA i ATA są czytane jako słowa.

Słownik literuje łączny zapis OSX oraz jego małoliterową postać osx. Literuje też ios, IOS, EPG, RCA, ING, IP, IPA i IPX, w tym IP w IP67 i IPX w IPX4. Wpisy IP, IPA i IPX obejmują całe skróty.

Słownik literuje UDP, ICMP, UPNP i ISO. Rozszerzenie .iso jest odczytywane jako „kropka iso”. Samodzielne PLA, ABS i PETG są literowane także małymi literami. Wyraz pet jest czytany w całości.

1. Zamknij NVDA.
2. W katalogu konfiguracji używanej kopii NVDA otwórz
   `addons/mespeak/synthDrivers/mespeak/espeak-data` i odłóż oryginalny
   `pl_dict` w bezpieczne miejsce.
3. Wstaw tu alternatywny `pl_dict` pod tą samą nazwą i uruchom NVDA.

Pakiet dodatku zawiera słownik domyślny. Po aktualizacji możesz ponownie
podmienić go na alternatywny plik z tego katalogu, jeżeli odpowiada używanej wersji silnika.

## English

The complete optional dictionary uses the earlier pronunciation of 30, 40
and 200 and regular stress in selected Polish words. The compiled `pl_dict`
matches the engine bundled with Mespeak NVDA r16. Source files are in `dictsource`. The dictionary spells AMD, MSI, IBM, CPU, GPU, NPU, FPU, APU, SD, RSMMC, eMMC, SDIO, CNVi, AHCI and ACPI letter by letter. It also spells SDSC, SDHC, SDXC and SDUC. In microSD and related names it reads micro as the same word typed on its own in the Polish voice, then spells the SD designation. In miniSD it pronounces mini as a word. SATA and ATA are spoken as words.

The dictionary also spells the joined form OSX, including lowercase osx. It spells ios, IOS, EPG, RCA, ING, IP, IPA and IPX, including IP in IP67 and IPX in IPX4. The IP, IPA and IPX entries match complete abbreviations.

UDP, ICMP, UPNP and ISO are spelled letter by letter. The .iso filename extension keeps the ordinary word pronunciation. Standalone PLA, ABS and PETG are spelled letter by letter, including lowercase. The word pet is read as one word.

1. Exit NVDA.
2. In your NVDA configuration directory, open
   `addons/mespeak/synthDrivers/mespeak/espeak-data` and save a copy of the
   original `pl_dict`.
3. Put the optional `pl_dict` there under the same name and restart NVDA.

The add-on package installs the default dictionary. After an update you can
copy the matching optional dictionary into place again.
