from fastapi import FastAPI, Request, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import httpx
from app.config import settings
import subprocess
import sys

# Initialize FastAPI app
app = FastAPI()

# Mount static files (CSS/JS) and templates
app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")

# Station codes mapped to display names
STATIONS = {
    "A09": "Bethesda",
    "B01": "Gallery Pl-Chinatown (Red)",
    "F01": "Gallery Pl-Chinatown (Green/Yellow)",
    "N01": "McLean",
    "A01": "Metro Center (Red)",
    "C01": "Metro Center (Blue/Orange/Silver)",
    "F05": "Navy Yard-Ballpark",
    "C05": "Rosslyn",
    "A06": "Van Ness-UDC",
    "A04": "Woodley Park-Zoo/Adams Morgan",
}

@app.get("/", response_class=HTMLResponse)
async def read_board(request: Request, station: str | None = Query(default=None)):
    headers = {"api_key": settings.WMATA_API_KEY}
    trains = []

    # Use query parameter if provided, otherwise fall back to the config's STATION_CODE
    selected_station = ""
    if station in STATIONS:
        selected_station = station 
    else:
        selected_station = settings.STATION_CODE
  
    station_name = STATIONS.get(selected_station, selected_station)

    error_message = None

    # Build the WMATA URL dynamically for the chosen station
    wmata_url = f"https://api.wmata.com/StationPrediction.svc/json/GetPrediction/{selected_station}"

    try:
        async with httpx.AsyncClient() as client:
            # Initiate WMATA api response
            response = await client.get(wmata_url, headers=headers, timeout=10.0)

            # Check if response is healthy
            if response.status_code == 200:
                # Get response json data
                data = response.json()

                # Return list of train data
                all_trains = data.get("Trains", [])
                
                # Get the station name
                if all_trains:
                    station_name = all_trains[0].get("LocationName", station_name)

                # Filter out ghost trains (Line: "No")
                trains = [t for t in data.get("Trains", []) if t.get("Line") != "No"][:5]

            # Print message if the response is unhealthy
            else:
                error_message = f"WMATA API returned status {response.status_code}"

    # Throw exception if the API can't be communicated with
    except Exception as e:
        import traceback

        # Print exact error from response
        print("--- DETAILED ERROR LOG ---")
        print(f"Error type: {type(e).__name__}")
        print(f"Error message: {e}")
        traceback.print_exc()
        print("--------------------------")
        error_message = f"Network Error: {type(e).__name__}"
        error_message = "Could not connect to transit network."

    # Return data in a specific format for the frontend
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "trains": trains, 
            "station_name": station_name,
            "stations": STATIONS,
            "selected_station": selected_station,
            "error": error_message
        }
    )


@app.post("/exit")
def exit_kiosk():
    if sys.platform != "win32":
        subprocess.Popen(["pkill", "surf"])
        return {"status": "closing"}
    return {"status": "ignored on windows"}

if __name__ == '__main__':
    import uvicorn
    uvicorn.run("app.main:app", host='127.0.0.1', port=5000, reload=True)
