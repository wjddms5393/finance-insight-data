# FINANCE INSIGHT – OpenDART company directory

This repository stores a normalized company directory generated from the official OpenDART `corpCode.xml` API.

## Automatic updates
GitHub Actions runs daily at 03:17 Korea Standard Time. You can also start it manually from the Actions tab.

## Required secret
Add a repository Actions secret named `OPENDART_API_KEY` containing your 40-character OpenDART API key:

**Settings → Secrets and variables → Actions → New repository secret**

Never put the API key in source files or commit it to this repository.

## Data
- Generated file: `data/corp_codes.json`
- Fields: DART corporate code, Korean name, English name, stock code, modification date.
- Empty `stockCode` means no stock code is listed; it does not guarantee financial statements are available.
- The updater validates the archive and refuses to overwrite existing data if fewer than 10,000 records are parsed.

Source: OpenDART, Financial Supervisory Service.
