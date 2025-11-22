import httpx
import xmltodict
import customtkinter as ctk
from pathlib import Path
from modules.classes import Temperature, Pressure, Humidity, Wind, Visibility
from email.utils import parsedate_to_datetime
from tzlocal import get_localzone

HEADERS = {
    "User-Agent": "BostonAirportWeatherData/1.0 (charlies.retro.computing@gmail.com)",
    "Accept": "application/vnd.noaa.obs+xml",  # NOAA Observations XML
    "Feature-Flags": "forecast_temperature_qv"  # idk what this does
}
STATION_ID = "KBOS"  # Boston Logan International Airport
API_URL = "https://api.weather.gov"
LATEST_OBSERVATIONS_URL = f"{API_URL}/stations/{STATION_ID}/observations/latest"

raw_data = xmltodict.parse(
    xml_input=httpx.get(
        url=LATEST_OBSERVATIONS_URL,
        headers=HEADERS
    ).text
)["current_observation"]
raw_data.pop("image", None)

__import__("pprint").pprint(raw_data)  # for debugging purposes

data: dict[str, str] = raw_data

location = f"{data["location"]} ({data["latitude"]}, {data["longitude"]})"
date = (
    parsedate_to_datetime(data["observation_time_rfc822"])
    .astimezone(get_localzone())
    .strftime("%Y-%m-%d %I:%M %p %Z")
    if isinstance(data["observation_time_rfc822"], str)
    else "Unknown Date"
)

weather_string: str | None = data["weather"]

dewpoint = Temperature(c=float(data["dewpoint_c"]), f=float(data["dewpoint_f"])) if data.get("dewpoint_c") and data.get("dewpoint_f") else None
temperature = Temperature(c=float(data["temp_c"]), f=float(data["temp_f"])) if data.get("temp_c") and data.get("temp_f") else None
barometric_pressure = Pressure(mb=float(data["pressure_mb"]), inhg=float(data["pressure_in"])) if data.get("pressure_mb") and data.get("pressure_in") else None
humidity = Humidity(relative=float(data["relative_humidity"])) if data.get("relative_humidity") else None
wind = Wind(
    direction_cardinal=data["wind_dir"],
    direction_degrees=float(data["wind_degrees"]),
    speed_mph=float(data["wind_mph"]),
    speed_kt=float(data["wind_kt"])
) if data.get("wind_dir") and data.get("wind_degrees") and data.get("wind_mph") and data.get("wind_kt") else None
visibility = Visibility(miles=float(data["visibility_mi"])) if data.get("visibility_mi") else None


class WeatherApp:
    def __init__(self):
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.font_path = (Path(__file__).parent / "modules" / "fonts" / "inter.ttf").resolve().as_posix()

        # Create main window
        self.root = ctk.CTk()
        self.root.title(f"Weather for {location}")
        self.width = 400
        self.root.resizable(False, False)
        self.create_widgets()

    def create_widgets(self):
        main_frame = ctk.CTkFrame(self.root)
        main_frame.pack(padx=15, pady=15, fill="x")

        title_label = ctk.CTkLabel(
            main_frame,
            text=f"Weather in {location}",
            font=ctk.CTkFont(family=self.font_path, size=24, weight="bold"),
            wraplength=self.width - 40
        )
        title_label.pack(pady=(8, 3))

        date_label = ctk.CTkLabel(
            main_frame,
            text=f"Last Updated: {date}",
            font=ctk.CTkFont(family=self.font_path, size=14),
            text_color="gray"
        )
        date_label.pack(pady=(0, 8))

        details_frame = ctk.CTkFrame(main_frame)
        details_frame.pack(padx=8, pady=5, fill="x")

        if weather_string:
            weather_label = ctk.CTkLabel(
                details_frame,
                text=f"{weather_string}",
                font=ctk.CTkFont(family=self.font_path, size=20, weight="bold")
            )
            weather_label.pack(pady=(10, 6))
            first_detail_pady = 1
        else:
            first_detail_pady = (10, 1)

        details = [
            f"Temperature: {temperature.f}°F" if temperature else "Temperature: Unknown",
            f"Dew Point: {dewpoint.f}°F" if dewpoint else "Dew Point: Unknown",
            f"Humidity: {humidity.relative}%" if humidity else "Humidity: Unknown",
            f"Wind: {wind.speed_mph} mph ({wind.direction_cardinal})" if wind else "Wind: Unknown",
            f"Visibility: {visibility.miles} miles" if visibility else "Visibility: Unknown",
            f"Barometric Pressure: {barometric_pressure.inhg} inHg" if barometric_pressure else "Barometric Pressure: Unknown"
        ]

        for i, detail in enumerate(details):
            detail_label = ctk.CTkLabel(
                details_frame,
                text=detail,
                font=ctk.CTkFont(size=14)
            )
            # First item gets special padding, last item gets bottom padding, others get minimal padding
            if i == 0:
                pady = first_detail_pady
            elif i == len(details) - 1:
                pady = (1, 8)  # Bottom padding for last item
            else:
                pady = 1
            detail_label.pack(pady=pady)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    app = WeatherApp()
    app.run()
