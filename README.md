# data — encrypted vault

A single encrypted archive holding hydrogel research material, a cake product
catalog, and a personal image archive, plus the tools to encrypt/decrypt it.

## Contents
| File | What it is |
| --- | --- |
| `vault_all.zip.enc` | **Encrypted** zip of the entire dataset — 1,023 files, 17.2 MB uncompressed |
| `vault.py` | Encrypt/decrypt tool — PBKDF2-SHA256 (200k iters) + Fernet (AES-128-CBC + HMAC-SHA256). Requires `cryptography`. |
| `vault_std.py` | Same job, standard library only — PBKDF2-SHA256 (200k iters) + SHA-256 keystream + encrypt-then-MAC. No dependencies. |

### Inside `vault_all.zip.enc`
| Path | What it is |
| --- | --- |
| `papers/` | 7 open-access source PDFs on smart/bioresponsive hydrogels + `MANIFEST.md` |
| `hydrogel_research.md` | Research notes / reference list |
| `hydrogel_medicine_trends_report.md` | Deep-research report: trends in hydrogel use in medicine (2023–2026) |
| `cakes_big/` | Cake catalog — **1,001 products** across Winni India (432), Winni USA (85), Cakes&Bakes UK (72), FNP India (412): `cakes_catalog.xlsx` (sheet per source, data + embedded images), products.json/csv, 1,001 images, manifest |
| `Me/` | Personal image archive — 8 images |

This single bundle supersedes the earlier per-dataset `.enc` files
(`hydrogel_bundle.tar.gz.enc`, `cakes_catalog_scrape.tar.gz.enc`, `Me.zip.enc`,
and the two standalone report files), which remain in git history.

Only the encrypted bundle is committed. All plaintext (`_decrypted/`) is
intentionally **not** committed — see `.gitignore`.

## Decrypt
```bash
python3 vault.py decrypt vault_all.zip.enc vault_all.zip   # or: vault_std.py
unzip vault_all.zip -d _decrypted
```
You will be prompted for the password (or set `VAULT_PASSWORD`).

## Encrypt (to re-create / update)
```bash
cd _decrypted && zip -r ../vault_all.zip . && cd ..
python3 vault.py encrypt vault_all.zip vault_all.zip.enc
```

## Notes
- The two tools use **different file formats** (`VAULT1` vs `VSTD1`) and are not
  interchangeable — decrypt with whichever tool produced the file.
- Salt and nonce are stored at the front of each `.enc` file, so only the
  password is needed to decrypt. If you lose the password, the data is
  unrecoverable.
- Only open-access PDFs are included; paywalled references could not be
  downloaded. See `papers/MANIFEST.md` inside the bundle for the full list.
