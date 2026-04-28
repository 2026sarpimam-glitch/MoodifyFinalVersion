import json
from models.emotion import Emotion

FILE_NAME = "emotions.json"

def load_emotions():
    try:
        with open(FILE_NAME, "r", encoding="utf-8") as f:
            data = json.load(f)
            return [Emotion(**item) for item in data]
    except FileNotFoundError:
        return []

def save_emotion(emotion):
    emotions = load_emotions()
    emotions.append(emotion.__dict__)
    with open(FILE_NAME, "w", encoding="utf-8") as f:
        json.dump(emotions, f, ensure_ascii=False, indent=4)
