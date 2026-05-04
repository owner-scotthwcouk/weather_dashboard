import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from main import build_api_url, build_forecast_url, fetch_forecast, fetch_weather

load_dotenv()


def get_weather_gif(weather_main):
    """Return a GIF URL based on the main weather condition."""
    gifs = {
        "Clear": "https://media.giphy.com/media/1Fm7jEapE18HwS6fkT/giphy.gif",
        "Clouds": "https://media.giphy.com/media/NqKqWPfDHcXi8/giphy.gif",
        "Rain": "https://media.giphy.com/media/PspWBxW4y3Kfu/giphy.gif",
        "Snow": "https://media.giphy.com/media/3o7TKz9bX9Z9Z9Z9Z9/giphy.gif",
        "Thunderstorm": "https://media.giphy.com/media/3o7TKz9bX9Z9Z9Z9Z9/giphy.gif",
        "Drizzle": "https://media.giphy.com/media/PspWBxW4y3Kfu/giphy.gif",
        "Mist": "https://media.giphy.com/media/NqKqWPfDHcXi8/giphy.gif",
    }
    return gifs.get(weather_main, "https://media.giphy.com/media/1Fm7jEapE18HwS6fkT/giphy.gif")


def get_weather_icon(weather_main, weather_desc=""):
    """Return a weather icon based on condition name or description."""
    weather_desc = (weather_desc or "").lower()
    weather_main = (weather_main or "").strip()

    if "thunder" in weather_desc or weather_main == "Thunderstorm":
        return "\u26c8\ufe0f"
    if "drizzle" in weather_desc or weather_main == "Drizzle":
        return "\U0001f326\ufe0f"
    if "rain" in weather_desc or weather_main == "Rain":
        return "\U0001f327\ufe0f"
    if "snow" in weather_desc or weather_main == "Snow":
        return "\u2744\ufe0f"
    if any(term in weather_desc for term in ["mist", "fog", "haze"]) or weather_main in {"Mist", "Fog", "Haze"}:
        return "\U0001f32b\ufe0f"
    if any(term in weather_desc for term in ["overcast", "cloud"]) or weather_main == "Clouds":
        return "\u2601\ufe0f"
    if any(term in weather_desc for term in ["clear", "sunny"]) or weather_main in {"Clear", "Sunny"}:
        return "\u2600\ufe0f"
    return "\U0001f324\ufe0f"


def build_forecast_map_data(forecast_list, city_name, lat, lon):
    """Build frame-based map data for the 5-day forecast."""
    map_rows = []
    for item in forecast_list[:40]:
        dt = pd.to_datetime(item["dt"], unit="s")
        weather_main = item["weather"][0]["main"]
        weather_desc = item["weather"][0]["description"]
        temp = item["main"]["temp"]

        map_rows.append(
            {
                "City": city_name,
                "Latitude": lat,
                "Longitude": lon,
                "Forecast Time": dt.strftime("%a %d %b %H:%M"),
                "Temperature (C)": temp,
                "Humidity (%)": item["main"]["humidity"],
                "Wind (m/s)": item["wind"]["speed"],
                "Rain (mm)": item.get("rain", {}).get("3h", 0),
                "Icon": get_weather_icon(weather_main, weather_desc),
                "Weather": f"{get_weather_icon(weather_main, weather_desc)} {weather_desc.capitalize()}",
                "Marker Size": max(temp + 15, 12),
            }
        )

    return pd.DataFrame(map_rows)


st.title("\U0001f30d Weather Dashboard")

city = st.text_input("Enter a city name:", key="city_input", placeholder="e.g. London, New York, Tokyo...")

