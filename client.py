import socket, threading, os, subprocess, platform
import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image
import sounddevice as sd
import soundfile as sf
from crypto_utils import encrypt_data, decrypt_data, derive_key

# ===================== UHB BROWN THEME =====================
COLOR_BG = "#F5EFE6"               # خلفية كريمي دافي
COLOR_HEADER = "#5D3317"           # بني داكن للهيدر
COLOR_PRIMARY = "#6B3410"          # البني الرئيسي للأزرار
COLOR_HOVER = "#4A2408"            # بني أغمق للـ hover
COLOR_SECONDARY = "#8B5A2B"        # بني متوسط
COLOR_ACCENT = "#C9A66B"           # ذهبي/تان للتفاصيل
COLOR_TEXT_DARK = "#3D2817"        # نص بني داكن
COLOR_TEXT_LIGHT = "#FFFFFF"       # نص أبيض على خلفية داكنة
COLOR_NOTIF_BG = "#E8D5B7"         # خلفية الإشعارات (بيج فاتح)
COLOR_NOTIF_HEX = "#5D3317"        # لون نص الـ Hex
COLOR_REC_ACTIVE = "#A52A2A"       # أحمر-بني للتسجيل النشط

LOGO_ASPECT = 1.308

ctk.set_appearance_mode("light")


class ChatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Secure Chat UHB")
        self.geometry("470x880")
        self.configure(fg_color=COLOR_BG)
        self.is_recording = False
        self.last_received_file = None

        # ============ WINDOW ICON ============
        try:
            self.iconbitmap("uhb_logo.ico")
        except Exception:
            try:
                self._icon_photo = tk.PhotoImage(file="uhb_logo.png")
                self.iconphoto(True, self._icon_photo)
            except Exception:
                pass

        # ============ LOGO HEADER ============
        self.header = ctk.CTkFrame(self, fg_color=COLOR_HEADER, corner_radius=0, height=115)
        self.header.pack(fill="x", side="top")
        self.header.pack_propagate(False)

        self.logo_image = None
        try:
            raw_logo = Image.open("uhb_logo.png").convert("RGBA")

            header_h = 90
            header_w = int(header_h * LOGO_ASPECT)
            self.logo_image = ctk.CTkImage(
                light_image=raw_logo, dark_image=raw_logo,
                size=(header_w, header_h)
            )

            logo_label = ctk.CTkLabel(
                self.header, image=self.logo_image, text="", fg_color=COLOR_HEADER
            )
            logo_label.pack(side="left", padx=15, pady=10)
        except FileNotFoundError:
            pass

        title_frame = ctk.CTkFrame(self.header, fg_color=COLOR_HEADER)
        title_frame.pack(side="left", padx=5, pady=15, expand=True, fill="both")

        ctk.CTkLabel(
            title_frame, text="Secure Chat UHB",
            font=("Arial", 22, "bold"),
            text_color=COLOR_ACCENT, fg_color=COLOR_HEADER
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame, text="University of Hafr Al-Batin",
            font=("Arial", 11),
            text_color=COLOR_TEXT_LIGHT, fg_color=COLOR_HEADER
        ).pack(anchor="w")

        ctk.CTkLabel(
            title_frame, text="🔒 End-to-End Encrypted",
            font=("Arial", 10, "italic"),
            text_color=COLOR_ACCENT, fg_color=COLOR_HEADER
        ).pack(anchor="w", pady=(4, 0))

        # ============ LOGIN FIELDS ============
        self.username = ctk.CTkEntry(
            self, placeholder_text="Enter Name",
            fg_color="white", border_color=COLOR_PRIMARY, border_width=2,
            text_color=COLOR_TEXT_DARK, height=32
        )
        self.username.pack(pady=(15, 5), padx=25, fill="x")

        self.key_entry = ctk.CTkEntry(
            self, placeholder_text="Secret Key", show="*",
            fg_color="white", border_color=COLOR_PRIMARY, border_width=2,
            text_color=COLOR_TEXT_DARK, height=32
        )
        self.key_entry.pack(pady=5, padx=25, fill="x")

        self.connect_btn = ctk.CTkButton(
            self, text="Connect to Server", command=self.connect,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_HOVER,
            text_color=COLOR_TEXT_LIGHT, font=("Arial", 13, "bold"),
            height=34
        )
        self.connect_btn.pack(pady=8)

        # ============ CHAT AREA ============
        self.chat_container = ctk.CTkFrame(
            self, fg_color="white",
            border_color=COLOR_SECONDARY, border_width=2,
            corner_radius=8
        )
        self.chat_container.pack(fill="both", expand=False, pady=10, padx=15)

        self.chat_box = ctk.CTkTextbox(
            self.chat_container, state="disabled", height=170,
            fg_color="white",
            text_color=COLOR_TEXT_DARK,
            border_width=0, font=("Arial", 13)
        )
        self.chat_box.pack(fill="both", expand=True, padx=5, pady=5)

        # ============ MESSAGE ENTRY + SEND BUTTON ============
        self.msg_frame = ctk.CTkFrame(self, fg_color=COLOR_BG)
        self.msg_frame.pack(fill="x", padx=15, pady=5)

        self.msg_entry = ctk.CTkEntry(
            self.msg_frame, placeholder_text="Type message...",
            fg_color="white", border_color=COLOR_PRIMARY, border_width=2,
            text_color=COLOR_TEXT_DARK, height=34
        )
        self.msg_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.msg_entry.bind("<Return>", lambda e: self.send_message())

        self.send_btn = ctk.CTkButton(
            self.msg_frame, text="Send", width=85,
            command=self.send_message,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_HOVER,
            text_color=COLOR_TEXT_LIGHT,
            font=("Arial", 13, "bold"), height=34
        )
        self.send_btn.pack(side="right")

        # ============ ROW 1 ============
        self.row1 = ctk.CTkFrame(self, fg_color=COLOR_BG)
        self.row1.pack(pady=(8, 4))

        ctk.CTkButton(
            self.row1, text="📁 Send File", width=170,
            command=self.send_file,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_HOVER,
            text_color=COLOR_TEXT_LIGHT,
            font=("Arial", 12, "bold"), height=34
        ).grid(row=0, column=0, padx=5)

        self.open_file_btn = ctk.CTkButton(
            self.row1, text="📂 Open Received File", width=170,
            fg_color=COLOR_ACCENT, hover_color=COLOR_SECONDARY,
            text_color=COLOR_TEXT_DARK,
            command=self.open_file,
            font=("Arial", 12, "bold"), height=34
        )
        self.open_file_btn.grid(row=0, column=1, padx=5)

        # ============ ROW 2 ============
        self.row2 = ctk.CTkFrame(self, fg_color=COLOR_BG)
        self.row2.pack(pady=4)

        self.record_btn = ctk.CTkButton(
            self.row2, text="🎤 Record Voice", width=170,
            fg_color=COLOR_SECONDARY, hover_color=COLOR_HOVER,
            text_color=COLOR_TEXT_LIGHT,
            command=self.toggle_record,
            font=("Arial", 12, "bold"), height=34
        )
        self.record_btn.grid(row=0, column=0, padx=5)

        self.play_btn = ctk.CTkButton(
            self.row2, text="▶️ Play Voice Note", width=170,
            command=self.play_voice,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_HOVER,
            text_color=COLOR_TEXT_LIGHT,
            font=("Arial", 12, "bold"), height=34
        )
        self.play_btn.grid(row=0, column=1, padx=5)

        # ============ NOTIFICATIONS PANEL (للطرفين) ============
        self.enc_header = ctk.CTkFrame(self, fg_color=COLOR_BG)
        self.enc_header.pack(padx=15, anchor="e", pady=(10, 0))

        self.enc_label = ctk.CTkLabel(
            self.enc_header, text="🔒 Encryption Log:",
            text_color=COLOR_TEXT_DARK, font=("Arial", 15, "bold")
        )
        self.enc_label.pack(side="left", padx=(0, 6))

        self.notif_visible = True
        self.toggle_notif_btn = ctk.CTkButton(
            self.enc_header, text="🙈", width=32, height=28,
            command=self.toggle_notifications,
            fg_color=COLOR_PRIMARY, hover_color=COLOR_HOVER,
            text_color=COLOR_TEXT_LIGHT,
            font=("Arial", 13, "bold"), corner_radius=6
        )
        self.toggle_notif_btn.pack(side="left")

        self.enc_log = ctk.CTkTextbox(
            self, height=120, width=340,
            fg_color=COLOR_NOTIF_BG, text_color=COLOR_NOTIF_HEX,
            border_color=COLOR_PRIMARY, border_width=2,
            font=("Arial", 13)
        )
        self.enc_log.pack(padx=15, pady=(0, 12), anchor="e")
        self.enc_log.configure(state="disabled")

    def toggle_notifications(self):
        """إخفاء/إظهار صندوق إشعارات التشفير"""
        if self.notif_visible:
            self.enc_log.pack_forget()
            self.toggle_notif_btn.configure(text="👁")
            self.notif_visible = False
        else:
            self.enc_log.pack(padx=15, pady=(0, 12), anchor="e")
            self.toggle_notif_btn.configure(text="🙈")
            self.notif_visible = True

    # ====================== HELPERS ======================
    def log(self, text):
        self.chat_box.configure(state="normal")
        self.chat_box.insert("end", text + "\n")
        self.chat_box.configure(state="disabled")
        self.chat_box.see("end")

    def log_encryption(self, label, data_bytes):
        """عرض إشعار التشفير (Hex preview) — يستخدم عند الإرسال والاستقبال"""
        hex_preview = data_bytes.hex()[:32]
        self.enc_log.configure(state="normal")
        self.enc_log.insert("end", f"{label}: {hex_preview}...\n")
        self.enc_log.configure(state="disabled")
        self.enc_log.see("end")

    # ====================== APP LOGIC ======================
    def connect(self):
        try:
            self.name = self.username.get()
            self.key = derive_key(self.key_entry.get())
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect(('172.20.10.2', 65432))
            threading.Thread(target=self.receive_messages, daemon=True).start()
            self.log("✅ System: Connected securely.")
        except:
            messagebox.showerror("Error", "Server not found!")

    def send_message(self):
        text = self.msg_entry.get()
        if text:
            msg = f"{self.name}: {text}"
            encrypted = encrypt_data(self.key, msg)
            self.sock.send(b"MSG:" + encrypted)
            self.log(f"You: {text}")
            self.log_encryption("📩 Sent Enc", encrypted)
            self.msg_entry.delete(0, "end")

    def send_file(self):
        path = filedialog.askopenfilename()
        if path:
            filename = os.path.basename(path)
            with open(path, "rb") as f:
                encrypted = encrypt_data(self.key, f.read())
            self.sock.send(f"FILE:{filename}|".encode() + encrypted)
            self.log(f"📁 Sent File: {filename}")
            self.log_encryption("📁 Sent File Enc", encrypted)

    def toggle_record(self):
        if not self.is_recording:
            self.is_recording = True
            self.record_btn.configure(text="🛑 Stop & Send", fg_color=COLOR_REC_ACTIVE)
            self.audio_data = []
            self.stream = sd.InputStream(samplerate=44100, channels=1, callback=self.audio_callback)
            self.stream.start()
        else:
            self.is_recording = False
            self.record_btn.configure(text="🎤 Record Voice", fg_color=COLOR_SECONDARY)
            self.stream.stop()
            sf.write("sent_voice.wav", self.audio_data, 44100)
            with open("sent_voice.wav", "rb") as f:
                encrypted = encrypt_data(self.key, f.read())
            self.sock.send(b"VOICE:" + encrypted)
            self.log("🎤 Voice Note Sent.")
            self.log_encryption("🎤 Sent Voice Enc", encrypted)

    def audio_callback(self, indata, frames, time, status):
        self.audio_data.extend(indata.copy())

    def play_voice(self):
        if os.path.exists("received_voice.wav"):
            data, fs = sf.read("received_voice.wav")
            sd.play(data, fs)
            sd.wait()
        else:
            self.log("⚠️ No voice note to play.")

    def open_file(self):
        if self.last_received_file and os.path.exists(self.last_received_file):
            if platform.system() == "Windows":
                os.startfile(self.last_received_file)
            else:
                subprocess.call(["open" if platform.system() == "Darwin" else "xdg-open",
                                 self.last_received_file])
        else:
            messagebox.showinfo("Info", "No files received yet.")

    def receive_messages(self):
        while True:
            try:
                data = self.sock.recv(1024 * 1024 * 15)
                if not data:
                    break

                try:
                    if data.startswith(b"MSG:"):
                        enc = data[4:]
                        self.log_encryption("📩 Recv Enc", enc)
                        msg = decrypt_data(self.key, enc).decode()
                        self.log(msg)

                    elif data.startswith(b"FILE:"):
                        header, enc_data = data.split(b"|", 1)
                        filename = header.decode().split(":")[1]
                        self.last_received_file = filename
                        self.log_encryption("📁 Recv File Enc", enc_data)
                        with open(filename, "wb") as f:
                            f.write(decrypt_data(self.key, enc_data))
                        self.log(f"📁 File Received & Decrypted: {filename}")

                    elif data.startswith(b"VOICE:"):
                        enc = data[6:]
                        self.log_encryption("🎤 Recv Voice Enc", enc)
                        with open("received_voice.wav", "wb") as f:
                            f.write(decrypt_data(self.key, enc))
                        self.log("🎤 Voice Note Received & Ready to Play.")
                    else:
                        self.log_encryption("📥 Recv Data", data)
                except Exception:
                    messagebox.showerror("Error", "Decryption failed! Check the secret key.")
            except:
                break


if __name__ == "__main__":
    app = ChatApp()
    app.mainloop()