from logic import LogicManager


def start_program():
    logic = LogicManager()

    while True:
        print("\n======= אלבום תמונות מבוסס רגשות =======")
        print("1. סרוק תמונה ומיין לאלבום")
        print("2. הצג אלבומים קיימים")
        print("3. יציאה")

        choice = input(">> בחרי אפשרות: ").strip()

        if choice == "1":
            path = input("הכניסי נתיב מלא לתמונה: ").strip().replace('"', '')
            logic.process_and_sort_image(path)
        elif choice == "2":
            logic.show_albums()
        elif choice == "3":
            print("ביי ביי!")
            break
        else:
            print("בחירה לא תקינה.")