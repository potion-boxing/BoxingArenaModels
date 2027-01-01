"""Compare normalized Skyline Boards PE images across build directories and Git revisions."""

import re
import struct


def _canonical(payload):
    data = bytearray(payload)
    # Require the same Git suffix on both generated copies of the version.
    (info,) = re.finditer(rb"\x33\x01\x00\x2e(\d\.\d\.\d\+)([a-f0-9]{40})\x00\x00", data)
    version, commit = (part.decode("ascii") for part in info.groups())
    key = ("ProductVersion\0" + version).encode("utf-16le")
    resource = key + commit.encode("utf-16le") + b"\0\0"
    if data.count(resource) != 1:
        raise ValueError("Expected the matching product version")
    start = data.index(resource) + len(key)
    data[start : start + 80] = bytes(80)
    data[info.start(2) : info.end(2)] = bytes(40)

    # Roslyn places CodeView, PDB checksum and reproducible records immediately
    # before the debug data. Check the layout before removing the checkout path.
    pointer = data.index(b"RSDS")
    directory = pointer - 3 * 28
    kind, size, rva, offset = struct.unpack_from("<4I", data, directory + 12)
    checksum = struct.unpack_from("<4I", data, directory + 40)
    if (kind, offset) != (2, pointer) or checksum != (19, 39, rva + size, pointer + size):
        raise ValueError("Unexpected debug layout")
    if data[pointer + size : pointer + size + 39] != b"SHA256\0" + bytes(32):
        raise ValueError("Missing normalized debug checksum")
    path = data[pointer + 24 : pointer + size]
    suffix = rb"\Games\FFXIV\Boards\obj\Release\net10.0-windows\SkylineBoards.pdb" + b"\0"
    if not path.endswith(suffix) or b"\0" in path[:-1]:
        raise ValueError("Unexpected Boards PDB path")
    # Keep the age, directory flags and RVA. Only length and subsequent
    # checksum pointers depend on the path. Preserve any following section data.
    struct.pack_into("<I", data, directory + 16, 0)
    struct.pack_into("<2I", data, directory + 48, 0, 0)
    path_and_checksum = slice(pointer + 24, pointer + size + 39)
    data[path_and_checksum] = bytes(len(data[path_and_checksum]))
    return data


def same_boards(left, right):
    """Accept only known metadata differences after the standard PE checks."""
    try:
        return _canonical(left) == _canonical(right)
    except (ValueError, struct.error):
        return False
