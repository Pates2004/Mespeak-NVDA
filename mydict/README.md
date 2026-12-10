# Alternatywny polski słownik Mespeak

Ten pełny słownik zawiera starszą wymowę liczb 30, 40 i 200 oraz uzgodnione
potoczne akcentowanie, np. „fiZYka” i „muZYka”. Plik `pl_dict` jest gotowy
do użycia z silnikiem dołączonym do Mespeak NVDA r12. Katalog `dictsource`
zawiera jego źródła. Słownik literuje AMD, MSI, CPU, GPU, NPU, FPU, APU, SD, RSMMC, eMMC, SDIO, CNVi, AHCI i ACPI oraz SDSC, SDHC, SDXC i SDUC. W nazwach microSD i pokrewnych „micro” brzmi tak samo jak samodzielny zapis „micro” w polskim głosie, a oznaczenie SD jest literowane. W nazwach miniSD przedrostek brzmi „mini”. SATA i ATA są czytane jako słowa.

Słownik literuje także OSX, OS X, ING, IPX i IP, w tym IPX4 i IP67. Ip i Ip Man zachowują wymowę nazwiska. Reguła IP dotyczy całego skrótu.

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
matches the engine bundled with Mespeak NVDA r12. Source files are in `dictsource`. The dictionary spells AMD, MSI, CPU, GPU, NPU, FPU, APU, SD, RSMMC, eMMC, SDIO, CNVi, AHCI and ACPI letter by letter. It also spells SDSC, SDHC, SDXC and SDUC. In microSD and related names it reads micro as the same word typed on its own in the Polish voice, then spells the SD designation. In miniSD it pronounces mini as a word. SATA and ATA are spoken as words.

The dictionary also spells OSX, OS X, ING, IPX and IP, including in IPX4 and IP67. Ip and Ip Man keep the surname pronunciation. The IP entry matches the whole abbreviation.

1. Exit NVDA.
2. In your NVDA configuration directory, open
   `addons/mespeak/synthDrivers/mespeak/espeak-data` and save a copy of the
   original `pl_dict`.
3. Put the optional `pl_dict` there under the same name and restart NVDA.

The add-on package installs the default dictionary. After an update you can
copy the matching optional dictionary into place again.
