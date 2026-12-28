"""Reproduce the Windows v1.1.11 DLL from the November AutoFinish build."""

import argparse
from hashlib import sha256
from pathlib import Path

import build_preview_candidate as preview
import build_candidate as compat
import build_queue_dll
from set_release_version import set_release_version


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path, help="v1.1.10 November 20 AutoFinish DLL")
    parser.add_argument("game", type=Path, help="GameAssembly.dll from game build 13.0.253786")
    parser.add_argument("output", type=Path, help="New output file")
    args = parser.parse_args()

    mod = compat.checked_read(args.mod, compat.MOD_HASH)
    game = compat.checked_read(args.game, compat.DECEMBER_15_GAME_HASH)
    mod = compat.candidate(mod, game, compat.OLD_GUARD,
                           compat.DECEMBER_15_RVA, compat.DECEMBER_15_FINGERPRINT)
    mod = compat.candidate(mod, game, compat.OLD_COLOUR_GUARD,
                           compat.DECEMBER_15_COLOUR_RVA, compat.DECEMBER_15_COLOUR_FINGERPRINT,
                           compat.COLOUR_GUARD_ROW_RVA)
    mod = compat.arrow_and_timing_candidate(mod, game)
    mod = build_queue_dll.build_candidate(mod)
    mod = compat.candidate(mod, game, preview.OLD_SECTION_GUARD,
                           preview.SECTION_RVA, preview.SECTION_HASH, preview.SECTION_ROW)
    mod = set_release_version(mod)

    expected = (Path(__file__).resolve().parents[2] / "SHA256SUMS.txt").read_text().split()[0]
    digest = sha256(mod).hexdigest()
    if digest != expected:
        raise ValueError("Output does not match the v1.1.11 release checksum")
    with args.output.open("xb") as output:
        output.write(mod)
    print(digest)


if __name__ == "__main__":
    main()
