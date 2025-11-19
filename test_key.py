import os
import requests
from dotenv import load_dotenv

load_dotenv()

key = os.getenv("OPEN_WEATHER_API_KEY")
print("Loaded key:", key)

url = f"https://api.openweathermap.org/data/2.5/weather?q=Delhi&appid={key}&units=metric"

response = requests.get(url).json()
print(response)
