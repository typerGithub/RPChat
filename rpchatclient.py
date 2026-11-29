from socket import *
import threading

from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Button, Input, RichLog, Static


class ChatApp(App):
    CSS = """
    #messages {
        height: 1fr;
        border: solid green;
    }

    #players {
        height: 1;
    }

    Horizontal {
        height: 3;
        width: 100%;
    }

    #message_input {
        width: 1fr;
    }

    #send {
        width: 10;
    }
    """

    def __init__(self):
        super().__init__()
        self.username = input("Введите юзернейм: ")
        self.client_socket = socket(AF_INET, SOCK_STREAM)
        self.client_socket.connect(("192.168.10.159", 1488))

    def compose(self) -> ComposeResult:
        yield Vertical(
            Static("RPChat", id="title"),
            Static("0 людей", id="players"),
            RichLog(id="messages", wrap=True),
            Horizontal(
                Input(
                    placeholder="Введите сообщение...",
                    id="message_input"
                ),
                Button(
                    "Send",
                    id="send",
                    variant="primary"
                )
            )
        )

    def on_mount(self):
        self.client_socket.send(self.username.encode())

        threading.Thread(
            target=self.receive_messages,
            daemon=True
        ).start()

    def receive_messages(self):
        try:
            file_reader = self.client_socket.makefile("r")
            
            for line in file_reader:
                message = line.strip()
                if not message:
                    continue

                # Handle player count updates
                if message.startswith("PLAYERS:"):
                    count = message.split(":", 1)[1]
                    self.call_from_thread(self.update_player_count, count)
                elif message.startswith("JOIN:"):
                    name = message.split(":", 1)[1]
                    self.call_from_thread(self.show_message, f"{name} joined the chat")

                elif message.startswith("QUIT:"):
                    name = message.split(":", 1)[1]
                    self.call_from_thread(self.show_message, f"{name} left the chat")

                elif message.startswith("MSG:"):
                    content = message.split(":", 1)[1]
                    sender, text = content.split(":", 1)
                    sender = sender.strip()
                    text = text.strip()

                    if sender == self.username:
                        self.call_from_thread(self.show_message, f"You: {text}")
                    else:
                        self.call_from_thread(self.show_message, f"{sender}: {text}")
                        
        except (ConnectionError, OSError):
            pass

    def update_player_count(self, count):
        players_widget = self.query_one("#players", Static)
        players_widget.update(f"{count} людей")

    def show_message(self, message):
        messages_widget = self.query_one("#messages", RichLog)
        messages_widget.write(message)

    def on_button_pressed(self, event: Button.Pressed):
        if event.button.id != "send":
            return

        input_box = self.query_one("#message_input", Input)
        message = input_box.value.strip()

        if not message:
            return

        try:
            self.client_socket.send(message.encode())
            input_box.value = ""
        except (ConnectionError, OSError):
            self.query_one("#messages", RichLog).write("Соединение с сервером потеряно.")

    def on_unmount(self):
        try:
            self.client_socket.close()
        except OSError:
            pass


if __name__ == "__main__":
    ChatApp().run()
