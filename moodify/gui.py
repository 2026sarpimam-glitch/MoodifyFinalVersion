import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import threading
import random
from PIL import Image, ImageOps
import encryption_utils
from auth_manager import AuthManager
from external_api import get_daily_quote  # הייבוא של הקוד החדש שכתבת
from external_api import get_daily_quote
ctk.set_appearance_mode("Light")

# --- פלטת צבעים מעוצבת ---
COLOR_MAIN_BG = "#FFCCBC"
COLOR_BOOK_PAGES = "#FFF9C4"
COLOR_TEXT_DARK = "#3E2723"
COLOR_PINK_SOFT = "#F48FB1"
COLOR_NAVY_ACCENT = "#5D4037"

# --- פונטים ---
FONT_MAIN_TITLE = ("Georgia", 70, "bold")
FONT_SUBTITLE = ("Segoe UI", 16, "italic")
FONT_BUTTONS = ("Segoe UI", 18, "bold")
FONT_HANDWRITTEN = ("Segoe Print", 16, "bold")
FONT_BODY = ("Segoe UI", 14, "bold")

# --- הוספנו את האהבה לתפריט ---
EMOTION_LABELS = {
    "happy": "😊 Happy", "sad": "😢 Melancholy", "angry": "😡 Intense",
    "surprise": "😲 Shocked", "neutral": "😐 Calm", "love": "💖 Lovely"
}


class MoodChartPopup(ctk.CTkToplevel):
    def __init__(self, parent, results):
        super().__init__(parent)
        self.geometry("500x600")
        self.title("Analysis Summary")
        self.configure(fg_color="#FFCCBC")  # צבע הרקע הכתום שלך
        self.attributes("-topmost", True)
        self.focus_force()

        # --- כותרת ראשית ---
        ctk.CTkLabel(self, text="📊 Your Emotions Summary",
                     font=("Segoe UI", 22, "bold"),
                     text_color="#3E2723").pack(pady=20)

        # --- הצגת הרגשות המזוהים (החלק שחזר!) ---
        if not results:
            ctk.CTkLabel(self, text="No images analyzed.", font=("Segoe UI", 14), text_color="#3E2723").pack()
        else:
            # חישוב הנתונים
            counts = {emo: results.count(emo) for emo in set(results)}
            total = len(results)

            for emo, count in counts.items():
                percent = (count / total) * 100
                # שימוש בשמות הרגשות עם האימוג'ים מהמילון שלך
                display_name = EMOTION_LABELS.get(emo, emo)

                text = f"{display_name}: {count} photos ({percent:.1f}%)"
                ctk.CTkLabel(self, text=text, font=("Segoe UI", 15, "bold"), text_color="#3E2723").pack(pady=5)

                # פס התקדמות ורוד כמו בעיצוב שלך
                progress = ctk.CTkProgressBar(self, width=300, height=15,
                                              progress_color="#F48FB1", fg_color="white")
                progress.set(count / total)
                progress.pack(pady=2)

        # קו מפריד עיצובי
        ctk.CTkFrame(self, height=2, width=400, fg_color="#F48FB1").pack(pady=20)

        # --- אזור הציטוט (בינתיים נרשום טעינה) ---
        self.quote_label = ctk.CTkLabel(self, text="Fetching your daily inspiration...",
                                        font=("Segoe UI", 13, "italic"),
                                        text_color="#5D4037", wraplength=400)
        self.quote_label.pack(pady=10)

        # כפתור סגירה
        ctk.CTkButton(self, text="Close", command=self.destroy,
                      fg_color="#5D4037", hover_color="#3E2723").pack(pady=20)

        # כאן הקסם: הפקודה הזו אומרת למחשב "תפתח את החלון ורק עוד חצי שנייה תביא את הציטוט"
        self.after(500, self.load_quote_safe)

    def load_quote_safe(self):
        """פונקציה שמביאה את הציטוט בלי לתקוע את החלון"""
        try:
            from external_api import get_daily_quote
            quote = get_daily_quote()
            self.quote_label.configure(text=f"🌟 Inspiration 🌟\n\n{quote}")
        except:
            # אם אין אינטרנט או יש שגיאה, פשוט נרשום משפט נחמד במקום שהחלון יתקע
            self.quote_label.configure(text="Keep smiling and have a wonderful day!")

