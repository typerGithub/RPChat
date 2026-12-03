from customtkinter import *
from PIL import *
from os import *

window = CTk()
window.geometry("880x500")
window.title("LogiTalk(колаборация с MAX)")

set_appearance_mode("Light")

bg = Image.open("bg.png")
bg2 = CTkImage(light_image=bg, dark_image=bg, size=(550, 500))

label = CTkLabel(window, image=bg2, text="")
label.place(x=0, y=0)

welcome = CTkLabel(window, text="Welcome", font=("Arial", 65, "bold"), text_color="white", fg_color="transparent")
welcome.place(x=130, y=200)

label2 = CTkLabel(window, text="LogiTalk", font=("Arial", 24, 'bold'), text_color="DarkOrchid2")
label2.place(x=670, y=100)

def run_chat():
    imya = Imya.get()
    window.destroy()
    system(f"python3 lelele.py --name {imya}")

Imya = CTkEntry(window, width=310, height=45, corner_radius=500, border_width=0, fg_color="#E9E5FA", text_color="#6652B5", placeholder_text="☻ Имя", placeholder_text_color="#6652B5", font=("Arial", 20, "bold"))
Imya.place(x=560, y=200)

btn = CTkButton(window, fg_color="DarkOrchid2", hover_color="DarkOrchid3", text="ВОЙТИ В МАХ", corner_radius=500, width=100, height=50, font=("Arial", 25, 'bold'), command=run_chat)
btn.place(x=600, y=320)

window.mainloop()
