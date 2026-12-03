from socket import *
from google import genai
from random import *

gemini_client = genai.Client(
    api_key="AQ.Ab8RN6Kq0gRuun7YCtLf7nuQv8xa7YL1Kz9CzXQDZngWl5BTqA"
)

server_socket = socket(AF_INET, SOCK_STREAM)
server_socket.bind(("localhost", 1488))
server_socket.listen(5)
server_socket.setblocking(False)

clients = []

print("Server started on localhost:1488")


def broadcast(message, exclude=None):
    for client_info in clients[:]:
        if client_info == exclude:
            continue
        try:
            client_info[0].send((message + "\n").encode())
        except (ConnectionError, OSError):
            pass


while True:
    try:
        connection, address = server_socket.accept()
        connection.setblocking(False)
        print(f"Connection from {address}")
        clients.append([connection, None])

    except BlockingIOError:
        pass

    for client_info in clients[:]:
        connection = client_info[0]
        name = client_info[1]
        try:
            data = connection.recv(1024)
            if not data:
                raise ConnectionError
            message = data.decode().strip()
            if not message:
                continue

            if name is None:
                client_info[1] = message
                name = message
                print(f"[JOIN] {name}")
                connection.send(
                    f"MSG:Server: Добро пожаловать {name} в RPChat!\n".encode()
                )
                broadcast(
                    f"JOIN:{name}",
                    exclude=client_info
                )
                broadcast(
                    f"PLAYERS:{len(clients)}"
                )
                continue


            if message.startswith("(") and ")" in message:
                prompt, text = message[1:].split(")", 1)
                prompt = prompt.strip()
                text = text.strip()
                if not prompt or not text:
                    continue
                print(f"[PROMPT] {prompt}")
                print(f"[MESSAGE] {text}")
                try:
                    response = gemini_client.models.generate_content(
                        model="gemini-3.5-flash-lite",
                        contents=(
                            f"Измени сообщение по этому промпту(просто сообщение без вот вариант и тд...): "
                            f"({prompt})\n"
                            f"Сообщение: {text}"
                        ),
                    )
                    message = response.text.strip()
                    print(
                        f"[AI MESSAGE] {name}: {message}"
                    )
                except Exception as e:
                    print(f"[GEMINI ERROR] {e}")
                    connection.send(
                        b"MSG:Server: AI error. Message was not sent."
                    )
                    continue

            elif message == "/mogall":
                connection.send("MSG:Server: ты могнул всех\n".encode())
            elif message == "/ll2lll":
                connection.close()
            elif message == "/coin":
                coin = randint(1,2)
                if coin == 1:
                    connection.send("MSG:Server: Выпала решка\n".encode())
                else:
                    connection.send("MSG:Server: Выпала орел\n".encode())

            elif message == "/tckall":
                connection.send("MSG:Server: *Всех забрали ТЦК*\n".encode())
            elif message == "/svoall":
                connection.send("MSG:Server: *Всех забрали на СВО(в россию(в ссылку))*".encode())
            elif message == "/fastfetch":
                msg = """
MSG:Server:
╭───────────╮
Logika          │ 󰇅 os      │ RPChat Server
SVO, TCK        │ 󰨇 de      │ Hyprland 0.57.2 (Wayland)
Tails, lel      │  pkgs    │ 1488 (pacman)
Slackware       │  shell   │ bash 5.3.20
Gentoo, Slax    │ 󰍛 kernel  │ Linux 10.11-arch1-1
Debian, Arch    │ 󰔟 uptime  │ 148852427854d
RPChat Server   │ 󰔟 os age  │ 94 days
                │  memory  │ 0.000000000000000000001 GiB / 7.53 GiB
                ├───────────┤
                │  colors  │ ● ● ● ● ● ● ●
                ╰───────────╯
"""

                connection.sendall(msg.encode("utf-8"))
                print(
                    """
                    MSG:Server:
                  ╭───────────╮ 
  Logika          │ 󰇅 os      │ RPChat Server
  SVO, TCK        │ 󰨇 de      │ Hyprland 0.57.2 (Wayland)
  Tails, lel      │  pkgs    │ 1488 (pacman)
  Slackware       │  shell   │ bash 5.3.20
  Gentoo, Slax    │ 󰍛 kernel  │ Linux 10.11-arch1-1
  Debian, Arch,   │  uptime  │ 148852427854d
  RPChat SErver   │ 󰔟 os age  │ 94 days
                  │  memory  │ 0.000000000000000000001 GiB / 7.53 GiB (1e-1000%)
                  ├───────────┤ 
                  │  colors  │ ● ● ● ● ● ● ● 
                  ╰───────────╯\n
 
                    """
                        )
                
            else:
                print(
                    f"[MESSAGE] {name}: {message}"
                )
            broadcast(
                    f"MSG:{name}: {message}"
            )
        except BlockingIOError:
            pass

        except (ConnectionError, OSError):

            if name:
                print(f"[QUIT] {name}")
                if client_info in clients:
                    clients.remove(client_info)
                connection.close()
                broadcast(
                    f"QUIT:{name}"
                )
                broadcast(
                    f"PLAYERS:{len(clients)}"
                )
            else:
                print(
                    "Client disconnected before sending name."
                )
                if client_info in clients:
                    clients.remove(client_info)
                connection.close()
