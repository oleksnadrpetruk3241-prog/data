#!/usr/bin/env python3
"""
vault_std.py - Encrypt/decrypt a file with a password using ONLY the Python
standard library (no `cryptography`, no external binaries).

Construction:
  - Key derivation: PBKDF2-HMAC-SHA256 (200k iterations) via hashlib, deriving
    a 64-byte block split into a 32-byte encryption key + 32-byte MAC key.
  - Cipher: SHA-256 used as a keystream in counter mode ->
        keystream_block_i = SHA256(enc_key || nonce || counter_i)
    XORed with the plaintext (a secure stream cipher if SHA-256 is a PRF).
  - Authentication: encrypt-then-MAC with HMAC-SHA256 over (nonce || ciphertext),
    verified with hmac.compare_digest (detects tampering / wrong password).

File format:  MAGIC | salt(16) | nonce(16) | ciphertext | hmac(32)

Usage:
    python3 vault_std.py encrypt <infile> <outfile>
    python3 vault_std.py decrypt <infile> <outfile>

Password: taken from env var VAULT_PASSWORD, else prompted (no echo).
"""

import getpass
import hashlib
import hmac
import os
import struct
import sys

MAGIC = b"VSTD1"
SALT_LEN = 16
NONCE_LEN = 16
MAC_LEN = 32
ITERATIONS = 200_000
BLOCK = 32  # SHA-256 output size


def derive_keys(password: str, salt: bytes):
    material = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt,
                                   ITERATIONS, dklen=64)
    return material[:32], material[32:]          # enc_key, mac_key


def keystream_xor(enc_key: bytes, nonce: bytes, data: bytes) -> bytes:
    out = bytearray(len(data))
    counter = 0
    for off in range(0, len(data), BLOCK):
        block = hashlib.sha256(enc_key + nonce + struct.pack(">Q", counter)).digest()
        chunk = data[off:off + BLOCK]
        for i, b in enumerate(chunk):
            out[off + i] = b ^ block[i]
        counter += 1
    return bytes(out)


def get_password(confirm: bool) -> str:
    pw = os.environ.get("VAULT_PASSWORD")
    if pw:
        return pw
    pw = getpass.getpass("Password: ")
    if confirm and pw != getpass.getpass("Confirm password: "):
        sys.exit("Error: passwords do not match.")
    return pw


def encrypt(infile: str, outfile: str) -> None:
    password = get_password(confirm=True)
    salt = os.urandom(SALT_LEN)
    nonce = os.urandom(NONCE_LEN)
    enc_key, mac_key = derive_keys(password, salt)
    with open(infile, "rb") as f:
        plaintext = f.read()
    ciphertext = keystream_xor(enc_key, nonce, plaintext)
    tag = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    with open(outfile, "wb") as f:
        f.write(MAGIC + salt + nonce + ciphertext + tag)
    print(f"Encrypted {infile} -> {outfile} ({len(plaintext)} bytes)")


def decrypt(infile: str, outfile: str) -> None:
    password = get_password(confirm=False)
    with open(infile, "rb") as f:
        data = f.read()
    if not data.startswith(MAGIC):
        sys.exit("Error: not a vault_std file (bad magic header).")
    off = len(MAGIC)
    salt = data[off:off + SALT_LEN]; off += SALT_LEN
    nonce = data[off:off + NONCE_LEN]; off += NONCE_LEN
    tag = data[-MAC_LEN:]
    ciphertext = data[off:-MAC_LEN]
    enc_key, mac_key = derive_keys(password, salt)
    expected = hmac.new(mac_key, nonce + ciphertext, hashlib.sha256).digest()
    if not hmac.compare_digest(tag, expected):
        sys.exit("Error: wrong password or corrupted file.")
    plaintext = keystream_xor(enc_key, nonce, ciphertext)
    with open(outfile, "wb") as f:
        f.write(plaintext)
    print(f"Decrypted {infile} -> {outfile} ({len(plaintext)} bytes)")


def main() -> None:
    if len(sys.argv) != 4 or sys.argv[1] not in ("encrypt", "decrypt"):
        sys.exit(__doc__)
    (encrypt if sys.argv[1] == "encrypt" else decrypt)(sys.argv[2], sys.argv[3])


if __name__ == "__main__":
    main()
