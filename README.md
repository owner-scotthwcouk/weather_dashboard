# Weather Dashboard

A weather application with terminal and Streamlit interfaces for current weather and forecast data.

## Features

### Terminal Version (`main.py`)
- Interactive command-line interface for current weather queries
- Displays temperature, feels-like temperature, weather description, humidity, and wind speed
- Loop-based input for multiple queries

### Web Version (`app.py`)
- Enter a city name once
- Two interactive sections:
  - **Current Weather**: Real-time metrics, weather icon, and 24-hour forecast
  - **5-Day Forecast**: Daily forecasts with icons, min/max temperatures, and charts
- Forecast tables and charts for temperature, humidity, wind, and rainfall

## Setup

1. Clone or download the repository.
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Create a `.env` file in the project root:
   ```
   APPID=your_openweathermap_api_key_here
   ```
4. Run the app:
   - Terminal:
     ```
     python main.py
     ```
   - Streamlit:
     ```
     streamlit run app.py
     ```

## API Limitations

- Free tier: current weather and 5-day / 3-hour forecast data
- Extended forecast ranges require higher OpenWeatherMap access
- All data uses metric units

## Project Structure

```
weather_dashboard/
|-- main.py
|-- app.py
|-- requirements.txt
|-- .env
`-- README.md
```

## Dependencies

- requests
- python-dotenv
- streamlit
- pandas
- plotly
