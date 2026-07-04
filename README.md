# crypto — encrypted hydrogel research data

Encrypted research material on smart/bioresponsive hydrogels for biomedical
applications, plus a small tool to encrypt/decrypt it.

## Contents
| File | What it is |
| --- | --- |
| `vault.py` | Password-based encrypt/decrypt tool (PBKDF2-SHA256 200k iters + Fernet AES-128-CBC + HMAC) |
| `hydrogel_bundle.tar.gz.enc` | **Encrypted** archive of 7 open-access source PDFs (compressed) + research notes + trends report + manifest |
| `hydrogel_research.enc` | **Encrypted** research notes / reference list (text only) |
| `hydrogel_medicine_trends_report.enc` | **Encrypted** deep-research report: trends in hydrogel use in medicine (2023–2026) |
| `cakes_catalog_scrape.tar.gz.enc` | **Encrypted** cake catalog — **1,001 products** across Winni India (432), Winni USA (85), Cakes&Bakes UK (72), FNP India (412): `cakes_catalog.xlsx` (sheet per source, data + embedded images), products.json/csv, 1,001 images, manifest. Supersedes the earlier FNP-only and 3-shop scrapes. |
| `Me.zip.enc` | **Encrypted** personal image archive (`Me/` — 8 images). Decrypt to `Me.zip`, then unzip. |

Images and PDFs are compressed to keep the repo small (see git history note below).

Only encrypted data is committed. The raw PDFs (`papers/`), the plaintext notes
(`hydrogel_research.md`), and the unencrypted `.tar.gz` are intentionally **not**
committed (see `.gitignore`).

## Decrypt
Requires Python 3 and the `cryptography` package (`pip install cryptography`).

```bash
# Decrypt the bundle of PDFs + notes
python3 vault.py decrypt hydrogel_bundle.tar.gz.enc hydrogel_bundle.tar.gz
tar -xzf hydrogel_bundle.tar.gz        # -> papers/*.pdf, hydrogel_research.md

# Or just the text notes
python3 vault.py decrypt hydrogel_research.enc hydrogel_research.md
```
You will be prompted for the password.

## Encrypt (to re-create / update)
```bash
python3 vault.py encrypt <infile> <outfile>
```

## Notes
- Only open-access PDFs are included; paywalled references could not be downloaded.
  See `papers/MANIFEST.md` inside the decrypted bundle for the full list.
- The salt is stored at the front of each `.enc` file, so only the password is
  needed to decrypt. If you lose the password, the data is unrecoverable.