class MoodifyBook(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Moodify - Your Digital Memory Journal")
        self.geometry("1100x750")
        self.configure(fg_color=COLOR_MAIN_BG)

        self.auth_manager = AuthManager()
        self.current_user = None
        self.current_emotion = "happy"

        self.container = ctk.CTkFrame(self, fg_color="transparent")
        self.container.pack(fill="both", expand=True)
        self.show_welcome_screen()

    def clear_container(self):
        for widget in self.container.winfo_children(): widget.destroy()

    def show_welcome_screen(self):
        self.clear_container()
        main_card = ctk.CTkFrame(self.container, fg_color=COLOR_BOOK_PAGES, corner_radius=50, border_width=4,
                                 border_color=COLOR_PINK_SOFT)
        main_card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.6, relheight=0.7)

        ctk.CTkLabel(main_card, text="Moodify", font=FONT_MAIN_TITLE, text_color=COLOR_TEXT_DARK).pack(pady=(60, 5))

        line = ctk.CTkFrame(main_card, height=3, width=180, fg_color=COLOR_PINK_SOFT)
        line.pack(pady=15)

        ctk.CTkLabel(main_card, text="✨ Your Life. Your Emotions. Securely Kept. ✨", font=FONT_SUBTITLE,
                     text_color=COLOR_NAVY_ACCENT).pack(pady=(0, 45))

        ctk.CTkButton(main_card, text="📖 Open My Journal", font=FONT_BUTTONS, fg_color=COLOR_PINK_SOFT,
                      hover_color="#F06292", text_color="white", width=320, height=65, corner_radius=25,
                      command=self.show_login_form).pack(pady=12)

        ctk.CTkButton(main_card, text="➕ Create New Account", font=("Segoe UI", 16, "bold"), fg_color="transparent",
                      border_width=2, border_color=COLOR_PINK_SOFT, text_color=COLOR_TEXT_DARK,
                      hover_color=COLOR_PINK_SOFT, width=320, height=55, corner_radius=25,
                      command=self.show_register_form).pack(pady=12)

    def show_login_form(self):
        self.clear_container()
        card = ctk.CTkFrame(self.container, fg_color=COLOR_BOOK_PAGES, corner_radius=40, border_width=2,
                            border_color=COLOR_PINK_SOFT)
        card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.38, relheight=0.6)

        ctk.CTkButton(card, text="← Back", fg_color="transparent", text_color=COLOR_TEXT_DARK,
                      font=("Arial", 14, "bold"), width=40, command=self.show_welcome_screen).place(x=20, y=20)
        ctk.CTkLabel(card, text="Welcome Back", font=("Georgia", 38, "bold"), text_color=COLOR_TEXT_DARK).pack(
            pady=(70, 30))

        self.entry_user = ctk.CTkEntry(card, placeholder_text="Username", width=280, height=50, corner_radius=15)
        self.entry_user.pack(pady=10)
        self.entry_pass = ctk.CTkEntry(card, placeholder_text="Password", show="*", width=280, height=50,
                                       corner_radius=15)
        self.entry_pass.pack(pady=10)

        ctk.CTkButton(card, text="Unlock Journal", command=self.perform_login, font=FONT_BUTTONS,
                      fg_color=COLOR_PINK_SOFT, text_color="white", width=280, height=55, corner_radius=20).pack(
            pady=35)

    def show_register_form(self):
        self.clear_container()
        card = ctk.CTkFrame(self.container, fg_color=COLOR_BOOK_PAGES, corner_radius=40, border_width=2,
                            border_color=COLOR_PINK_SOFT)
        card.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.38, relheight=0.6)

        ctk.CTkButton(card, text="← Back", fg_color="transparent", text_color=COLOR_TEXT_DARK,
                      font=("Arial", 14, "bold"), width=40, command=self.show_welcome_screen).place(x=20, y=20)
        ctk.CTkLabel(card, text="New Story", font=("Georgia", 38, "bold"), text_color=COLOR_TEXT_DARK).pack(
            pady=(70, 30))

        self.entry_user = ctk.CTkEntry(card, placeholder_text="Choose Username", width=280, height=50, corner_radius=15)
        self.entry_user.pack(pady=10)
        self.entry_pass = ctk.CTkEntry(card, placeholder_text="Choose Password", show="*", width=280, height=50,
                                       corner_radius=15)
        self.entry_pass.pack(pady=10)

        ctk.CTkButton(card, text="Start My Journal", command=self.perform_register, font=FONT_BUTTONS,
                      fg_color=COLOR_PINK_SOFT, text_color="white", width=280, height=55, corner_radius=20).pack(
            pady=35)

    def show_book_view(self):
        self.clear_container()
        book_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        book_frame.pack(expand=True, fill="both", padx=30, pady=30)

        self.left_page = ctk.CTkFrame(book_frame, fg_color=COLOR_BOOK_PAGES, corner_radius=30, border_width=2,
                                      border_color="#D7CCC8")
        self.left_page.pack(side="left", fill="both", expand=True, padx=5)

        self.right_page = ctk.CTkFrame(book_frame, fg_color=COLOR_BOOK_PAGES, corner_radius=30, border_width=2,
                                       border_color="#D7CCC8")
        self.right_page.pack(side="left", fill="both", expand=True, padx=5)

        ctk.CTkLabel(self.left_page, text=f"Hello, {self.current_user}", font=FONT_HANDWRITTEN,
                     text_color=COLOR_NAVY_ACCENT).pack(pady=(40, 10), padx=40, anchor="w")

        self.menu_area = ctk.CTkScrollableFrame(self.left_page, fg_color="transparent", height=380)
        self.menu_area.pack(fill="both", expand=True, padx=25)

        for eng, label in EMOTION_LABELS.items():
            ctk.CTkButton(self.menu_area, text=label, anchor="w", font=FONT_BODY, fg_color="transparent",
                          text_color=COLOR_TEXT_DARK, hover_color=COLOR_PINK_SOFT,
                          command=lambda e=eng, l=label: self.load_album_content(e, l)).pack(fill="x", pady=3)

        self.btn_add = ctk.CTkButton(self.left_page, text="📸 Add New Memories", font=FONT_BUTTONS,
                                     fg_color=COLOR_PINK_SOFT, text_color="white", height=60, corner_radius=20,
                                     command=self.add_photos_background)
        self.btn_add.pack(side="bottom", pady=40, padx=40, fill="x")

        self.lbl_page_title = ctk.CTkLabel(self.right_page, text="Happy Days 😊", font=("Georgia", 32, "bold"),
                                           text_color=COLOR_TEXT_DARK)
        self.lbl_page_title.pack(pady=30)

        # === התיקון לגלילה: שימוש ב-CTkScrollableFrame ===
        self.album_grid = ctk.CTkScrollableFrame(self.right_page, fg_color="transparent")
        self.album_grid.pack(fill="both", expand=True, padx=20, pady=10)
        self.load_album_content("happy")

    def perform_login(self):
        u, p = self.entry_user.get(), self.entry_pass.get()
        success, msg = self.auth_manager.login(u, p)
        if success:
            self.current_user = u;
            self.show_book_view()
        else:
            messagebox.showerror("Error", msg)

    def perform_register(self):
        u, p = self.entry_user.get(), self.entry_pass.get()
        success, msg = self.auth_manager.register(u, p)
        if success:
            messagebox.showinfo("Success", "Welcome!");
            self.show_welcome_screen()
        else:
            messagebox.showerror("Error", msg)

    def load_album_content(self, emotion_key, label=None):
        if label: self.lbl_page_title.configure(text=label)
        self.current_emotion = emotion_key
        for widget in self.album_grid.winfo_children(): widget.destroy()
        user_path = os.path.join("digital_albums", self.current_user, emotion_key)

        if os.path.exists(user_path):
            photos = [os.path.join(user_path, f) for f in os.listdir(user_path) if f.endswith(".enc")]

            # === התיקון לתמונות: הורדנו את ההגבלה [:4], עכשיו עוברים על הכל ===
            for i, p_path in enumerate(photos):
                try:
                    card = ctk.CTkFrame(self.album_grid, fg_color="white", corner_radius=15)
                    card.grid(row=i // 2, column=i % 2, padx=12, pady=12)

                    img_data = encryption_utils.load_image_encrypted(p_path)
                    pil_img = Image.open(img_data)
                    pil_img = ImageOps.exif_transpose(pil_img)

                    max_size = 180
                    width, height = pil_img.size
                    ratio = min(max_size / width, max_size / height)
                    display_size = (int(width * ratio), int(height * ratio))

                    ctk_img = ctk.CTkImage(light_image=pil_img, size=display_size)
                    ctk.CTkLabel(card, text="", image=ctk_img).pack(padx=10, pady=10)
                except Exception as e:
                    print(f"Error loading image {p_path}: {e}")
        else:
            ctk.CTkLabel(self.album_grid, text="Nothing here yet...", font=FONT_HANDWRITTEN, text_color="gray").pack(
                pady=60)

    def add_photos_background(self):
        files = filedialog.askopenfilenames(filetypes=[("Images", "*.jpg *.jpeg *.png")])
        if not files: return

        loading = ctk.CTkToplevel(self)
        loading.geometry("250x120")
        loading.attributes("-topmost", True)
        loading.configure(fg_color=COLOR_PINK_SOFT)
        ctk.CTkLabel(loading, text="Reading your emotions...", font=FONT_BODY, text_color="white").pack(expand=True)

        threading.Thread(target=self._process, args=(files, loading)).start()

    def _process(self, files, popup):
        from fer_detector import FERDetector
        import encryption_utils
        from PIL import Image

        det = FERDetector()
        results = []
        for f in files:
            try:
                emo = det.detect(f)[0]
                results.append(emo)
                path = os.path.join("digital_albums", self.current_user, emo)
                if not os.path.exists(path): os.makedirs(path)
                encryption_utils.save_image_encrypted(os.path.join(path, os.path.basename(f) + ".enc"), Image.open(f))
            except Exception as e:
                print(f"Error processing {f}: {e}")
                results.append("neutral")

        # --- התיקון לקריסת הממשק (מבוצע ב-Thread הראשי) ---
        self.after(0, popup.destroy)
        self.after(0, lambda: self.finish_processing(results))

    def finish_processing(self, results):
        self.load_album_content(self.current_emotion)
        MoodChartPopup(self, results)


if __name__ == "__main__":
    app = MoodifyBook()
    app.mainloop()