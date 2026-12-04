# Proto Fleet for Umbrel (Community App Store)

One-click [umbrelOS](https://umbrel.com) package for [Proto Fleet](https://github.com/block/proto-fleet) (`main` @ `ed2ac82`).

## Install on umbrelOS

1. Open your Umbrel dashboard and go to **App Store**.
2. Click **⋯** (top-right) → **Community App Stores**.
3. Paste `https://github.com/pavlenex/umbrel-proto-fleet` and click **Add**.
4. Open **Proto Fleet Community App Store** and install **Proto Fleet**.

## Architecture

- **`web`** (`ghcr.io/pavlenex/umbrel-proto-fleet/client`): Nginx serving the ProtoFleet React UI over HTTP behind Umbrel's `app_proxy` and proxying `/api-proxy/*` to `api:4000`.
- **`api`** (`ghcr.io/pavlenex/umbrel-proto-fleet/api`): `fleetd` + device plugins (`proto`, `antminer`, `asicrs`), tuned with Proto Fleet's `mini` resource profile for 4–8 GB Umbrel hardware.
- **`db`** (`ghcr.io/pavlenex/umbrel-proto-fleet/timescaledb`): PostgreSQL 18 + TimescaleDB storing local miner state and time-series telemetry under `${APP_DATA_DIR}/data/postgres`.
- **Zero-config secrets**: Database password, JWT signing secret, and 32-byte AES-256-GCM master encryption key are derived deterministically per install via Umbrel's `derive_entropy` in `exports.sh`.
