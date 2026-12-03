# Mespeak NVDA

This repository contains the NVDA driver and build instructions. The native
engine and its Polish dictionary are built from the sibling Mespeak SAPI x64
repository. Use the actual versioned native build for packaging.

- Use the global instructions and the project audit in
  `D:/work/Forme/espeak/mespeak-unification-2026-12-03.md`. Diagnostic material
  for this add-on belongs in `D:/work/Workspace/Mespeak-NVDA`.
- Keep final packages in the local `installfiles`. Do not modify the running
  NVDA installation or its configuration during verification.
- Protect the official NVDA source attribution and both bundled licenses.
  Keep the release tag and package version in sync.
- Keep the optional Polish `mydict/pl_dict` and its full `dictsource` in Git.
  Match them to the bundled engine and phoneme data. Package the default
  dictionary in the add-on and link to the optional dictionary in its README.
