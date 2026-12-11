from socket import *
from google import genai
from random import *
from time import *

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
            elif message == "/l2lll":
                connection.closeall()
            elif message == "/coin":
                coin = randint(1,2)
                if coin == 1:
                    connection.send("MSG:Server: Выпала решка\n".encode())
                else:
                    connection.send("MSG:Server: Выпала орел\n".encode())

            elif message == "/tckall":
                connection.send("MSG:Server: *Всех забрали ТЦК*\n".encode())
            elif message == "/linuxraid":
                while True:
                    connection.send("MSG:Server: Linux is better than Windows!!!!!!!!!!!!!!!".encode())
                    sleep(100)
            elif message == "/dice":
                dice = randint(1,6)
                if dice == 1:
                    connection.send("MSG:Server: Выпало 1\n".encode())
                elif dice == 2:
                    connection.send("MSG:Server: Выпало 2\n".encode())
                elif dice == 3:
                    connection.send("MSG:Server: Выпало 3\n".encode())
                elif dice == 4:
                    connection.send("MSG:Server: Выпало 4\n".encode())
                elif dice == 5:
                    connection.send("MSG:Server: Выпало 5\n".encode())
                elif dice == 6:
                    connection.send("MSG:Server: Выпало 6\n".encode())
            elif message == "/slapall":
                connection.send("MSG:Server: *Ты дал подщечину всем*\n".encode())
            elif message == "/lesson":
                lesson = randint(1,3)
                if lesson == 1:
                    connection.send("MSG:Server: Доброго ранку, сьогодні ми вивчаемо натуральні числа!\n".encode())
                if lesson == 2:
                    connection.send("MSG:Server: Доброго ранку, сьогодні буде тема дієприкметники\n".encode())
                if lesson == 3:
                    connection.send("MSG:Server: Доброго ранку, сьогодні ми вивчаемо ознаки рівності трикутників\n".encode())
            elif message == "/petuhall":
                connection.send("MSG:Server: *Теперь все `петухи`*\n".encode())
            elif message == "/femboyall":
                connection.send("MSG:Server: Ты думал что ты крутой, дебил блин. Получай кик!\n".encode())
                connection.close()
            elif message == "/kozelall":
                connection.send("MSG:Server: *все в `козлов` превратились*\n".encode())
            elif message == "/help":
                connection.send("MSG:Server: /dice - кубик игральный")
                connection.send("MSG:Server: /coin - монетка")
                connection.send("MSG:Server: /lesson - выдает случайный урок")
                connection.send("MSG:Server: /slapall - даеш подщечину всем")
                connection.send("MSG:Server: /mogall - могаеш всех")
                connection.send("MSG:Server: /pethuall - все теперь `петухи`")
                connection.send("MSG:Server: /femboyall - по названию понятно и так")
                connection.send("MSG:Server: /kozelall - все теперь `козлы`")
                connection.send("MSG:Server: /tckall - здать всех в ТЦК")
                connection.send("MSG:Server: /linuxraid - рейд(не на твиче) линуксоидов")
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
