---
name: lab-box-services
description: Lab box services set up outside the repo code - Miniflux RSS server (ReadYou/Fever, http://lab/), Obsidian voice notes (Syncthing + Whisper vault-transcribe), LMDE libvirt VM, and lab-scripts commands (hermes-lowpower, gu/gd, sysup). Use when using, debugging or changing any of these.
---

## lab-scripts

Lab-box control scripts (Hermes gateway, low-power mode, Tailscale, `sysup` apt updates), two-letter ssh aliases (`gu`/`gd` = `hermes-lowpower gui on/off`: desktop back or closed without changing the power mode, works with the monitor off; over ssh use `ssh -t`, sudo needs a terminal), MATE launchers. `install.sh` symlinks them into `~/.local/bin`. `setup/miniflux.sh` sets up the RSS server, `vault-transcribe` turns Obsidian voice notes into text, `lmde-vm` starts the LMDE VM (all three: see the `lab-box-services` skill).

## Miniflux (RSS server)

Self-hosted feed reader on the lab box, read on Android in ReadYou · [https://lab.aegean-komodo.ts.net](https://lab.aegean-komodo.ts.net) (tailnet only). Set up 2026-11-30 by `lab-scripts/setup/miniflux.sh` (`sudo bash`, re-runnable; run it in a normal terminal, since sudo can't prompt through Claude's shell).

- Miniflux and Postgres come from **apt, not Docker**, because `hermes-lowpower` stops Docker; both keep running in low-power mode.
- Postgres is reached over its Unix socket with peer auth (OS user `miniflux` = DB role `miniflux`), so there is no database password. Config: `/etc/miniflux/miniflux.conf` (`DATABASE_URL`, `LISTEN_ADDR=127.0.0.1:8070`, `BASE_URL`, polling below). Port 8080 is taken.
- Polling: `POLLING_FREQUENCY=15`, `SCHEDULER_ROUND_ROBIN_MIN_INTERVAL=30` (2026-12-03). Miniflux doesn't fetch at startup, only one `POLLING_FREQUENCY` later, and the box is often on for under an hour, so with the default 60 most sessions fetched nothing. A 60-minute minimum interval also made each feed due just after the hourly check, so feeds refreshed every 2 hours. Check fetches with `journalctl -u miniflux | grep 'Created a batch'`.
- `tailscale serve --bg --https=443 http://127.0.0.1:8070` puts it on the box's MagicDNS name with a real certificate. Check with `tailscale serve status`.
- Short address: **http://lab/** (any path) 301s to the full https address. `lab-scripts/bin/lab-redirect` (user service `lab-redirect.service`, 127.0.0.1:8071) behind `tailscale serve --bg --http=80 http://127.0.0.1:8071` (2026-12-06). Don't proxy Miniflux itself on plain http: its https `BASE_URL` makes the session cookie Secure, so login would loop. `https://lab` can't work, since the certificate only covers the full name.
- ReadYou uses the **Fever** account type (`https://lab.aegean-komodo.ts.net/fever/`) with the separate app login from Miniflux **Settings → Integrations → Fever**, not the web login. Don't use ReadYou's Google Reader type: ReadYou 0.16.2 sends decimal item IDs in the long form that Miniflux parses as hex (entry 476 becomes 0x476 = 1142), so most posts never load (`googlereader: no items returned from the database for item IDs` in `journalctl -u miniflux`) and low IDs can show the wrong post.
- The server address needs the trailing slash: `/fever` without it is a 404. A working sync logs `[Fever] User authenticated successfully` per request; a bad key logs `[Fever] No user found with the API key provided`. If neither appears, the app isn't reaching Miniflux (wrong address, or Tailscale off on the phone).
- Reset the web login: `sudo -u miniflux miniflux -c /etc/miniflux/miniflux.conf -reset-password`.
- The Debian package starts Miniflux on install with its own config and crash-loops into systemd's start limit; run `systemctl reset-failed miniflux` before restarting. On a package upgrade, keep the local `miniflux.conf` if ucf asks.

## Obsidian voice notes (Syncthing + Whisper)

Phone Obsidian vault synced to the lab box, where voice recordings are transcribed into the notes. Set up 2026-12-02.

- Syncthing (apt, user service `syncthing.service`, GUI 127.0.0.1:8384) syncs the phone's `Documents/MRD_Obsid_notes` (Syncthing-Fork on the Pixel 7a) with `~/Obsidian/MRD_Obsid_notes`. Folder id `rknry-3ugp4`, send & receive, trash-can versioning for 30 days on the lab side. The lab `.stignore` skips `.obsidian/workspace*.json` and `.obsidian/cache`. The phone connects over Tailscale or the LAN.
- `lab-scripts/bin/vault-transcribe` runs every 2 minutes from the user timer `vault-transcribe.timer`. It transcribes new audio files with faster-whisper `medium` (int8, 4 threads, nice 19, because the box has reset under all-core load) and writes a `> [!quote] Transcript (Whisper, unedited)` callout under the note's `![[recording]]` embed. A recording no note embeds goes into today's daily note (`Daily Journal/`). Files younger than 60 s are left for the next run.
- State: `~/.local/state/vault-transcribe/done.json`. A failed file is marked `error`; delete its entry to retry. `vault-transcribe --list` previews; `VT_MODEL`, `VT_LANG` override the defaults.
- Setup: `bash lab-scripts/setup/vault-transcribe.sh` (no sudo) builds `~/.local/share/vault-transcribe/venv`. It pins `av<16`: PyAV 16 dropped the `metadata_errors` argument faster-whisper still passes.
- Obsidian's Audio recorder core plugin is on, with start/stop on the mobile toolbar. To change `.obsidian/` settings from the lab box, force-stop Obsidian on the phone first (`adb shell am force-stop md.obsidian`), or it writes its own copy back.

## LMDE VM (libvirt)

LMDE 6 Cinnamon guest on the lab box's QEMU/KVM, installed 2026-12-03. Domain `lmde6` on `qemu:///system` (no sudo: `tester` is in `kvm` + `libvirt`): 4 vCPUs (keep VMs small; the box has reset under all-core load), 4 GB RAM, UEFI + Secure Boot, `default` NAT network.

- Disk `/hdd/home/tester/vms/lmde6.qcow2` (40 GB, grows on use); ISOs live in `/hdd/home/tester/ISOs/`.
- Launcher: "LMDE VM" desktop icon → `lab-scripts/bin/lmde-vm` starts the domain if needed and opens `virt-manager --show-domain-console`; its "Shut down" action / `lmde-vm stop` does an ACPI shutdown.
- Display is **VNC** (127.0.0.1), not SPICE: `gir1.2-spiceclientgtk-3.0` isn't installed, so virt-manager can't open SPICE consoles. Installing it (sudo) would allow SPICE back (clipboard, auto-resize).
- `virt-install --cdrom` ejects the ISO once the domain is restarted; to boot the installer again, re-attach it with `virt-xml lmde6 --edit target.dev=sda --disk path=<iso>` and `--boot cdrom,hd`. Booted with an empty CD and no OS, OVMF drops into its setup menu.
