# Bot configuration: Set your Telegram Token and ESP32 HTTP endpoint

TOKEN = ""
sendfailes = False
GetImageUrl = ""
width, height = 1280, 720

# Advanced Detection Settings: Adjust these if recognition accuracy is low

CONFIDENCE_THRESHOLD = 0.4
MIN_BOX_AREA = 2000
FRAME_MARGIN = 15

MIN_SPECIES_INTERVAL = 30

# Detection classes and their corresponding notification messages

CLASSES = {
    0: "Buffalo recognized!",
    1: "Elephant recognized!",
    2: "Rhino recognized!",
    3: "Zebra recognized!"
}