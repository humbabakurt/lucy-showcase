# Lucy · Showcase & Interactive Demo

[![Live demo](https://img.shields.io/badge/live%20demo-GitHub%20Pages-8b5cf6)](https://humbabakurt.github.io/lucy-showcase/)
![Data](https://img.shields.io/badge/data-100%25%20synthetic-34d399)
![Dependencies](https://img.shields.io/badge/demo%20dependencies-0-34d399)

**Lucy** is a private AI assistant platform built by [ee-digital](https://ee-digital.ch) (Switzerland) for small businesses: a cockpit assistant, an encrypted vault, isolated sub-bots for customers, and Swiss KMU accounting with MWST support.

This repository is the **public showcase**. The commercial Lucy platform is proprietary and **not** in this repo. What you can try here is a **single-file interactive demo** that runs entirely in your browser on **100% synthetic data**. It has no backend, no CDN, no tracker and no network calls (enforced by a strict Content-Security-Policy).

> **Live demo:** https://humbabakurt.github.io/lucy-showcase/

> **Status (2026-12-14):** the showcase now covers the latest Lucy work. The features marked **NEW** below were built and tested in **isolated copies** and are **not yet live in production**. All demo data is **[EXAMPLE]** data.

## Screenshots

| Cockpit | Zero-Knowledge Vault | Isolated Sub-Bots |
|---|---|---|
| ![Cockpit](docs/screenshots/cockpit.png) | ![Vault](docs/screenshots/vault.png) | ![Sub-bots](docs/screenshots/subbots.png) |

## NEW · tested in isolated copies (not live in production yet)

Screenshots below come from isolated test copies of the panel and show **[ÖRNEK] / [EXAMPLE]** data only (right-hand panel cropped).

| Appointments | Choice buttons ("Which one should we do?") | Purchase research |
|---|---|---|
| ![Appointment calendar](docs/screenshots/new-termin-calendar.png) | ![Bot asks with choice buttons](docs/screenshots/new-termin-bot-choices.png) | ![Purchase research form](docs/screenshots/new-purchase-form.png) |

| Seller table | Rejected sellers | Sector adaptation |
|---|---|---|
| ![Seller table with totals](docs/screenshots/new-purchase-table.png) | ![Rejected sellers with reasons](docs/screenshots/new-purchase-rejected.png) | ![Sector adaptation and learning](docs/screenshots/new-sector-learning.png) |

| Cameras (simulated) | Two-step approval | Smart devices |
|---|---|---|
| ![Camera grid, simulated cameras](docs/screenshots/new-cameras-grid.png) | ![Critical action needs approval](docs/screenshots/new-cameras-approval.png) | ![Smart devices via Home Assistant](docs/screenshots/new-smart-devices.png) |

### Feature list (English)

- **v8:** *"Which one should we do?"* choice buttons after a question; security hardening (subscription gate answers `402` on customer write endpoints when the subscription is inactive, search without `LIKE` patterns, atomic rate limits); a bridge liveness badge (green < 60 s, yellow up to 5 min, red after that, grey when not paired).
- **Appointment management:** calendar with quick add / cancel, a free-slot engine, customer bots that find free times and book, move and cancel appointments. The bot learns from bookings, cancellations and no-shows and orders its suggestions accordingly; changes to duration, reminders or FAQ are only *suggested* and need approval. Notifications are written in 5 languages but only queued (sending is off). Not yet: Google/Outlook sync (`.ics` export exists), deposits, several staff members or rooms.
- **Purchase research bot:** you type a product; the bot finds sellers, reads each seller's page itself, adds product + shipping + estimated tax, checks shipping to your country and lists the best 3 sellers with a trust score (HTTPS, imprint, domain age, Trustpilot, warning lists). Suspicious sellers are listed separately with the reason. What it cannot read is shown as *"unknown"*, never made up. There is **no buy button**; price tracking only. Limits: sites with bot protection cannot be read, EU customs above 150 EUR show as unknown.
- **Sector adaptation:** at setup the customer picks one of **10 sectors** (hairdresser, restaurant, car service, construction, health, retail, real estate, cleaning, consulting, other). The bot starts with that sector's role, tone, quick actions and legal notes and improves with use: unanswered questions and 👍/👎/"didn't know this" feedback produce FAQ and instruction suggestions. **Nothing is applied without the customer's approval**; every change is a version that can be undone.
- **Cameras & smart systems:** one panel with camera grid, live view, PTZ, event list, devices by room and a "tell Lucy" chat, working with Home Assistant and MQTT. Critical actions (unlock, switch off alarm, open door) need a **two-step human approval**; the bot cannot confirm them. Camera passwords stay on the customer's side (gateway on a Raspberry Pi or mini PC); video stays on the gateway. **Honest status:** the tests used a real Home Assistant and MQTT but **simulated cameras** (test pattern + ONVIF simulator); real-brand cameras (e.g. Hikvision, Reolink) are not tested yet.

### Roadmap

| Item | Status |
|---|---|
| v8 (choice buttons, hardening, bridge badge) | tested in isolated copy |
| Appointments, purchase research, sector adaptation, cameras & smart systems | tested in isolated copy |
| **Robots & universal automation interface** | **in development** |
| Google / Outlook calendar sync | open |
| E-mail / SMS notifications (needs a provider and approval) | open |
| Test with real-brand cameras (first customer) | open |

The interactive demo has a tab for each of these (**What's new**, **Appointments**, **Purchase research**, **Sector adaptation**, **Cameras & smart**) with clearly labelled **[EXAMPLE]** data.

## What the demo does

1. **Cockpit:** scripted assistant with quick-command chips, a response action bar (Copy, Save, Share, **.ics reminder download**) and a simulated voice mode (waveform only, no microphone).
2. **Zero-Knowledge Vault:** real **AES-256-GCM** through the browser's `crypto.subtle`. Random 96-bit IV per record, HKDF-SHA256 key derivation, AAD bound to `tenant:record-id`. Inspect the encrypted row, test a 15 s auto-hiding reveal, generate an unbiased 22-character password, and flip one ciphertext bit to watch GCM reject it.
3. **Isolated Sub-Bots:** create bots from 5 templates, chat with them, see the `Zero Vault Access` boundary (a vault request returns `403`), and download an isolated customer setup package (`.md` / `.json`) for a fictional customer, *AlpenBäckerei Muster AG*.
4. **Swiss KMU Accounting:** synthetic invoices with MWST at 8.1% / 2.6% / 3.8%, per-rate summary, country compliance badges (CH active pilot, DE / AT / UK / US preview) and a Zero-Data-Retention routing badge.

5. **What's new:** clickable choice buttons, a bridge liveness badge simulator (green / yellow / red / grey), the v8 hardening list and the status roadmap.
6. **Appointments:** example week calendar; click a free slot and the "bot" books it, cancel / no-show, popular times, an approval-gated suggestion.
7. **Purchase research:** example sellers with a trust-score breakdown, total price (product + shipping + tax), "unknown" where data is missing, rejected sellers with reasons, switch the destination country and watch sellers drop out.
8. **Sector adaptation:** all 10 sectors, feedback buttons, a suggestion that needs approval, version history with restore.
9. **Cameras & smart:** clearly marked **simulated** camera tiles, device toggles, chat commands and a two-step approval flow for unlocking a door.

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

`crypto.subtle` needs a secure context (`https://` or `localhost`). To run the browser test: `pip install playwright` and `python3 tests/test_demo.py` (and `python3 tests/test_demo_new.py` for the new tabs) (needs a Chromium/Chrome install; set the executable path in the script if required).

## Deutsch (kurz)

**Lucy** ist eine private KI-Assistenten-Plattform von [ee-digital](https://ee-digital.ch) für Schweizer KMU. Dieses Repository enthält nur die **interaktive Demo** mit **100% synthetischen Daten** (läuft komplett im Browser, keine Netzwerkaufrufe). Der Tresor nutzt echtes AES-256-GCM per Web-Crypto-API, Sub-Bots sind vom Tresor und von der Buchhaltung isoliert, und die MWST-Sätze 8.1% / 2.6% / 3.8% sind abgebildet. Die kommerzielle Plattform ist proprietär.

**Neu (in isolierten Kopien getestet, noch nicht produktiv):** Terminverwaltung (Kalender, freie Zeiten, Bot bucht und lernt), Einkaufsrecherche-Bot (Vertrauens-Score, Gesamtpreis, aussortierte Händler, nichts erfunden, kein Kaufen-Button), Branchenanpassung (10 Branchen, Lernschleife, nichts ohne Freigabe, Versionen mit Rückgängig), Kameras & Smart-Systeme (Home Assistant / MQTT, zweistufige Freigabe für kritische Aktionen, Passwörter bleiben beim Kunden; die Kameras waren im Test **simuliert**) sowie v8 (Auswahl-Buttons «Was sollen wir machen?», Sicherheits-Härtung, Bridge-Anzeige). **Roboter & universelle Automations-Schnittstelle: in Entwicklung.** Die Demo zeigt alles mit [BEISPIEL]-Daten.

## Türkçe (kısa)

**Lucy**, İsviçre'deki KOBİ'ler için [ee-digital](https://ee-digital.ch) tarafından geliştirilen özel bir yapay zekâ asistan platformudur. Bu depoda yalnızca **%100 sentetik veriyle**, tamamen tarayıcıda çalışan **etkileşimli demo** bulunur (ağ çağrısı yok). Kasa, tarayıcının Web Crypto API'siyle gerçek AES-256-GCM kullanır; alt botlar kasadan ve muhasebeden yalıtılmıştır; MWST oranları %8,1 / %2,6 / %3,8 gösterilir. Ticari platform tescillidir.

**Yeni (ayrı kopyalarda test edildi, henüz canlıda değil):** termin yönetimi (takvim, boş saat, bot termin verir ve öğrenir), satın alma araştırma botu (güven puanı, toplam fiyat, elenen satıcılar, uydurma yok, satın al düğmesi yok), sektöre göre uyarlama (10 sektör, öğrenme döngüsü, onaysız hiçbir şey uygulanmaz, sürümler ve geri alma), kameralar ve akıllı sistemler (Home Assistant / MQTT, kritik işlerde iki adımlı onay, şifreler müşteride kalır; testte kameralar **simüleydi**) ve v8 (“Hangisini yapalım?” seçenek düğmeleri, güvenlik sıkılaştırma, köprü canlılık rozeti). **Robotlar ve evrensel otomasyon arayüzü: geliştiriliyor.** Demo her şeyi [ÖRNEK] verilerle gösterir.

## Contact

- Company: https://ee-digital.ch
- GitHub: https://github.com/humbabakurt

## License

The demo UI and docs in this repository are released under the **MIT License** (see [LICENSE](LICENSE)). The commercial **Lucy platform** (Worker backend, admin panel, customer deployments, branding) is **proprietary** and not licensed by this repository.
