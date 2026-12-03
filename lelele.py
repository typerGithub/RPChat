import threading
from socket import *
from customtkinter import *
import argparse

parser = argparse.ArgumentParser()

parser.add_argument("--name", type=str, required=True)
args = parser.parse_args()

class MainWindow(CTk):
   def __init__(self):
       super().__init__()
       self.geometry('400x300')
       self.title("LogiTalk")
       self.configure(fg_color="#a763c9")
       self.label = None
       # menu frame
       self.menu_frame = CTkFrame(self, width=30, height=300)
       self.menu_frame.pack_propagate(False)
       self.is_show_menu = False
       self.speed_animate_menu = -5
       self.btn = CTkButton(self, text='▶️', command=self.toggle_show_menu, width=30)
       self.chat_container = CTkScrollableFrame(
            self,
            fg_color="#a763c9",
            corner_radius=0
       )
       self.chat_container.place(x=0, y=0)
       self.message_entry = CTkEntry(self, placeholder_text='Введите сообщение:', fg_color="MediumOrchid4", height=40, corner_radius=500)
       self.message_entry.place(x=0, y=0)
       self.send_button = CTkButton(self, text='=>', width=50, height=40, fg_color="DarkOrchid4", hover_color="DarkOrchid4", command=self.send_message, corner_radius=500)
       self.send_button.place(x=0, y=0)

       self.username = args.name
       try:
           self.client_socket = socket(AF_INET, SOCK_STREAM)
           self.client_socket.connect(('localhost', 1488))
           self.client_socket.send(self.username.encode("utf-8"))
           threading.Thread(target=self.recv_message, daemon=True).start()
       except Exception as e:
           self.add_message(f"Не удалось подключиться к серверу: {e}")

       self.adaptive_ui()

   def toggle_show_menu(self):
       if self.is_show_menu:
           self.is_show_menu = False
           self.speed_animate_menu *= -1
           self.btn.configure(text='▶️')
           self.show_menu()
       else:
           self.is_show_menu = True
           self.speed_animate_menu *= -1
           self.btn.configure(text='◀️')
           self.show_menu()
           # setting menu widgets
           self.label = CTkLabel(self.menu_frame, text='Имя')
           self.label.pack(pady=30)
           self.entry = CTkEntry(self.menu_frame)
           self.entry.pack()

   def show_menu(self):
       self.menu_frame.configure(width=self.menu_frame.winfo_width() + self.speed_animate_menu)
       if not self.menu_frame.winfo_width() >= 200 and self.is_show_menu:
           self.after(10, self.show_menu)
       elif self.menu_frame.winfo_width() >= 40 and not self.is_show_menu:
           self.after(10, self.show_menu)
           if self.label and self.entry:
               self.label.destroy()
               self.entry.destroy()

   def adaptive_ui(self):
       self.menu_frame.configure(height=self.winfo_height())
       self.chat_container.place(
            x=self.menu_frame.winfo_width(),
            y=0
        )

       self.chat_container.configure(
            width=self.winfo_width() - self.menu_frame.winfo_width(),
            height=self.winfo_height() - 40
       )
       self.send_button.place(x=self.winfo_width() - 50, y=self.winfo_height() - 40)
       self.message_entry.place(x=self.menu_frame.winfo_width(), y=self.send_button.winfo_y())
       self.message_entry.configure(
           width=self.winfo_width() - self.menu_frame.winfo_width() - self.send_button.winfo_width())

       self.after(50, self.adaptive_ui)

   def add_message(self, text, is_me=False, sender=None):
        bubble_color = "#713b91" if is_me else "#e5d0f5"

        text_color = "white" if is_me else "#29202f"

        bubble = CTkFrame(
        self.chat_container,
        fg_color=bubble_color,
        corner_radius=500
        )

        bubble.pack(
            anchor="e" if is_me else "w",
            padx=10,
            pady=5
        )

        if sender and not is_me:
            name_label = CTkLabel(bubble, text=sender, text_color=text_color, font=("Arial", 10, "bold"), wraplength=230, justify="left")
            name_label.pack(anchor="w", padx=12, pady=(8, 0))

        message_label = CTkLabel(
            bubble,
            text=text,
            text_color=text_color,
            font=("Arial", 13),
            wraplength=230,
            justify="left"
        )

        message_label.pack(
            anchor="w",
            padx=12,
            pady=(2 if sender and not is_me else 8, 8)
        )

   def send_message(self):
        message = self.message_entry.get().strip()

        if message:
            try:
                self.client_socket.sendall(
                    (message + "\n").encode("utf-8")
                )

            except (ConnectionError, OSError) as e:
                self.add_message(f"Connection error: {e}")

        self.message_entry.delete(0, END)

   def recv_message(self):
        try:
            file_reader = self.client_socket.makefile("r")
            for line in file_reader:
                message = line.strip()
                if not message:
                    continue

                """if message.startswith("PLAYERS:"):
                    count = message.split(":", 1)[1]
                    self.after(
                        self.update_player_count,
                        count
                    )"""

                if message.startswith("MSG:"):
                    parts = message.split(":", 2)

                    if len(parts) == 3:
                        name = parts[1]
                        text = parts[2]
                        is_me = (name == self.username)

                        self.after(
                            0,
                            self.add_message,
                            text,
                            is_me,
                            name
                        ) 
                if message.startswith("JOIN:"):
                    name = message.split(":", 1)[1]
                    self.after(0, self.add_message, f"{name} joined the chat")
                if message.startswith("QUIT:"):
                    self.after(0, self.add_message, f"{name} left the chat")
                    
        except (ConnectionError, OSError):
            pass 


win = MainWindow()
win.mainloop()
