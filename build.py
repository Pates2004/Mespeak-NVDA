"""Package the Mespeak add-on from a verified Windows x64 build."""

import argparse
import hashlib
import json
from pathlib import Path
import struct
import zipfile


ROOT = Path(__file__).resolve().parent
DRIVER = "synthDrivers/mespeak"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def amd64_dll(path):
    with path.open("rb") as stream:
        if stream.read(2) != b"MZ":
            return False
        stream.seek(0x3C)
        offset, = struct.unpack("<I", stream.read(4))
        stream.seek(offset)
        return stream.read(6) == b"PE\0\0\x64\x86"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, required=True, help="Mespeak SAPI x64 source at the matching release")
    parser.add_argument("--dll", type=Path, required=True, help="espeak_lib.dll from the Release x64 build")
    args = parser.parse_args()
    if not amd64_dll(args.dll):
        parser.error("The native Mespeak library must be Windows AMD64")
    data = args.source / "espeak-data"
    manifest = json.loads((args.source / "mydict/dictionary-manifest.json").read_text(encoding="utf-8-sig"))
    if digest(data / "pl_dict").upper() != manifest["DefaultSHA256"]:
        parser.error("The installed Polish dictionary differs from the verified default")
    source_files = (path for path in (ROOT / "addon").rglob("*")
                    if path.is_file() and "__pycache__" not in path.parts)
    entries = {path.relative_to(ROOT / "addon").as_posix(): path for path in source_files}
    entries[f"{DRIVER}/espeak_lib.dll"] = args.dll
    for path in sorted(data.rglob("*")):
        if path.is_file():
            entries[f"{DRIVER}/espeak-data/{path.relative_to(data).as_posix()}"] = path
    entries["licenses/Mespeak-COPYING.txt"] = args.source / "License.txt"
    entries["licenses/Sonic-LICENSE.txt"] = args.source / "platforms/windows/third_party/sonic/LICENSE"
    entries["README.md"] = ROOT / "README.md"
    metadata = {name: digest(entries[name]) for name in (
        f"{DRIVER}/espeak_lib.dll", f"{DRIVER}/espeak-data/pl_dict",
        f"{DRIVER}/espeak-data/phontab")}
    output = ROOT / "installfiles" / "Mespeak-NVDA-r12.nvda-addon"
    output.parent.mkdir(exist_ok=True)
    if output.exists():
        raise FileExistsError(output)
    temporary = output.with_suffix(".tmp")
    with zipfile.ZipFile(temporary, "x", compression=zipfile.ZIP_DEFLATED) as archive:
        for name, path in sorted(entries.items()):
            archive.write(path, name)
        archive.writestr("build-info.json", json.dumps({
            "engineRelease": "v1.44.05-r52", "architecture": "AMD64", "sha256": metadata}, indent=2))
    with zipfile.ZipFile(temporary) as archive:
        corrupt = archive.testzip()
        if corrupt or sorted(archive.namelist()) != sorted((*entries, "build-info.json")):
            raise OSError("The NVDA package contents failed verification")
    temporary.rename(output)
    print(output)


if __name__ == "__main__":
    main()
