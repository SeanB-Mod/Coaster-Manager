"""Add the exact museum-event allowlist to Sean's verified Windows DLL."""

import argparse
import hashlib
from pathlib import Path
from struct import iter_unpack, pack, pack_into, unpack_from

BASE_SHA = "7d25f8d7559303bc5c87cd113ff142a0a3b43dfd220876e4e26e5011758c6de1"
CALL_RVA = 0xA1A6
CLASS_MATCH_RVA = 0x29E6
STAT_NAME_RVA = 0x53936
GAME_EVENT = "TPS.Core.GameEvents.DelayedGameEvent<TPS.Game.GameEvent."
NAMES = (
    GAME_EVENT + "Staff.DonationCollected>",
    GAME_EVENT + "AnalysisRoom.Update>",
    GAME_EVENT + "Exhibit.KnowledgeChanged>",
)


def aligned(number, alignment):
    return (number + alignment - 1) // alignment * alignment


def relative(opcode, address, target):
    return opcode + pack("<i", target - address - len(opcode) - 4)


def queue_match_code(rva, class_match):
    # Win64 shadow space plus one saved class pointer. The original stat
    # string is already in RDX at the existing call site.
    code = bytearray.fromhex("48 83 ec 28 48 89 4c 24 20")
    branches = []

    def emit_relative(opcode, target):
        code.extend(relative(opcode, rva + len(code), target))

    def check():
        emit_relative(b"\xe8", class_match)
        code.extend(bytes.fromhex("85 c0"))
        branches.append(len(code))
        code.extend(bytes.fromhex("75 00"))

    check()
    references = []
    for _ in NAMES:
        code.extend(bytes.fromhex("48 8b 4c 24 20"))
        references.append(len(code))
        code.extend(bytes.fromhex("48 8d 15 00 00 00 00"))
        check()
    epilogue = len(code)
    code.extend(bytes.fromhex("48 83 c4 28 c3"))
    function_size = len(code)
    for branch in branches:
        code[branch + 1] = epilogue - branch - 2
    for instruction, name in zip(references, NAMES):
        pack_into("<i", code, instruction + 3, len(code) - instruction - 7)
        code.extend(name.encode("ascii") + b"\0")
    return code, function_size


def build_candidate(base):
    if hashlib.sha256(base).hexdigest() != BASE_SHA:
        raise ValueError("Expected Sean's verified 13.0.253786 arrows/timing DLL")
    mod = bytearray(base)
    pe, = unpack_from("<I", mod, 0x3C)
    optional = pe + 24
    count, = unpack_from("<H", mod, pe + 6)
    optional_size, = unpack_from("<H", mod, pe + 20)
    table = optional + optional_size
    sections = [unpack_from("<IIII", mod, table + 40 * i + 8) for i in range(count)]

    def offset(rva):
        return next(raw + rva - start for _, start, size, raw in sections
                    if start <= rva < start + size)

    call = offset(CALL_RVA)
    assert mod[call:call + 5] == relative(b"\xe8", CALL_RVA, CLASS_MATCH_RVA)
    assert mod[call - 7:call] == relative(b"\x48\x8d\x15", CALL_RVA - 7, STAT_NAME_RVA)
    section_alignment, file_alignment = unpack_from("<II", mod, optional + 32)
    new_rva, = unpack_from("<I", mod, optional + 56)
    new_raw = aligned(len(mod), file_alignment)
    code, function_size = queue_match_code(new_rva, CLASS_MATCH_RVA)
    content = bytearray(code)
    content.extend(bytes(aligned(len(content), 4) - len(content)))
    unwind = new_rva + len(content)
    # UNWIND_INFO v1. One UWOP_ALLOC_SMALL for the four-byte sub rsp, 0x28.
    content.extend(bytes.fromhex("01 04 01 00 04 42 00 00"))
    directory = optional + 112 + 3 * 8
    pdata_rva, pdata_size = unpack_from("<II", mod, directory)
    pdata_offset = offset(pdata_rva)
    pdata = base[pdata_offset:pdata_offset + pdata_size]
    assert pdata_size % 12 == 0
    assert all(end <= new_rva for _, end, _ in iter_unpack("<III", pdata))
    new_pdata = new_rva + len(content)
    content.extend(pdata)
    content.extend(pack("<III", new_rva, new_rva + function_size, unwind))
    raw_size = aligned(len(content), file_alignment)
    section = table + count * 40
    assert section + 40 <= min(raw for _, _, _, raw in sections)
    assert mod[section:section + 40] == bytes(40)
    pack_into("<8sIIIIIIHHI", mod, section, b".qfix", len(content), new_rva, raw_size,
              new_raw, 0, 0, 0, 0, 0x60000020)
    pack_into("<H", mod, pe + 6, count + 1)
    size_of_code, = unpack_from("<I", mod, optional + 4)
    pack_into("<I", mod, optional + 4, size_of_code + raw_size)
    pack_into("<I", mod, optional + 56, aligned(new_rva + len(content), section_alignment))
    pack_into("<II", mod, directory, new_pdata, pdata_size + 12)
    mod[call:call + 5] = relative(b"\xe8", CALL_RVA, new_rva)
    mod.extend(bytes(new_raw - len(mod)))
    mod.extend(content)
    mod.extend(bytes(raw_size - len(content)))
    return bytes(mod)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    result = build_candidate(args.base.read_bytes())
    with args.output.open("xb") as output:
        output.write(result)
    print(hashlib.sha256(result).hexdigest())


if __name__ == "__main__":
    main()
