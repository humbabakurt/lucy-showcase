# Lucy · Showcase & Interactive Demo

[![Live demo](https://img.shields.io/badge/live%20demo-GitHub%20Pages-8b5cf6)](https://humbabakurt.github.io/lucy-showcase/)
![Data](https://img.shields.io/badge/data-100%25%20synthetic-34d399)
![Dependencies](https://img.shields.io/badge/demo%20dependencies-0-34d399)

**Lucy** is a private AI assistant platform built by [ee-digital](https://ee-digital.ch) (Switzerland) for small businesses: a cockpit assistant, an encrypted vault, isolated sub-bots for customers, and Swiss KMU accounting with MWST support.

This repository is the **public showcase**. The commercial Lucy platform is proprietary and **not** in this repo. What you can try here is a **single-file interactive demo** that runs entirely in your browser on **100% synthetic data**. It has no backend, no CDN, no tracker and no network calls (enforced by a strict Content-Security-Policy).

> **Live demo:** https://humbabakurt.github.io/lucy-showcase/

## Screenshots

| Cockpit | Zero-Knowledge Vault | Isolated Sub-Bots |
|---|---|---|
| ![Cockpit](docs/screenshots/cockpit.png) | ![Vault](docs/screenshots/vault.png) | ![Sub-bots](docs/screenshots/subbots.png) |

## What the demo does

1. **Cockpit:** scripted assistant with quick-command chips, a response action bar (Copy, Save, Share, **.ics reminder download**) and a simulated voice mode (waveform only, no microphone).
2. **Zero-Knowledge Vault:** real **AES-256-GCM** through the browser's `crypto.subtle`. Random 96-bit IV per record, HKDF-SHA256 key derivation, AAD bound to `tenant:record-id`. Inspect the encrypted row, test a 15 s auto-hiding reveal, generate an unbiased 22-character password, and flip one ciphertext bit to watch GCM reject it.
3. **Isolated Sub-Bots:** create bots from 5 templates, chat with them, see the `Zero Vault Access` boundary (a vault request returns `403`), and download an isolated customer setup package (`.md` / `.json`) for a fictional customer, *AlpenBäckerei Muster AG*.
4. **Swiss KMU Accounting:** synthetic invoices with MWST at 8.1% / 2.6% / 3.8%, per-rate summary, country compliance badges (CH active pilot, DE / AT / UK / US preview) and a Zero-Data-Retention routing badge.

UI languages: **EN / DE / TR**.

## Architecture of the real platform

```mermaid
flowchart LR
  U[User / Customer] --> A[Cloudflare Access]
  A --> W[Cloudflare Worker]
  W --> D[(D1: records, audit log)]
  W --> R[(R2: files)]
  W --> V[Zero-Knowledge Vault<br/>AES-256-GCM, random IV, AAD]
  W -->|ZDR routing| O[OpenRouter<br/>zdr=true, data_collection=deny]
  W --> S[Isolated Sub-Bots<br/>no vault, no accounting access]
  V -. never exposed to .-> O
```

Design principles:

- **Access first:** every request passes Cloudflare Access before it reaches the Worker.
- **Secrets never reach the model:** vault values are encrypted at rest, masked in the UI, and never placed in prompts. Secret-looking strings in chat are redacted before they go to a model.
- **Isolation by default:** sub-bots (and customer bots) cannot reach the vault or accounting modules; customers get their own Worker, D1 database and R2 bucket.
- **Zero Data Retention routing** for document OCR and LLM calls.
- **Swiss-first compliance** with a pluggable per-country rule set.

## Related open-source piece

The vault's crypto core is available as a standalone MIT library: [`cf-worker-zero-knowledge-vault`](https://github.com/humbabakurt/cf-worker-zero-knowledge-vault).

## Run locally

```bash
cd docs && python3 -m http.server 8000   # then open http://localhost:8000
```

`crypto.subtle` needs a secure context (`https://` or `localhost`). To run the browser test: `pip install playwright` and `python3 tests/test_demo.py` (needs a Chromium/Chrome install; set the executable path in the script if required).

## Deutsch (kurz)

**Lucy** ist eine private KI-Assistenten-Plattform von [ee-digital](https://ee-digital.ch) für Schweizer KMU. Dieses Repository enthält nur die **interaktive Demo** mit **100% synthetischen Daten** (läuft komplett im Browser, keine Netzwerkaufrufe). Der Tresor nutzt echtes AES-256-GCM per Web-Crypto-API, Sub-Bots sind vom Tresor und von der Buchhaltung isoliert, und die MWST-Sätze 8.1% / 2.6% / 3.8% sind abgebildet. Die kommerzielle Plattform ist proprietär.

## Türkçe (kısa)

**Lucy**, İsviçre'deki KOBİ'ler için [ee-digital](https://ee-digital.ch) tarafından geliştirilen özel bir yapay zekâ asistan platformudur. Bu depoda yalnızca **%100 sentetik veriyle**, tamamen tarayıcıda çalışan **etkileşimli demo** bulunur (ağ çağrısı yok). Kasa, tarayıcının Web Crypto API'siyle gerçek AES-256-GCM kullanır; alt botlar kasadan ve muhasebeden yalıtılmıştır; MWST oranları %8,1 / %2,6 / %3,8 gösterilir. Ticari platform tescillidir.

## Contact

- Company: https://ee-digital.ch
- GitHub: https://github.com/humbabakurt

## License

The demo UI and docs in this repository are released under the **MIT License** (see [LICENSE](LICENSE)). The commercial **Lucy platform** (Worker backend, admin panel, customer deployments, branding) is **proprietary** and not licensed by this repository.
