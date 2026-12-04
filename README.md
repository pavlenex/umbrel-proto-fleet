# Proto Fleet for Umbrel (Unofficial Community App Store)

> **Disclaimer:** This is an **unofficial, community-maintained, open-source** Umbrel package for [Proto Fleet](https://github.com/block/proto-fleet). It is **not** affiliated with, endorsed by, or officially supported by Block, Inc. All packaging definitions, helper scripts, and container publishing workflows in this repository are open source under Apache-2.0 and auditable end to end. Report Umbrel packaging issues in [this repository's issue tracker](https://github.com/pavlenex/umbrel-proto-fleet/issues), not upstream.

One-click [umbrelOS](https://umbrel.com) package for [Proto Fleet](https://github.com/block/proto-fleet) — open-source Bitcoin ASIC miner fleet management.

## Install on umbrelOS

1. Open your Umbrel dashboard and go to **App Store**.
2. Click **⋯** (top-right) → **Community App Stores**.
3. Paste `https://github.com/pavlenex/umbrel-proto-fleet` and click **Add**.
4. Open **Proto Fleet Community Store (Unofficial)** and install **Proto Fleet**.

Once installed, click **Open** to create your local administrator account in the browser onboarding flow, then scan your LAN subnet to discover and pair miners (Antminer, BitAxe, NerdAxe, WhatsMiner, Braiins OS, and Proto hardware).

## Architecture & Verifiability

- **`web`** (`ghcr.io/pavlenex/umbrel-proto-fleet/client`): Nginx serving the prebuilt ProtoFleet React UI on port `4400` (fronted by umbrelOS HTTP/HTTPS) and proxying `/api-proxy/*` over loopback to `127.0.0.1:14000`.
- **`api`** (`ghcr.io/pavlenex/umbrel-proto-fleet/api`): `fleetd` + bundled device plugins (`proto`, `antminer`, `asicrs`) running with host networking so automatic LAN subnet discovery finds miners out of the box (API bound strictly to `127.0.0.1:14000`, DB bound strictly to `127.0.0.1:15432`), sized with Proto Fleet's `mini` profile for 4–8 GB Umbrel hardware.
- **`db`** (`ghcr.io/pavlenex/umbrel-proto-fleet/timescaledb`): PostgreSQL 18 + TimescaleDB storing local miner state and time-series telemetry under `${APP_DATA_DIR}/data/postgres`.
- **Reproducible supply chain**: Multi-arch (`linux/amd64` + `linux/arm64`) images are built in public GitHub Actions ([`.github/workflows/publish-images.yml`](.github/workflows/publish-images.yml)) directly from SHA-256-verified `block/proto-fleet` release bundles and pinned by `@sha256:` manifest-list digests.
- **Zero-config per-install secrets**: Database password, JWT signing secret, and the 32-byte AES-256-GCM master encryption key are derived deterministically on your Umbrel device via `derive_entropy` in [`pavlenex-proto-fleet/exports.sh`](pavlenex-proto-fleet/exports.sh).

## Automatic Updates

Updates are **fully automated**:

- **Scheduled sync**: [`.github/workflows/publish-images.yml`](.github/workflows/publish-images.yml) checks `block/proto-fleet` daily at `06:00 UTC` for new stable releases (`>= v0.7.0`). When a new release is published upstream, GitHub Actions automatically verifies checksums, publishes `linux/amd64` + `linux/arm64` GHCR images, updates [`docker-compose.yml`](pavlenex-proto-fleet/docker-compose.yml) and [`umbrel-app.yml`](pavlenex-proto-fleet/umbrel-app.yml) with the new `@sha256:` digests and release notes, and commits directly to `main`. Every Umbrel with this Community Store added automatically receives the **Update** prompt.
- **Manual override**: Maintainers can also package any specific upstream tag or nightly on demand via **Actions → Sync & Publish Multi-Arch Umbrel Release → Run workflow**.

## Exporting for Official `getumbrel/umbrel-apps`

To export an unprefixed `proto-fleet/` package formatted for [`getumbrel/umbrel-apps`](https://github.com/getumbrel/umbrel-apps) (unprefixed `id: proto-fleet`, empty `gallery: []`, and omitted `icon:` per official store rules):

```bash
./scripts/export-official-umbrel-app.sh
```

The exported package is written to `dist/official/proto-fleet/`.

## License

Apache License 2.0 — see [LICENSE](LICENSE). Upstream Proto Fleet is developed by Block, Inc. at [github.com/block/proto-fleet](https://github.com/block/proto-fleet).
