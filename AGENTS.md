# Mi 9T Deck — development and deployment

- Run `python -m unittest -v` from the repo root. `server_status.py` and `server_deck.html` travel together. Keep `config.local.json`, recordings, private endpoints, keys and logs out of Git.
- Deploy as a normal Termux user into a separate `~/mi9t-deck/`. Start with `PORT=8766 python server_status.py`; test on the phone at `http://127.0.0.1:8766/`, and optionally forward the same port via SSH over LAN/Tailscale. Verify metrics and the ambient toggle on the actual phone. Do not replace the existing dashboard or change Cloudflare routes for other sites.
- Once approved and tested, add a separate Termux:Boot hook with a single-instance lock; do not overwrite existing hooks. Verify actual startup after reboot and unlock. Reboot persistence is not installed by this repository.
- Timelapse media must stay private and outside the repository; see the README roadmap. Do not claim Android background camera support without testing the target phone.
