# Windkraft-Standortanalyse

Analysiert das Windpotenzial für beliebige Koordinaten weltweit.
Nutzt historische Wetterdaten (2020-2025) aus der Open-Meteo API 
und berechnet die Weibull-Verteilung zur Standortbewertung.

## Installation
pip install streamlit openmeteo-requests pandas scipy matplotlib requests-cache retry-requests

## Starten
streamlit run Windanalyse.py
