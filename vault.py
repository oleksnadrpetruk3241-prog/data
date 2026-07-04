#!/usr/bin/env python3
"""
vault.py - Encrypt/decrypt a file with a password.

Uses PBKDF2-HMAC-SHA256 (200k iterations) to derive a key from your
password + a random salt, then AES-128-CBC + HMAC authentication via
Fernet. The salt is stored at the front of the output file so you only
need the password to decrypt.

Usage:
    python3 vault.py encrypt <infile> <outfile>     # e.g. hydrogel_research.md hydrogel_research.enc
    python3 vault.py decrypt <infile> <outfile>     # e.g. hydrogel_research.enc hydrogel_research.dec.md

The password can be given via the VAULT_PASSWORD env var, otherwise it
is prompted for securely (no echo).
"""

import base64
import getpass
import os
import sys

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = b"VAULT1"          # file format marker
SALT_LEN = 16
ITERATIONS = 200_000


def derive_key(password: str, salt: bytes) -> bytes:
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=32,
        salt=salt,
        iterations=ITERATIONS,
        backend=default_backend(),
    )
    return base64.urlsafe_b64encode(kdf.derive(password.encode("utf-8")))


def get_password(confirm: bool) -> str:
    pw = os.environ.get("VAULT_PASSWORD")
    if pw:
        return pw
    pw = getpass.getpass("Password: ")
    if confirm:
        if pw != getpass.getpass("Confirm password: "):
            sys.exit("Error: passwords do not match.")
    return pw


def encrypt(infile: str, outfile: str) -> None:
    password = get_password(confirm=True)
    salt = os.urandom(SALT_LEN)
    key = derive_key(password, salt)
    with open(infile, "rb") as f:
        plaintext = f.read()
    token = Fernet(key).encrypt(plaintext)
    with open(outfile, "wb") as f:
        f.write(MAGIC + salt + token)
    print(f"Encrypted {infile} -> {outfile} ({len(plaintext)} bytes)")


def decrypt(infile: str, outfile: str) -> None:
    password = get_password(confirm=False)
    with open(infile, "rb") as f:
        data = f.read()
    if not data.startswith(MAGIC):
        sys.exit("Error: not a vault file (bad magic header).")
    salt = data[len(MAGIC):len(MAGIC) + SALT_LEN]
    token = data[len(MAGIC) + SALT_LEN:]
    key = derive_key(password, salt)
    try:
        plaintext = Fernet(key).decrypt(token)
    except InvalidToken:
        sys.exit("Error: wrong password or corrupted file.")
    with open(outfile, "wb") as f:
        f.write(plaintext)
    print(f"Decrypted {infile} -> {outfile} ({len(plaintext)} bytes)")


def main() -> None:
    if len(sys.argv) != 4 or sys.argv[1] not in ("encrypt", "decrypt"):
        sys.exit(__doc__)
    mode, infile, outfile = sys.argv[1], sys.argv[2], sys.argv[3]
    (encrypt if mode == "encrypt" else decrypt)(infile, outfile)


if __name__ == "__main__":
    main()
