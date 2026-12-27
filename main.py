import time
import datetime
import requests
import serial

API_KEY = "bd5e378503939ddaee76f12ad7a97608"
LAT = 28.6692
LON = 77.1142
SERIAL_PORT = "COM3"      
BAUD_RATE = 9600
POLL_INTERVAL_SEC = 300     

def fetch_cloud_cover():
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={LAT}&lon={LON}&appid={API_KEY}"
    resp = requests.get(url, timeout=10)
    resp.raise_for_status()
    data = resp.json()
    return int(data["clouds"]["all"])

def main():
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    time.sleep(2) 
    print(f"Connected to {SERIAL_PORT}. Starting weather bridge...")

    last_fetch = 0
    cloud_cover = 0

    while True:
        now = time.time()
        if now - last_fetch >= POLL_INTERVAL_SEC or last_fetch == 0:
            try:
                cloud_cover = fetch_cloud_cover()
                last_fetch = now
                print(f"[API] Cloud cover: {cloud_cover}%")
            except Exception as e:
                print(f"[API Error] {e} (keeping last value: {cloud_cover}%)")

        utc_now = datetime.datetime.now(datetime.timezone.utc)
        packet = (
            f"C:{cloud_cover},"
            f"Y:{utc_now.year},M:{utc_now.month},D:{utc_now.day},"
            f"H:{utc_now.hour},N:{utc_now.minute}\n"
        )
        ser.write(packet.encode("utf-8"))

        while ser.in_waiting > 0:
            line = ser.readline().decode("utf-8", errors="ignore").strip()
            if line:
                print(f"[Arduino] {line}")

        time.sleep(10)

if __name__ == "__main__":
    main()