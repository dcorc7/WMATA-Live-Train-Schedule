# WMATA Live Train Board

A real-time Washington Metro departure board built with FastAPI. It pulls live train predictions from the WMATA API and displays them in a clean, dark "station display" style, similar to the boards you see on the platform. It runs on your computer for development, or on a Raspberry Pi with a small screen as a physical desk or shelf display.

![Live Train Schedule](img/Live_Train_Schedule.png)

## Features

- Live train predictions for WMATA stations, with an on-screen station selector
- Default station configurable via environment variable, or pick one with the `?station=` URL parameter
- Station-style display showing Line (with color), Car count, Destination, and Minutes
- Special `ARR` (arriving) and `BRD` (boarding) statuses
- Filters out "ghost" trains (entries with no line assigned)
- Shows the next 5 departures
- Auto-refreshes every 20 seconds
- Graceful error handling when the WMATA API is unreachable
- Kiosk-friendly: a small exit button (✕) closes the kiosk browser on the Raspberry Pi

## Tech Stack

- **Backend:** Python 3.11, FastAPI, Uvicorn
- **HTTP client:** httpx (async)
- **Templating:** Jinja2
- **Config:** python-dotenv, pydantic-settings
- **Frontend:** HTML, CSS, Google Fonts (Quantico)
- **Data source:** [WMATA Developer API](https://developer.wmata.com/)
- **Hardware (optional):** Raspberry Pi 3 Model A+ with a 7" display

## Physical Display

The board can run on a dedicated Raspberry Pi with a small screen, so it works like a real station sign.

![Live metro board running on the Raspberry Pi display (Red Line)](img/live_display_van_ness.jpeg)

*Van Ness-UDC on the 7" display. This station is only served by the Red Line, so every row shows the same line badge, with trains heading to Shady Grove and Glenmont. Times count down live and switch to `ARR` and `BRD` as trains pull in.*


![Live metro board running on the Raspberry Pi display (Multiple Lines)](img/live_display_rosslyn.jpeg)

*Rosslyn on the same display. Several lines share this station, so the colored badges show which line each train is on. Switch stations with the dropdown at the top of the board.*


### Hardware

| Part | Notes | Link |
| ---- | ----- | ---- |
| Raspberry Pi 3 Model A+ | Quad-core 1.4 GHz, 512 MB RAM, built-in dual-band Wi-Fi. Purchased as a CanaKit Basic Kit (16 GB microSD card, 2.5A power supply, heatsink). | [Raspberry Pi 3 Model A+](https://www.raspberrypi.com/products/raspberry-pi-3-model-a-plus/) |
| Hosyond 7" IPS touchscreen display | 800x480 DSI display that connects to the Pi with a ribbon cable. Touch is not needed for this project. | [Amazon listing](https://www.amazon.com/gp/product/B0D3QB7X4Z?ref=ppx_pt2_dt_b_prod_image&th=1) |
| microSD card reader | Needed to flash the OS if your computer has no SD slot | |
| Case or mount (optional) | Holds the screen and Pi together | |

### Assembly

1. Attach the Raspberry Pi to the back of the display (microSD card *MUST* be flashed with Raspberry Pi OS before assembly).
2. Connect the display's ribbon cable to the Pi's DSI display port.
3. Connect the display's power wires or cable as described in its manual.
4. Plug in the Pi's power supply.

### Raspberry Pi setup
 
1. **Flash the OS.** In Raspberry Pi Imager, choose Raspberry Pi OS (64-bit) with desktop. In the settings, preset the hostname, username/password, Wi-Fi, SSH and timezone.
   
2. **Install the app** on the Pi:
   
   ```bash
   sudo apt update && sudo apt full-upgrade -y
   sudo apt install -y git python3-venv surf
   git clone <your-repo-url> WMATA-Live-Train-Schedule
   cd WMATA-Live-Train-Schedule
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

   Then create the `.env` file (see [Configure environment variables](#installation)).

3. **Start the server on boot.** Create a systemd service at `/etc/systemd/system/wmata-app.service`. Replace `[user]` with your username and adjust the folder name if yours differs:
   
   ```ini
   [Unit]
   Description=WMATA Live Train Schedule Server
   After=network.target
   
   [Service]
   User=[user]
   WorkingDirectory=/home/[user]/WMATA-Live-Train-Schedule
   ExecStart=/home/[user]/WMATA-Live-Train-Schedule/venv/bin/python -m app.main
   Restart=always
   RestartSec=3
   
   [Install]
   WantedBy=multi-user.target
   ```

   Then enable and start it (you only need to do this once):

   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now wmata-app
   ```
   
   `enable` makes it start on every boot, and `--now` starts it immediately. Check it with `systemctl status wmata-app`.

4. **Open the board fullscreen on login.** Create `~/.config/autostart/wmata-kiosk.desktop`:

   ```ini
   [Desktop Entry]
   Type=Application
   Name=WMATA Train Kiosk
   Exec=bash -c "sleep 2 && surf -F http://localhost:5000"
   ```

   Desktop environments run every `.desktop` file in `~/.config/autostart/` automatically when you log in. The short `sleep` gives the server a moment to be ready before `surf` loads the page.

5. In `raspi-config`, enable desktop autologin and turn screen blanking off, then reboot. The Pi will boot, start the server, log in, and open the board fullscreen.
 
   The ✕ button on the board runs `pkill surf` on the Pi, which closes the kiosk browser.
 
**How startup works:** two separate pieces start the board. The systemd service starts the server at boot, before anyone logs in. The `.desktop` autostart file starts the browser when the desktop session begins. Both run automatically because of how they were registered, not because of the folder the project lives in.

## Project Structure

```
Metro_Train_Schedules/
├── app/
│   ├── static/
│   │   ├── css/style.css         # Board styling
│   │   └── js/main.js            # Frontend scripts
│   ├── templates/
│   │   └── index.html            # Departure board template
│   ├── __init__.py
│   ├── config.py                 # Settings loaded from environment
│   └── main.py                   # FastAPI app and routes
├── img/
│   ├── Live_Train_Schedule.png
│   └── hardware/                 # Photos of the physical display
├── .env.example                  # Example environment variables
├── .gitignore
├── requirements.txt
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- A free WMATA API key from the [WMATA Developer Portal](https://developer.wmata.com/)

### Installation

1. **Clone the repository**

   ```bash
   git clone <your-repo-url>
   cd Metro_Train_Schedules
   ```

2. **Create and activate a virtual environment**

   ```bash
   python -m venv venv

   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1

   # macOS / Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   Copy the example file and add your API key:

   ```bash
   cp .env.example .env
   ```

   Then edit `.env`:

   ```env
   WMATA_API_KEY=your_api_key_here
   STATION_CODE=A06 (or your preferred station)
   ```

   | Variable        | Description                                                              | Default  |
   | --------------- | ------------------------------------------------------------------------ | -------- |
   | `WMATA_API_KEY` | Your WMATA API primary key                                               | *(none)* |
   | `STATION_CODE`  | Station shown when no `?station=` is given (`A06` = Van Ness-UDC)        | `A06`    |

### Run the App

```bash
python -m app.main
```

Or run Uvicorn directly:

```bash
uvicorn app.main:app --host 127.0.0.1 --port 5000 --reload
```

Then open [http://127.0.0.1:5000](http://127.0.0.1:5000) in your browser.

## Choosing a Station

Use the dropdown at the top of the board, or add the station to the URL, for example `http://127.0.0.1:5000/?station=C05`.

Stations included by default (can be changed to your liking):

| Code  | Station           |
| ----- | ----------------- |
| `N01` | McLean            |
| `C05` | Rosslyn           |
| `A06` | Van Ness-UDC      |
| `A04` | Woodley Park-Zoo  |

To add more, add an entry to the `STATIONS` dictionary in `app/main.py`. Find station codes in the [WMATA Stations API](https://developer.wmata.com/docs/services/5476364f031f590f38092507/operations/5476364f031f5909e4fe3311).

## How It Works

1. A request to `/` reads the selected station (from `?station=` or `STATION_CODE`) and makes an async call to WMATA's `StationPrediction` endpoint.
2. Trains with no line assigned (`Line: "No"`) are filtered out and the first 5 remaining are kept.
3. The station name comes from the API response, falling back to the name in `STATIONS`.
4. Jinja2 renders `index.html` with the train data (or an error message if the API call fails).
5. A `<meta http-equiv="refresh">` tag reloads the page every 20 seconds to keep times current.
6. The ✕ button sends a `POST /exit` request, which closes the `surf` kiosk browser on Linux. On Windows it does nothing.

## Security Notes

- Never commit your `.env` file. It is listed in `.gitignore`; use `.env.example` to document required variables.
- Keep your WMATA API key private.
- The `/exit` route is meant for a local kiosk. The app binds to `127.0.0.1`, so it isn't reachable from other devices.


## Acknowledgments

- Train data provided by [WMATA](https://developer.wmata.com/)
- Font: [Quantico](https://fonts.google.com/specimen/Quantico) via Google Fonts
- Hardware: [Raspberry Pi 3 Model A+](https://www.raspberrypi.com/products/raspberry-pi-3-model-a-plus/)