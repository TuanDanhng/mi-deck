# Mi 9T Deck

An open-source desk display and server dashboard for Android phones running Termux. Designed for a repurposed Mi 9T Pro, with no root required for the dashboard itself. The source is public; each running dashboard stays private by default.

## Printable Mi 9T Pro dock

[![Dock CAD render, portrait and landscape](hardware/mi9t-pro/renders/mini_feet.png)](hardware/mi9t-pro/README.md)

[Print guide and CAD sources](hardware/mi9t-pro/README.md) · [STL bundle](hardware/mi9t-pro/Mi9T-Pro-Guard-MiniFeet-NearEdge-STL.zip) · [3MF plate](hardware/mi9t-pro/Mi9T-Pro-Guard-NearEdge.3mf)

## Features

| Mode | What it shows |
| --- | --- |
| **Server** | Free and total storage, available RAM, uptime, battery level, battery temperature, and charging status. Configured local services are checked every 15 seconds. |
| **Deck** | Large, configurable buttons that open websites on the device displaying the Deck. |
| **Màn chờ** (Ambient) | Dark clock with date, battery level and service count. Opt in to keeping the screen awake, and tap again to restore the normal Android screen timeout. |

The ambient mode is a **browser display, not Android lock-screen AOD**. It only keeps the screen awake while the page is visible and the browser grants Screen Wake Lock. There is a small periodic text shift, but it does not prevent OLED burn-in. Use low brightness and turn the mode off when unattended. Exiting ambient mode releases the screen lock; it does not stop the server.

Service checks report whether a loopback TCP port accepts connections. They do not identify the owning process or verify the public website or its Cloudflare Tunnel. This version is read-only: no remote shell, process control, or camera capture.

## Run locally

Requires Python 3.11+; no pip dependencies. On Android, install Termux and the matching Termux:API add-on, then in Termux:

```sh
pkg install python termux-api
cp config.example.json config.local.json  # optional; edit ports and shortcuts
python server_status.py
```

Open **http://127.0.0.1:8765/** on the phone. Desktop Linux can run the same command for development; battery fields may be unavailable without Termux:API. Set `PORT=8766` to test beside an existing dashboard without replacing it.

## Access from another machine

Keep the listener on `127.0.0.1`. Use an existing, trusted SSH server on the phone and verify its host key before connecting. Replace the address with the phone's own LAN or Tailscale IP, not the computer's IP:

```sh
ssh -N -o ExitOnForwardFailure=yes -p 8022 \
  -L 127.0.0.1:8765:127.0.0.1:8765 TERMUX_USER@PHONE_IP
```

Keep the tunnel open and browse to **http://127.0.0.1:8765/** on the computer. Use the same local and remote port. Do not add this dashboard to public Cloudflare ingress.

## Timelapse roadmap

1. **Validate capture:** test the rear camera at 1× through the case window, including behavior while the display is dimmed or off. If the capture API is unreliable in the background, use an Android foreground camera service started explicitly on the phone.
2. **Record reliably:** start/stop a session, save timestamped JPEGs, and stop safely at a configurable free-space limit. Keep frames if encoding fails or recording is interrupted.
3. **Export:** generate an MP4 or copy the original frames to an editing machine over authenticated SSH/SFTP. Add a private clip list and downloads only after capture works. No public camera stream or cloud upload by default.

Camera, uploads, MP4 export, and desktop macro control are **not implemented yet**.

## Tests and contributing

```sh
python -m unittest -v
```

Run the tests before opening a pull request. Use sample URLs and synthetic telemetry in reports; do not attach credentials, private IPs, or recordings. See [AGENTS.md](AGENTS.md) for deployment notes. Licensed under [Apache 2.0](LICENSE).
