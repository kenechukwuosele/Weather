import random
import sqlite3
from init_db import create_tables
import time
import requests
import dotenv
import os
import smtplib
from email.message import EmailMessage

# def get_mock_weather():
#     '''
#     Simulates a JSON response from a weather API.
#     '''
#     cities = ["New York", "Los Angeles", "Chicago", "Houston", "Phoenix"]
#     return {
#         "city": random.choice(cities),
#         "temperature": round(random.uniform(20.0, 35.0), 2),
#         "humidity": round(random.uniform(30.0, 90.0), 2),
#         "description": random.choice(["Sunny", "Rainy", "Cloudy", "Stormy"]),
#         "rain_mm": round(random.uniform(0.0, 10.0), 2) 
#     }

def get_live_weather(city_name, api_key):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city_name}&appid={api_key}&units=metric"
    
    try:
        response = requests.get(url)
        response.raise_for_status()  # Raise an error for bad status codes
        data = response.json()
        
        rain_dict = data.get('rain', {})
        rain_1h = rain_dict.get('1h', 0.0)  # Get rain in last 1 hour, default to 0.0 if not present
        
        return {
            "city": city_name,
            "temperature": data.get('main', {}).get('temp', 0.0),
            "humidity": data.get('main', {}).get('humidity', 0.0),
            "description": data.get('weather', [{}])[0].get('description', 'Unknown'),
            "rain_mm": rain_1h,
        }
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None

def process_weather_data(data):
    # 1. Connect to our database
    conn = sqlite3.connect('weather_system.db')
    cursor = conn.cursor()
    
    # FIX 1: Change 'temp' to 'temperature' to match get_mock_weather()
    city = data['city']
    temperature = data['temperature'] 
    rain = data['rain_mm']
    
    # 2. Save the general reading
    # FIX 2: Ensure the table name is 'readings' (with an 's')
    cursor.execute('''
        INSERT INTO readings (city, temperature, rain_mm) 
        VALUES (?, ?, ?)
    ''', (city, temperature, rain))

    print(f"Logged: {city} | {temperature}°C | {rain}mm")

    # 3. Logic Check
    if rain > 5.0:
        reason = "Heavy Rain Alert"
        cursor.execute('''
            INSERT INTO alerts (reason, value) 
            VALUES (?, ?)
        ''', (reason, rain))
        print(f"!!! ALERT TRIGGERED: {reason} ({rain}mm) !!!")
    
    conn.commit()
    conn.close()
    

def check_results():
    conn = sqlite3.connect("weather_system.db")
    cursor = conn.cursor()
    
    print("\n=== Data in Database ===")
    print("Recent Alerts:")
    for row in cursor.execute("SELECT * FROM alerts"):
            print(row)
    conn.close()
    
    
create_tables()




print("Starting Weather Monitor...")
city_name = input("Enter city name for weather monitoring: ")
dotenv.load_dotenv('.env.local')
api_key = os.getenv('api_key')
if not api_key:
    print("API key not found in environment variables.")
    exit(1)

print(f"Monitoring weather for {city_name}...\n")

try:
    while True:
        live_data = get_live_weather(city_name, api_key)
        if live_data:
            process_weather_data(live_data)
            
            print("Waiting 5 mins for next check...\n")
            time.sleep(300)  # Wait for 5 minutes
        else:
            print("Failed to retrieve weather data.")
except KeyboardInterrupt:
    print("Weather monitoring stopped by user.")
    




# Example usage    
# data = get_mock_weather()
# print(data)


check_results()