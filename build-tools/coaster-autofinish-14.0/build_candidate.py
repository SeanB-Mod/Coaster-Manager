"""Retarget the v1.1.10 AutoFinish guard for reviewed TPM game builds."""

import argparse
from hashlib import sha256
from pathlib import Path
from struct import pack_into, unpack_from


MOD_HASH = "835c57354ac1169c9d33994ca32ae2f46d01c70ff9c684544c028ba9111bee08"
GAME_HASH = "96ca6719c72dccc2f66b6cd316b81b364b78f2a049e80654bbc045968e59b9e6"
OLD_GUARD = (0x130A40B0, 0x1430, 0x8ECF1A69, 0x12ACB060, 36, 0x97C6B204)
NEW_RVA = 0x0D529750
NEW_FINGERPRINT = 0x9354B52B
GUARD_ROW_RVA = 0x49398
DECEMBER_15_GAME_HASH = "274507197122ca0f048c5f75b2dc7bd7d6fa9364c343971c0ad8572685a6972f"
DECEMBER_12_MOD_HASH = "5c1e58f1077e952a232ee2117b385182da441f428ece7870510fd844a135a11c"
DECEMBER_15_RVA = 0x1243A250
DECEMBER_15_FINGERPRINT = 0xE64DADE2
DECEMBER_15_MOD_HASH = "1b90332e313fa01cfd2e61747e8e22e4962629c1c16a4bb5d9f48bf09a26613a"
COLOUR_GUARD_ROW_RVA = 0x49380
OLD_COLOUR_GUARD = (0x2ED07C0, 0xA0, 0x0ED2A425, 0x2FAAB40, 0xA0, 0xD7B4F1D5)
DECEMBER_15_COLOUR_RVA = 0x2FBDF60
DECEMBER_15_COLOUR_FINGERPRINT = 0xC2D2AEF9
DECEMBER_15_COLOUR_MOD_HASH = "5a53907e2267149a8030282840691c7862553788c451dd7c0338594b1fee881b"
ARROW_GUARDS = (
    (0x49290, (0x2ED5D90, 32, 0xD775F8E0, 0x2FB0060, 32, 0xBAFCCB85), 0x2FC34A0, 0x0BA15207),
    (0x492A8, (0x2ED5DB0, 32, 0xC48FF079, 0x2FB0080, 32, 0x94304B8E), 0x2FC34C0, 0x5B854234),
)


def checked_read(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected binary identity for {path}")
    return data


def file_offset(image, rva, length, *, executable):
    pe, = unpack_from("<I", image, 0x3C)
    if image[pe:pe + 4] != b"PE\0\0":
        raise ValueError("Expected a PE image")
    count, = unpack_from("<H", image, pe + 6)
    optional_size, = unpack_from("<H", image, pe + 20)
    table = pe + 24 + optional_size
    for index in range(count):
        section = table + 40 * index
        address, size, offset = unpack_from("<III", image, section + 12)
        flags, = unpack_from("<I", image, section + 36)
        if address <= rva and rva + length <= address + size:
            if bool(flags & 0x20000000) != executable:
                raise ValueError(f"Unexpected section permissions for RVA {rva:#x}")
            return offset + rva - address
    raise ValueError(f"RVA {rva:#x} is outside file-backed sections")


def fingerprint(data):
    value = 2166136261
    for byte in data:
        value = ((value ^ byte) * 16777619) & 0xFFFFFFFF
    return value


def candidate(mod, game, old_guard=OLD_GUARD, new_rva=NEW_RVA, new_fingerprint=NEW_FINGERPRINT,
              row_rva=GUARD_ROW_RVA):
    span = old_guard[4]
    entry = file_offset(game, new_rva, span, executable=True)
    if fingerprint(game[entry:entry + span]) != new_fingerprint:
        raise ValueError("Native method code fingerprint differs")
    row = file_offset(mod, row_rva, 24, executable=False)
    if unpack_from("<6I", mod, row) != old_guard:
        raise ValueError("Unexpected original guard row")
    updated = bytearray(mod)
    pack_into("<I", updated, row + 12, new_rva)
    pack_into("<I", updated, row + 20, new_fingerprint)
    return bytes(updated)


def arrow_and_timing_candidate(mod, game):
    for row_rva, old_guard, new_rva, new_fingerprint in ARROW_GUARDS:
        mod = candidate(mod, game, old_guard, new_rva, new_fingerprint, row_rva)
    # service_pending_write: allow the first later callback to check the exact
    # submitted ticket and verify the live track. Retain all verification branches.
    rva = 0x4C0B
    original = bytes.fromhex("83 f8 02 0f 8c b2 06 00 00")
    offset = file_offset(mod, rva, len(original), executable=True)
    if mod[offset:offset + len(original)] != original:
        raise ValueError("Unexpected post-queue callback delay instruction")
    updated = bytearray(mod)
    updated[offset + 2] = 1
    return bytes(updated)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mod", type=Path)
    parser.add_argument("game_assembly", type=Path)
    parser.add_argument("output", type=Path)
    profiles = parser.add_mutually_exclusive_group()
    profiles.add_argument("--december15", action="store_true", help="Update the December 12 candidate for build 13.0.253786.")
    profiles.add_argument("--december15-colour", action="store_true", help="Restore saved track tint in the December 15 candidate.")
    profiles.add_argument("--december15-arrows", action="store_true", help="Restore arrow cleanup and reduce the delay before queue verification.")
    args = parser.parse_args()
    if args.december15_arrows:
        data = arrow_and_timing_candidate(checked_read(args.mod, DECEMBER_15_COLOUR_MOD_HASH),
                                          checked_read(args.game_assembly, DECEMBER_15_GAME_HASH))
    elif args.december15_colour:
        data = candidate(checked_read(args.mod, DECEMBER_15_MOD_HASH),
                         checked_read(args.game_assembly, DECEMBER_15_GAME_HASH),
                         OLD_COLOUR_GUARD, DECEMBER_15_COLOUR_RVA,
                         DECEMBER_15_COLOUR_FINGERPRINT, COLOUR_GUARD_ROW_RVA)
    elif args.december15:
        previous_guard = (*OLD_GUARD[:3], NEW_RVA, OLD_GUARD[4], NEW_FINGERPRINT)
        data = candidate(checked_read(args.mod, DECEMBER_12_MOD_HASH),
                         checked_read(args.game_assembly, DECEMBER_15_GAME_HASH),
                         previous_guard, DECEMBER_15_RVA, DECEMBER_15_FINGERPRINT)
    else:
        data = candidate(checked_read(args.mod, MOD_HASH), checked_read(args.game_assembly, GAME_HASH))
    with args.output.open("xb") as output:
        output.write(data)
    print(f"{sha256(data).hexdigest()}  {args.output}")


if __name__ == "__main__":
    main()
