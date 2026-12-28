"""Update the isolated preview's track-section guard for build 13.0.253786."""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "coaster-autofinish-14.0"))
from build_candidate import DECEMBER_15_GAME_HASH, candidate, checked_read, sha256
from build_queue_dll import BASE_SHA as RELEASE_SHA

QUEUE_FIX_SHA = "c1360fe6e3262a658a18e6a64d1f6a2411f0d12aa6bacbabd4d6734fc57ff0cb"


BASE_SHA = "fd8cdca46de1ea2eb49f88bce3988eaebc57836e6f98a1e2b7c140b946615d47"
OLD_SECTION_GUARD = (0x2EAC090, 0xE20, 0x6E37B30A, 0x2F830D0, 0x10F0, 0xC8D08024)
SECTION_ROW = 0x49368
SECTION_RVA = 0x2F97320
SECTION_HASH = 0x452BDDFA


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path)
    parser.add_argument("game", type=Path)
    parser.add_argument("output", type=Path)
    base = parser.add_mutually_exclusive_group()
    base.add_argument("--release-base", action="store_true",
                        help="Use the release DLL without temporary save diagnostics.")
    base.add_argument("--queue-fix-base", action="store_true",
                      help="Use the clean Workshop queue-fix DLL.")
    args = parser.parse_args()
    expected = BASE_SHA
    if args.release_base:
        expected = RELEASE_SHA
    elif args.queue_fix_base:
        expected = QUEUE_FIX_SHA
    result = candidate(checked_read(args.mod, expected),
                       checked_read(args.game, DECEMBER_15_GAME_HASH),
                       OLD_SECTION_GUARD, SECTION_RVA, SECTION_HASH, SECTION_ROW)
    with args.output.open("xb") as output:
        output.write(result)
    print(sha256(result).hexdigest())


if __name__ == "__main__":
    main()
