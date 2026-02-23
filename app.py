from flask import Flask, render_template, request
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

API_KEY = os.getenv("API_KEY")

@app.route("/", methods=["GET", "POST"])
def home():
    weather_data = None

    if request.method == "POST":
        city = request.form.get("city")

        if not city:
            return render_template("index.html", weather={"error": "Please enter a city name"})

        try:
            # Current Weather API
            weather_url = f"https://api.openweathermap.org/data/2.5/weather?q={city},IN&appid={API_KEY}&units=metric"
            response = requests.get(weather_url)
            data = response.json()

            if str(data.get("cod")) == "200":
                weather_data = {
                    "city": data["name"],
                    "temperature": data["main"]["temp"],
                    "description": data["weather"][0]["description"],
                    "humidity": data["main"]["humidity"],
                    "wind": data["wind"]["speed"],
                    "icon": data["weather"][0]["icon"]
                }

                # 5-Day Forecast
                forecast_url = f"https://api.openweathermap.org/data/2.5/forecast?q={city},IN&appid={API_KEY}&units=metric"
                forecast_response = requests.get(forecast_url)
                forecast_data = forecast_response.json()

                forecast_list = []

                if str(forecast_data.get("cod")) == "200":
                    for item in forecast_data["list"][::8][:5]:
                        forecast_list.append({
                            "temp": item["main"]["temp"],
                            "desc": item["weather"][0]["description"],
                            "icon": item["weather"][0]["icon"],
                            "date": item["dt_txt"].split(" ")[0]
                        })

                weather_data["forecast"] = forecast_list

            else:
                weather_data = {"error": data.get("message", "City not found")}

        except Exception as e:
            weather_data = {"error": "Network error. Please try again."}
            print("ERROR:", e)

    return render_template("index.html", weather=weather_data)

if __name__ == "__main__":
    app.run(debug=True)