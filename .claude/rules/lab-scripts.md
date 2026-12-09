---
paths:
  - "lab-scripts/**"
---

## lab-scripts

Lab-box control scripts (Hermes gateway, low-power mode, Tailscale, `sysup` apt updates), two-letter ssh aliases (`gu`/`gd` = `hermes-lowpower gui on/off`: desktop back or closed without changing the power mode, works with the monitor off; over ssh use `ssh -t`, sudo needs a terminal), MATE launchers. `install.sh` symlinks them into `~/.local/bin`. `setup/miniflux.sh` sets up the RSS server, `vault-transcribe` turns Obsidian voice notes into text, `lmde-vm` starts the LMDE VM (all three: see the `lab-box-services` skill).
