from fer import FER
import cv2

class DetectEmotion:
    """מחלקת בסיס (ירושה)"""
    def detect(self, image_path):
        raise NotImplementedError("חייבים לממש detect במחלקה יורשת")

class MultiEmotionDetector(DetectEmotion):
    """יורשת ומזהה כמה רגשות בתמונה אחת"""
    def detect(self, image_path):
        img = cv2.imread(image_path)
        if img is None:
            print("שגיאה: לא ניתן לקרוא את התמונה")
            return []

        detector = FER()
        results = detector.detect_emotions(img)

        emotions = []
        for face in results:
            scores = face["emotions"]
            top_emotion = max(scores, key=scores.get)
            emotions.append(top_emotion)

        return emotions
