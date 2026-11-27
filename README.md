# SUNWAVE

Terminal tool for crypto wallet analysis. Gathers public on-chain data for an address or domain and shows it in one place. Uses only public APIs: no keys, no registration.

```
  ____  _   _ _   _ __        ___    __     __ _____
 / ___|| | | | \ | |\ \      / / \   \ \   / /| ____|
 \___ \| | | |  \| | \ \ /\ / / _ \   \ \ / / |  _|
  ___) | |_| | |\  |  \ V  V / ___ \   \ V /  | |___
 |____/ \___/|_| \_|   \_/\_/_/   \_\   \_/   |_____|
```

## Features

- **TON**: balance, jettons, NFTs, owned domains, last 50 events
- **EVM** (Ethereum): balance, portfolio value, ERC-20 tokens, Etherscan / Blockscout labels, recent transactions
- **BTC**: balance and incoming funding sources
- **Domain resolution**: `name.t.me`, `@name`, `name.ton`, `name.eth` resolve to a wallet; shows NFT owner, expiry date and linked sites
- **Risk flags**: TON API scam / suspended check, Blockscout scam status for EVM
- **Sources**: every result lists the URLs the data came from, so you can verify it
- Interactive TUI menu and a scriptable CLI with JSON output

## Quick start (Windows)

1. Download and unzip the project
2. Double-click `start.bat`

The script installs Python (via winget) if missing, creates a virtual environment, installs dependencies and launches the app.

## Manual install

Requires Python 3.10+.

```bash
git clone https://github.com/canotcanotcanot/sunwave.git
cd sunwave
python -m pip install -r requirements.txt
python main.py
```

> If `pip.exe` is blocked by your organization's policy (Device Guard / App Control), use `python -m pip` as shown above.

## Usage

### Interactive mode

```bash
python main.py
```

Use ↑ ↓ and Enter to pick an action, or press the number key. `q` goes back / quits.

### CLI mode

```bash
python main.py check <address> [ton|evm|btc] [--json]
```

Examples:

```bash
python main.py check UQ... ton
python main.py check vitalik.eth evm
python main.py check @durov ton --json
python main.py check bc1q... btc
```

The default chain is `ton`. With `--json` the full result is printed as JSON, which is convenient for scripts.

## Project structure

```
sunwave/
├── main.py              # entry point
├── tui.py               # interactive menu
├── cli.py               # command-line mode
├── start.bat            # Windows launcher
├── requirements.txt
├── core/
│   ├── crypto_engine.py # address / domain resolution and analysis
│   ├── cards.py         # terminal output formatting
│   ├── http.py          # HTTP helper with in-memory cache
│   └── ui.py            # colors and console helpers
└── modules/
    ├── crypto_ton.py    # TON (tonapi.io)
    ├── crypto_evm.py    # EVM (JSON-RPC, Blockscout, Etherscan, DeBank, ENS)
    ├── crypto_btc.py    # BTC (mempool.space, blockchain.info)
    └── sanctions.py     # risk flag checks
```

## Data sources

[tonapi.io](https://tonapi.io) · [Blockscout](https://eth.blockscout.com) · [Etherscan](https://etherscan.io) · [DeBank](https://debank.com) · [ENS Ideas](https://ensideas.com) · [mempool.space](https://mempool.space) · [blockchain.info](https://blockchain.info)

Public APIs can rate-limit, change or go offline. If a source is unavailable, the result is marked as incomplete.

## Limitations

- Risk flags are only as good as the underlying public data. **No flags does not mean a wallet is safe.**
- BTC and EVM risk checks are minimal; full sanctions-list screening is not implemented.
- Results depend on third-party APIs and are not guaranteed to be complete or up to date.

## Disclaimer

For informational purposes only. This is not financial, legal or compliance advice. Use at your own risk.

## Author

[@viarapp](https://t.me/viarapp)
