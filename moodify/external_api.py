import requests


def get_daily_quote():
    """
    פונקציה שפונה ל-API חיצוני ומביאה ציטוט רנדומלי.
    """
    url = "https://zenquotes.io/api/random"  # הכתובת של ה-API החיצוני

    try:
        # שליחת בקשת GET לשרת
        response = requests.get(url, timeout=5)

        # בדיקה שהתשובה תקינה (קוד 200 אומר שהכל עבר בהצלחה)
        if response.status_code == 200:
            # המרת התשובה לפורמט JSON (מילון בפייתון)
            data = response.json()

            # חילוץ הציטוט ושם המחבר מתוך המידע שחזר
            quote = data[0]['q']
            author = data[0]['a']

            return f'"{quote}" \n- {author}'
        else:
            return "לא הצלחנו להביא ציטוט היום 😔"

    except requests.exceptions.RequestException as e:
        # טיפול בשגיאות (למשל אם אין אינטרנט)
        print(f"API Error: {e}")
        return "אין חיבור לאינטרנט כרגע."


# בדיקה קצרה אם מריצים את הקובץ ישירות
if __name__ == "__main__":
    print(get_daily_quote())