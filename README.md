# BirdNET-Go user manual

A short operating manual for running [BirdNET-Go](https://github.com/tphakala/birdnet-go) on a Raspberry Pi: where the dashboard is, how to get into the Pi, and what to do when something breaks. Last updated 21 December 2026.

This is a personal, unofficial guide compiled from the official docs, plus a few standard Raspberry Pi and Mac commands. The commands have not all been tested on a live setup.

- [Quick reference](#quick-reference)
- [Everyday use](#everyday-use)
- [Terminal access to the Pi](#terminal-access-to-the-pi)
- [Start, stop, update and logs](#start-stop-update-and-logs)
- [Settings worth knowing](#settings-worth-knowing)
- [Backups and storage](#backups-and-storage)
- [Troubleshooting](#troubleshooting)
- [Sources](#sources)

## Quick reference

The dashboard is a web page at `http://<Pi address>:8080`, and the terminal is `ssh <username>@<Pi address>`.

| What | Value |
| --- | --- |
| Pi IP address | Looks like `192.168.x.x` |
| Pi name | `raspberrypi.local` unless renamed at setup |
| Pi username | Chosen when the SD card was set up |
| Dashboard | `http://<Pi address>:8080` |
| Terminal | `ssh <username>@<Pi address>` |

Keep your own address, username and passwords somewhere private, not in this public repo.

### Find the Pi's address

1. Check that the Pi has power and is on the same network as your computer.
2. Try `http://raspberrypi.local:8080` in a browser.
3. If that fails, open the router's app or admin page and look for the Pi in the list of connected devices.
4. With a screen and keyboard on the Pi, run `hostname -I` for the address, `hostname` for the name and `whoami` for the username.
5. Reserve that address for the Pi in the router's settings so it stays the same.

The commands below assume BirdNET-Go was installed with its standard `install.sh` script. To check, run `systemctl status birdnet-go` on the Pi. If it says the unit could not be found, it was installed another way and the start, stop and update commands will differ.

## Everyday use

Everything routine happens in the dashboard. Menu names can shift a little between versions.

| I want to | Go to |
| --- | --- |
| See what was heard and play the clip | Dashboard, then open a detection |
| Correct a wrong species | The detection's details page |
| Find or bulk-delete junk detections | Search, filtered by species |
| See every species so far | Analytics > Species, period set to All |
| Listen live | The microphone/level icon in the header: pick a source, press play |
| Check the system or back up the database | System > Health, System > Database |

## Terminal access to the Pi

At home, use SSH from the Terminal app on a Mac:

```bash
ssh <username>@<Pi address>
```

The first time, type `yes` to accept the device, then enter the Pi's password. Nothing appears as you type it. Type `exit` to leave.

### From a browser or away from home

[Raspberry Pi Connect](https://connect.raspberrypi.com) gives a terminal in the browser, but only if it was turned on for the Pi. Sign in with a Raspberry Pi ID, choose the device, then Connect via > Remote shell.

To turn it on (Raspberry Pi OS Bookworm or later), run these on the Pi and open the link the second one prints:

```bash
rpi-connect on
rpi-connect signin
loginctl enable-linger
```

The last line keeps it available after a reboot when nobody is logged in.

## Start, stop, update and logs

BirdNET-Go starts by itself when the Pi boots. Run these on the Pi, after connecting with SSH.

| Task | Command |
| --- | --- |
| Is it running? | `sudo systemctl status birdnet-go` |
| Restart | `sudo systemctl restart birdnet-go` |
| Stop | `sudo systemctl stop birdnet-go` |
| Start | `sudo systemctl start birdnet-go` |
| Last 50 log lines | `sudo journalctl -u birdnet-go -n 50` |
| Live log (Ctrl+C to leave) | `sudo journalctl -fu birdnet-go` |
| Reboot the Pi | `sudo reboot` |
| Shut down before unplugging | `sudo shutdown -h now` |

### Update

Download a fresh installer and run it as the normal user, without `sudo`:

```bash
curl -fsSL https://github.com/tphakala/birdnet-go/raw/main/install.sh -o install.sh
bash ./install.sh
```

Choose **Check for updates**, which keeps settings and data. The same menu can go back to an earlier version. Do not choose **Fresh installation**, which is destructive.

Running the installer with `sudo` creates a second, separate copy under `/root`.

## Settings worth knowing

Change settings in the dashboard where possible. They are stored in `~/birdnet-go-app/config/config.yaml`. The values below are from the project's sample file, so yours may differ.

| Setting | What it does | Sample value |
| --- | --- | --- |
| Latitude and longitude | Limits results to birds likely at that location | Must be set |
| Confidence threshold | Higher means fewer false detections and more missed birds | 0.7 |
| Dynamic threshold | Lowers the bar for a species after a confident detection | On |
| False-positive filter | Strictness from 0 to 5; 3 is balanced | Not in sample |
| Privacy filter | Guards against keeping clips with human speech | Off |
| Dog bark filter | Reduces false detections caused by barking | Off |
| BirdWeather | Shares detections publicly; needs a station token | Off |
| Clip retention | Deletes old clips by age or disk use | By disk use, 80% |

The microphone is under Settings > Audio, excluded species under Settings > BirdNET > Species, and the dashboard password under Settings > Security.

## Backups and storage

The easiest backup is the button under System > Database in the dashboard. Back up before updates, and keep a copy off the Pi because SD cards fail.

| What | Where on the Pi |
| --- | --- |
| Settings | `~/birdnet-go-app/config/config.yaml` |
| Detections database | `~/birdnet-go-app/data/` (files ending in `.db`) |
| Audio clips | `~/birdnet-go-app/data/clips/` |

To copy the settings and database to a Mac, stop BirdNET-Go on the Pi, run this in the Mac's Terminal, then start it again:

```bash
mkdir -p ~/birdnet-backup
scp '<username>@<Pi address>:birdnet-go-app/config/config.yaml' ~/birdnet-backup/
scp '<username>@<Pi address>:birdnet-go-app/data/*.db*' ~/birdnet-backup/
```

Each run overwrites the previous copy. The settings file can contain passwords and tokens, so keep it private.

Check free space on the Pi with `df -h` and the size of the clips with `du -sh ~/birdnet-go-app/data/clips`. The project advises staying below 80% full.

## Troubleshooting

Start with the status and log commands above; a restart is safe to try first.

| Problem | Try |
| --- | --- |
| Dashboard won't load | Check the address includes `:8080` and starts with `http://`. If SSH works, check the status and restart. If SSH fails too, check the Pi's power and network. |
| `.local` name fails | Use the IP address instead |
| No detections | Listen live to confirm there is sound, then check the location and confidence threshold |
| No microphone | Run `arecord -l` on the Pi. If nothing is listed, reseat the USB microphone and reboot. |
| Too many wrong birds | Raise the threshold or the false-positive filter, or exclude the species |
| Log says processing time exceeded buffer interval | The Pi can't keep up: turn off extra models or reduce overlap |
| Disk filling up | Shorten clip retention |
| Wrong times on detections | Check the `TZ=` line in `/etc/systemd/system/birdnet-go.service`, then run `sudo systemctl daemon-reload` and restart |

### Forgotten dashboard password

This turns the dashboard login off, so set a new password straight away under Settings > Security. It saves a copy of the settings file first.

```bash
docker exec birdnet-go reset_auth.sh /config/config.yaml
sudo systemctl restart birdnet-go
```

The official command leaves out the file path. It is added here because the script does not appear to look in `/config` by itself; this has not been tested. If Docker reports permission denied, put `sudo` in front.

## Sources

- BirdNET-Go: [README](https://github.com/tphakala/birdnet-go), [installation](https://github.com/tphakala/birdnet-go/wiki/installation), [guide](https://github.com/tphakala/birdnet-go/wiki/BirdNET-Go-Guide), [FAQ](https://github.com/tphakala/birdnet-go/wiki/FAQ), [security](https://github.com/tphakala/birdnet-go/wiki/security), [hardware](https://github.com/tphakala/birdnet-go/wiki/hardware)
- Raspberry Pi: [remote access](https://www.raspberrypi.com/documentation/computers/remote-access.html), [Connect](https://www.raspberrypi.com/documentation/services/connect.html)
