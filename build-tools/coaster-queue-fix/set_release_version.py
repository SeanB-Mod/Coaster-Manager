"""Update the versioned log strings in the verified combined Windows DLL."""

from hashlib import sha256


BASE_SHA = "bff0e33d09c45048d4cb3ffb2ae75d99018691000fec6fa8488b9890b2e0523e"
MESSAGES = (
    (b"Coaster Manager v1.1.10 - AUTO FINISH COMPATIBILITY POC",
     b"Coaster Manager v1.1.11 - WINDOWS RELEASE"),
    (b"HOOK NOT INSTALLED. v1.1.0 will not attempt ECS reads.",
     b"HOOK NOT INSTALLED. v1.1.11 won't attempt ECS reads."),
    (b"v1.1.0 snapshot/count path finished",
     b"v1.1.11 snapshot/count check ended"),
    (b"---- F8 v1.1.0 STATION PREFLIGHT + TEMPLATE EXPORT",
     b"---- F8 v1.1.11 STATION CHECK + TEMPLATE EXPORT"),
    (b"---- F9 v1.1.0 EXPERIMENTAL WRITE",
     b"---- F9 v1.1.11 TEST WRITE"),
)


def set_release_version(data):
    if sha256(data).hexdigest() != BASE_SHA:
        raise ValueError("Expected the tested queue-and-preview DLL")
    result = bytearray(data)
    for old_prefix, new_prefix in MESSAGES:
        if data.count(old_prefix) != 1:
            raise ValueError(f"Expected one occurrence of {old_prefix!r}")
        start = data.index(old_prefix)
        end = data.index(b"\0", start)
        message = new_prefix + data[start + len(old_prefix):end]
        if len(message) > end - start:
            raise ValueError(f"Updated log message exceeds its original space: {message!r}")
        result[start:end] = message.ljust(end - start, b"\0")
    if b"v1.1.10" in result or b"v1.1.0" in result:
        raise ValueError("Older version marker remains in the DLL")
    return bytes(result)
