import streamlit as st
import openmeteo_requests
import pandas as pd
import requests_cache
from retry_requests import retry
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import weibull_min


st.title("Windkraft-Standortanalyse")

latitude = st.number_input("Breitengrad", value=51.22)
longitude = st.number_input("Längengrad", value=6.78)

if st.button("Analysieren"):
    st.write(f"Analyse für {latitude}, {longitude}...")
    # Setup the Open-Meteo API client with cache and retry on error
    cache_session = requests_cache.CachedSession('.cache', expire_after = -1)
    retry_session = retry(cache_session, retries = 5, backoff_factor = 0.2)
    openmeteo = openmeteo_requests.Client(session = retry_session)

    # Make sure all required weather variables are listed here
    # The order of variables in hourly or daily is important to assign them correctly below
    url = "https://archive-api.open-meteo.com/v1/archive"
    params = {
        "latitude": latitude,
        "longitude": longitude,
        "start_date": "2020-01-01",
        "end_date": "2025-12-31",
        "hourly": "wind_speed_100m",
    }
    responses = openmeteo.weather_api(url, params = params)

    # Process first location. Add a for-loop for multiple locations or weather models
    response = responses[0]
    st.write(f"Coordinates: {response.Latitude()}°N {response.Longitude()}°E")
    st.write(f"Elevation: {response.Elevation()} m asl")
    st.write(f"Timezone difference to GMT+0: {response.UtcOffsetSeconds()}s")

    # Process hourly data. The order of variables needs to be the same as requested.
    hourly = response.Hourly()
    hourly_wind_speed_100m = hourly.Variables(0).ValuesAsNumpy()

    hourly_data = {
        "date": pd.date_range(
            start = pd.to_datetime(hourly.Time(), unit = "s", utc = True),
            end = pd.to_datetime(hourly.TimeEnd(), unit = "s", utc = True),
            freq = pd.Timedelta(seconds = hourly.Interval()),
            inclusive = "left"
        )
    }

    hourly_data["wind_speed_100m"] = hourly_wind_speed_100m

    hourly_dataframe = pd.DataFrame(data = hourly_data)
    st.write("\nHourly data\n", hourly_dataframe)
    hourly_dataframe["wind_speed_100m_m/s"] = hourly_dataframe["wind_speed_100m"] / 3.6
    k, _, lambda_ = weibull_min.fit(hourly_dataframe["wind_speed_100m_m/s"], floc=0)
    st.write(f"k: {k:.2f}")
    st.write(f"λ: {lambda_:.2f} m/s")

    x = np.linspace(0, 25, 200)
    pdf = weibull_min.pdf(x, k, scale=lambda_)

    plt.hist(hourly_dataframe["wind_speed_100m_m/s"], bins=50, density=True, alpha=0.6, label="Messdaten")
    plt.plot(x, pdf, color="red", linewidth=2, label="Weibull-Fit")
    plt.xlabel("Windgeschwindigkeit (m/s)")
    plt.ylabel("Häufigkeit")
    plt.title(f"Windverteilung {latitude}°N {longitude}°E 100m (2020-2025)")
    plt.legend()
    st.pyplot(plt)

    mittlere_windgeschwindigkeit = hourly_dataframe["wind_speed_100m_m/s"].mean()
    if mittlere_windgeschwindigkeit < 5:
        st.write("Der Standort ist wahrscheinlich nicht ideal für Windkraftanlagen.")
    elif mittlere_windgeschwindigkeit < 7:
        st.write("Der Standort könnte für Windkraftanlagen geeignet sein, aber weitere Analysen sind erforderlich.")
    else:
        st.write("Der Standort ist wahrscheinlich gut für Windkraftanlagen geeignet.")
