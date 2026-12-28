# Coaster Manager v1.1.11

The v1.1.11 Windows release was assembled from the v1.1.10-compatible binary with verified December patches. The repository contains the earlier v1.1.5 source baseline and the published December patch scripts. Complete matching November source was unavailable.

[Download the versioned release](https://github.com/SeanB-Mod/Coaster-Manager/releases/tag/v1.1.11).

## Reproducing the Windows DLL

Use Python 3 and two local inputs. The script checks both SHA-256 hashes before applying any patches.

- `TPM-Coaster-Tools.dll` from the November 20 v1.1.10 AutoFinish Windows test pack.
- `GameAssembly.dll` from Two Point Museum build 13.0.253786.

Run this from the repository root, replacing the input paths with your own. Choose a new output filename.

```powershell
python build-tools/coaster-queue-fix/build_release.py path/to/TPM-Coaster-Tools.dll path/to/GameAssembly.dll TPM-Coaster-Tools-v1.1.11.dll
```

The script updates the AutoFinish and colour checks, arrow handling, build timing, queue matching, isolated preview and versioned log messages. It verifies the [release checksum](../../../SHA256SUMS.txt) before writing the output. The resulting DLL matched the GitHub and Workshop copies byte for byte.
