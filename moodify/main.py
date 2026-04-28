import os
# כאן התיקון: אנחנו מייבאים את MoodifyBook ולא MoodifyMain
from gui import MoodifyBook

if __name__ == "__main__":
    # בדיקה שתיקיית האלבומים קיימת
    if not os.path.exists("digital_albums"):
        os.makedirs("digital_albums")

    # הפעלת האפליקציה בשם החדש שלה
    app = MoodifyBook()
    app.mainloop()