if city.strip():
    st.write(f"Selected City: {city.strip()}")

    col1, col2 = st.columns(2)
    with col1:
        if st.button("Current Weather", key="current_btn"):
            st.session_state.selected_view = "current"
    with col2:
        if st.button("5-Day Forecast", key="forecast_btn"):
            st.session_state.selected_view = "forecast"

    if "selected_view" in st.session_state:
        if st.session_state.selected_view == "current":
            st.header("Current Weather & 24-Hour Forecast")

            response = fetch_weather(build_api_url(city.strip()))
            if response is None:
                st.error("Network error. Please try later.")
            elif response.status_code != 200:
                st.error(f"City '{city}' not found or API error.")
            else:
                data = response.json()
                temp = data["main"]["temp"]
                feels_like = data["main"]["feels_like"]
                weather_desc = data["weather"][0]["description"]
                humidity = data["main"]["humidity"]
                wind_speed = data["wind"]["speed"]
                pressure = data["main"]["pressure"]
                weather_main = data["weather"][0]["main"]
                weather_icon = get_weather_icon(weather_main, weather_desc)

                st.subheader(f"Current Weather in {city}")
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Temperature", f"{temp}C")
                with col2:
                    st.metric("Humidity", f"{humidity}%")
                with col3:
                    st.metric("Wind Speed", f"{wind_speed} m/s")
                with col4:
                    st.metric("Pressure", f"{pressure} mb")

                col1, col2 = st.columns([1, 2])
                with col1:
                    st.image(get_weather_gif(weather_main), caption=weather_main, width="content")
                with col2:
                    st.markdown(f"## {weather_icon}")
                    st.write(f"**Weather:** {weather_icon} {weather_desc.capitalize()}")
                    st.write(f"**Feels Like:** {feels_like}C")

                st.subheader("24-Hour Forecast (Every 3 Hours)")
                st.info("Forecasts are provided every 3 hours by the free API tier.")
                forecast_response = fetch_forecast(build_forecast_url(city.strip()))
                if forecast_response and forecast_response.status_code == 200:
                    forecast_data = forecast_response.json()
                    hourly_list = forecast_data["list"][:8]

                    hourly_data = []
                    for idx, item in enumerate(hourly_list):
                        dt = pd.to_datetime(item["dt"], unit="s")
                        hourly_weather_main = item["weather"][0]["main"]
                        hourly_weather_desc = item["weather"][0]["description"]
                        hourly_data.append(
                            {
                                "Icon": get_weather_icon(hourly_weather_main, hourly_weather_desc),
                                "Interval": f"+{idx * 3}h",
                                "Time": dt.strftime("%H:%M"),
                                "Temperature (C)": item["main"]["temp"],
                                "Humidity (%)": item["main"]["humidity"],
                                "Wind (m/s)": item["wind"]["speed"],
                                "Rain (mm)": item.get("rain", {}).get("3h", 0),
                                "Weather": hourly_weather_desc.capitalize(),
                            }
                        )

                    df = pd.DataFrame(hourly_data)
                    st.dataframe(df, use_container_width=True)

                    st.subheader("Weather Metrics Charts")

                    temp_chart = pd.DataFrame(
                        {
                            "Time": [item["Time"] for item in hourly_data],
                            "Temperature (C)": [item["Temperature (C)"] for item in hourly_data],
                        }
                    )
                    fig_temp = px.line(
                        temp_chart,
                        x="Time",
                        y="Temperature (C)",
                        title="Temperature Trend",
                        color_discrete_sequence=["#FF6B6B"],
                        markers=True,
                    )
                    fig_temp.update_xaxes(tickangle=-45)

                    humidity_chart = pd.DataFrame(
                        {
                            "Time": [item["Time"] for item in hourly_data],
                            "Humidity (%)": [item["Humidity (%)"] for item in hourly_data],
                        }
                    )
                    fig_humidity = px.line(
                        humidity_chart,
                        x="Time",
                        y="Humidity (%)",
                        title="Humidity Trend",
                        color_discrete_sequence=["#4ECDC4"],
                        markers=True,
                    )
                    fig_humidity.update_xaxes(tickangle=-45)

                    wind_chart = pd.DataFrame(
                        {
                            "Time": [item["Time"] for item in hourly_data],
                            "Wind (m/s)": [item["Wind (m/s)"] for item in hourly_data],
                        }
                    )
                    fig_wind = px.line(
                        wind_chart,
                        x="Time",
                        y="Wind (m/s)",
                        title="Wind Speed Trend",
                        color_discrete_sequence=["#95E1D3"],
                        markers=True,
                    )
                    fig_wind.update_xaxes(tickangle=-45)

                    rain_chart = pd.DataFrame(
                        {
                            "Time": [item["Time"] for item in hourly_data],
                            "Rain (mm)": [item["Rain (mm)"] for item in hourly_data],
                        }
                    )
                    fig_rain = px.bar(
                        rain_chart,
                        x="Time",
                        y="Rain (mm)",
                        title="Expected Rainfall",
                        color_discrete_sequence=["#A8DADC"],
                    )
                    fig_rain.update_xaxes(tickangle=-45)

                    col1, col2 = st.columns(2)
                    with col1:
                        st.plotly_chart(fig_temp, use_container_width=True)
                    with col2:
                        st.plotly_chart(fig_humidity, use_container_width=True)

                    col3, col4 = st.columns(2)
                    with col3:
                        st.plotly_chart(fig_wind, use_container_width=True)
                    with col4:
                        st.plotly_chart(fig_rain, use_container_width=True)
                else:
                    st.error("Unable to fetch hourly forecast.")

        elif st.session_state.selected_view == "forecast":
            st.header("5-Day Weather Forecast")
            response = fetch_forecast(build_forecast_url(city.strip()))
            if response is None:
                st.error("Network error.")
            elif response.status_code != 200:
                st.error(f"City '{city}' not found.")
            else:
                data = response.json()
                forecast_list = data["list"]
                city_meta = data.get("city", {})
                city_coords = city_meta.get("coord", {})
                city_lat = city_coords.get("lat")
                city_lon = city_coords.get("lon")

                daily_forecast = {}
                for item in forecast_list:
                    dt = pd.to_datetime(item["dt"], unit="s")
                    day = dt.strftime("%Y-%m-%d")
                    if day not in daily_forecast:
                        daily_forecast[day] = {
                            "date": dt.strftime("%A, %b %d"),
                            "temps": [],
                            "humidity": [],
                            "wind": [],
                            "rain": [],
                            "weather": item["weather"][0]["main"],
                            "weather_desc": item["weather"][0]["description"],
                        }
                    daily_forecast[day]["temps"].append(item["main"]["temp"])
                    daily_forecast[day]["humidity"].append(item["main"]["humidity"])
                    daily_forecast[day]["wind"].append(item["wind"]["speed"])
                    daily_forecast[day]["rain"].append(item.get("rain", {}).get("3h", 0))

                forecast_rows = []
                for _, info in list(daily_forecast.items())[:5]:
                    forecast_rows.append(
                        {
                            "Date": info["date"],
                            "Icon": get_weather_icon(info["weather"], info["weather_desc"]),
                            "Weather": info["weather_desc"].capitalize(),
                            "Min (C)": min(info["temps"]),
                            "Max (C)": max(info["temps"]),
                            "Humidity (%)": sum(info["humidity"]) / len(info["humidity"]),
                            "Wind (m/s)": sum(info["wind"]) / len(info["wind"]),
                            "Rain (mm)": sum(info["rain"]),
                        }
                    )

                df = pd.DataFrame(forecast_rows)
                st.dataframe(df, use_container_width=True)

                if city_lat is not None and city_lon is not None:
                    st.subheader("Animated Forecast Map")
                    st.caption("Animation steps through each 3-hour forecast period for this city.")
                    map_df = build_forecast_map_data(forecast_list, city.strip(), city_lat, city_lon)
                    fig_map = px.scatter_geo(
                        map_df,
                        lat="Latitude",
                        lon="Longitude",
                        animation_frame="Forecast Time",
                        size="Marker Size",
                        color="Temperature (C)",
                        text="Icon",
                        hover_name="City",
                        hover_data={
                            "Latitude": False,
                            "Longitude": False,
                            "Forecast Time": True,
                            "Temperature (C)": True,
                            "Humidity (%)": True,
                            "Wind (m/s)": True,
                            "Rain (mm)": True,
                            "Weather": True,
                            "Marker Size": False,
                        },
                        projection="natural earth",
                        color_continuous_scale="Turbo",
                        title=f"5-Day Animated Forecast Map for {city.strip()}",
                    )
                    fig_map.update_traces(textposition="top center")
                    fig_map.update_geos(
                        showcountries=True,
                        showland=True,
                        landcolor="#F4F1E8",
                        showocean=True,
                        oceancolor="#DCEBFF",
                        lataxis_range=[city_lat - 8, city_lat + 8],
                        lonaxis_range=[city_lon - 8, city_lon + 8],
                    )
                    fig_map.update_layout(
                        margin={"l": 0, "r": 0, "t": 48, "b": 0},
                        height=550,
                    )
                    st.plotly_chart(fig_map, use_container_width=True)

                st.subheader("Forecast Charts")

                temp_chart_df = df[["Date", "Min (C)", "Max (C)"]].melt(
                    id_vars="Date",
                    var_name="Type",
                    value_name="Temperature (C)",
                )
                fig_temp = px.bar(
                    temp_chart_df,
                    x="Date",
                    y="Temperature (C)",
                    color="Type",
                    title="Daily Temperature Forecast",
                    color_discrete_map={"Min (C)": "#FFB4B4", "Max (C)": "#FF6B6B"},
                )
                fig_temp.update_xaxes(tickangle=-45)

                fig_humidity = px.line(
                    df,
                    x="Date",
                    y="Humidity (%)",
                    title="Average Daily Humidity",
                    color_discrete_sequence=["#4ECDC4"],
                    markers=True,
                )
                fig_humidity.update_xaxes(tickangle=-45)

                fig_wind = px.line(
                    df,
                    x="Date",
                    y="Wind (m/s)",
                    title="Average Daily Wind Speed",
                    color_discrete_sequence=["#95E1D3"],
                    markers=True,
                )
                fig_wind.update_xaxes(tickangle=-45)

                fig_rain = px.bar(
                    df,
                    x="Date",
                    y="Rain (mm)",
                    title="Expected Daily Rainfall",
                    color_discrete_sequence=["#A8DADC"],
                )
                fig_rain.update_xaxes(tickangle=-45)

                col1, col2 = st.columns(2)
                with col1:
                    st.plotly_chart(fig_temp, use_container_width=True)
                with col2:
                    st.plotly_chart(fig_humidity, use_container_width=True)

                col3, col4 = st.columns(2)
                with col3:
                    st.plotly_chart(fig_wind, use_container_width=True)
                with col4:
                    st.plotly_chart(fig_rain, use_container_width=True)

                if len(forecast_rows) < 5:
                    st.info("Note: The free API provides forecasts for up to 5 days.")
else:
    st.info("Enter a city name and click one of the buttons to view weather information.")

st.markdown("---")
st.caption("Weather data source: OpenWeatherMap API.")
