# Description:
a Telegram bot that interacts with the camera and recognizes various things in the pictures, notifying about them in the telegram chat.

# Stack:
- ESP32
- Python
- YOLO Ultralytics, torch(required by Ultralytics) 🐘 
- Telegram Bot API

# Repository:
https://github.com/flexwimi/AiCamBot

# Current example dataset:
To train the yolo11n.pt model was used a free dataset with 4 types of African animals
https://www.kaggle.com/datasets/biancaferreira/african-wildlife/data

## Project Overview
- The **ESP32-CAM** connects to Wi-Fi and provides images via an HTTP server.
- The **main.py** regularly fetches images from the ESP32, processes them using a YOLO (Ultralytics) model to detect things.
- When things are detected, the bot.py sends photos with corresponding messages to Telegram.

### 1. ESP32-CAM (hardware)
- The "AI Thinker ESP32-CAM" board with OV2640 camera is configured to capture and stream images via HTTP server that serves JPEG images.
- Uses `esp_camera` and `WiFi` libraries for network connection.
- Camera is configured for RGB565 format with HD resolution (1280x720).

### 2. Python scripts
- Uses the following libraries: `numpy`, `Pillow`, `requests`, `torch`, `ultralytics`, `opencv-python`, `asyncio`, `python-telegram-bot`.
- Fetches images from the ESP32-CAM HTTP server like http://10.0.0.XX/capture.
- Processes images using the YOLO model.
- Sends photos and alerts to Telegram.

### 3. Python Telegram bot with database
- Uses `sqlite3` for storing users and photos.
- Handles `/start` and `/get_last_photo` commands.
- Stores data locally in `users.db`.

## Setup
- create a virtual environment and install dependencies from `requirements.txt`:
```bash
pip install -r requirements.txt
```
- put the telegram bot token & esp32 http link to variables in config.py like this:
```bash
TOKEN = "12345"
GetImageUrl = "http://10.0.0.13/capture"
```

### Teaching Model
- download the YOLO model you need from here: https://github.com/ultralytics/assets/releases/
- get or create your own dataset. VideoInstruction: https://www.youtube.com/watch?v=XHT2c8jT3Bc
- train the model:
```bash
yolo detect train model=Modelname.pt data=african-wildlife.yaml epochs=800 imgsz=640
```