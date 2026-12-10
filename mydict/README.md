# Alternatywny polski słownik Mespeak

Ten pełny słownik zawiera starszą wymowę liczb 30, 40 i 200 oraz uzgodnione
potoczne akcentowanie, np. „fiZYka” i „muZYka”. Plik `pl_dict` jest gotowy
do użycia z silnikiem dołączonym do Mespeak NVDA r12. Katalog `dictsource`
zawiera jego źródła. Słownik literuje SD, RSMMC, eMMC, SDIO, CNVi, AHCI i ACPI oraz SDSC, SDHC, SDXC i SDUC. Nazwy microSD, miniSD i ich warianty mają „mikro” lub „mini” jako słowo i literowane oznaczenie SD. SATA i ATA są czytane jako słowa.

1. Zamknij NVDA.
2. W katalogu konfiguracji używanej kopii NVDA otwórz
   `addons/mespeak/synthDrivers/mespeak/espeak-data` i odłóż oryginalny
   `pl_dict` w bezpieczne miejsce.
3. Wstaw tu alternatywny `pl_dict` pod tą samą nazwą i uruchom NVDA.

Pakiet dodatku zawiera słownik domyślny. Po aktualizacji możesz ponownie
podmienić go na alternatywny plik z pasującego wydania.

## English

The complete optional dictionary uses the earlier pronunciation of 30, 40
and 200 and regular stress in selected Polish words. The compiled `pl_dict`
matches the engine bundled with Mespeak NVDA r12. Source files are in `dictsource`. The dictionary spells SD, RSMMC, eMMC, SDIO, CNVi, AHCI and ACPI letter by letter. It also spells SDSC, SDHC, SDXC and SDUC. In microSD, miniSD and their variants it pronounces micro and mini as words and spells the SD designation. SATA and ATA are spoken as words.

1. Exit NVDA.
2. In your NVDA configuration directory, open
   `addons/mespeak/synthDrivers/mespeak/espeak-data` and save a copy of the
   original `pl_dict`.
3. Put the optional `pl_dict` there under the same name and restart NVDA.

The add-on package installs the default dictionary. After an update you can
copy the matching optional dictionary into place again.
