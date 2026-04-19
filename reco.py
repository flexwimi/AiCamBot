import config
from config import CLASSES
import numpy as np
from PIL import Image
import requests
import torch
from ultralytics import YOLO
import cv2
import asyncio
from io import BytesIO
import sqlite3

# Camera settings
url = config.GetImageUrl
width, height = config.width, config.height

# Model/Dataset
model_path = "besttrained.pt"
model = YOLO(model_path)

# Detection Configuration
sendfailes = config.sendfailes
CONFIDENCE_THRESHOLD = config.CONFIDENCE_THRESHOLD
MIN_BOX_AREA = config.MIN_BOX_AREA
FRAME_MARGIN = config.FRAME_MARGIN

# Database Connection
DB_NAME = 'users.db'
conn = sqlite3.connect(DB_NAME)
cursor = conn.cursor()
conn.execute("PRAGMA journal_mode=WAL")

def is_fully_inside_box(x, y, w, h, frame_width, frame_height, margin=FRAME_MARGIN):
    return (
        x > margin and y > margin and
        x + w < frame_width - margin and
        y + h < frame_height - margin
    )

async def process_loop():
    print("Recognition thread: started")

    while True:
        try:
            response = requests.get(url, stream=True, timeout=5) # Note: Blocking call in async loop

            if response.status_code == 200:
                raw_data = response.content
                rgb565 = np.frombuffer(raw_data, dtype=np.uint16)
                rgb565 = rgb565.byteswap()

                r = ((rgb565 >> 11) & 0x1F) * 8
                g = ((rgb565 >> 5) & 0x3F) * 4
                b = (rgb565 & 0x1F) * 8
                rgb888 = np.stack((r, g, b), axis=-1).astype(np.uint8)

                img_array = rgb888.reshape((height, width, 3))
                img = Image.fromarray(img_array, 'RGB')

                # Prepare image for YOLO
                img_cv = cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)
                results = model(img_cv)

                # Prepare image buffer for database storage
                bio = BytesIO()
                img.save(bio, format='JPEG')
                img_bytes = bio.getvalue()

                detected = False

                def save(species):
                    cursor.execute("INSERT INTO photos (species, photo_data) VALUES (?, ?)", (species, img_bytes))
                    conn.commit()
                    print(f"📷 {species} saved to database")

                for result in results:
                    for box in result.boxes:
                        cls = int(box.cls[0])
                        conf = float(box.conf[0])
                        x1, y1, x2, y2 = map(int, box.xyxy[0])
                        w, h = x2 - x1, y2 - y1

                        # Apply detection filters
                        if conf < CONFIDENCE_THRESHOLD:
                            continue
                        if not is_fully_inside_box(x1, y1, w, h, width, height):
                            continue
                        if w * h < MIN_BOX_AREA:
                            continue

                        # Check against defined classes
                        if cls in CLASSES:
                            save(CLASSES[cls])
                            detected = True

                if not detected and sendfailes:
                    save("none")
                    print("🚫 No objects found, photo saved")
                elif not detected:
                    print("No objects found. (Not saving)")

            else:
                print("Error loading image:", response.status_code)

        except Exception as e:
            print("Error:", e)

        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(process_loop())
