CITIES = {
    "Khon Kaen": (16.44, 102.83),
    "Udon Thani": (17.41, 102.79),
    "Nakhon Ratchasima": (14.97, 102.10),
    "Ubon Ratchathani": (15.24, 104.85),
}

def get_open_meteo(city, kind="weather", start="1940-01-01", end="2025-12-31"):
    # kind = "weather" (รายวัน) หรือ "pm25" (รายชั่วโมง)
    cache = DATA_DIR / f"{kind}_{city.replace(' ', '_')}_{start[:4]}_{end[:4]}.csv"
    if cache.exists():
        return pd.read_csv(cache, parse_dates=["time"])
    lat, lon = CITIES[city]
    params = {"latitude": lat, "longitude": lon, "start_date": start, "end_date": end,
              "timezone": "Asia/Bangkok"}
    if kind == "weather":
        url, key = "https://archive-api.open-meteo.com/v1/archive", "daily"
        params["daily"] = "temperature_2m_max,temperature_2m_min,precipitation_sum"
    else:
        url, key = "https://air-quality-api.open-meteo.com/v1/air-quality", "hourly"
        params["hourly"] = "pm2_5"
    r = requests.get(url, params=params, timeout=120)
    r.raise_for_status()
    df = pd.DataFrame(r.json()[key])
    df["time"] = pd.to_datetime(df["time"])
    df["city"] = city
    df.to_csv(cache, index=False)
    return df

def load_B():
    return pd.concat([get_open_meteo(c, "weather") for c in CITIES], ignore_index=True)
