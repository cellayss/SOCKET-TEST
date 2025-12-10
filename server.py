import socket
import threading
import datetime

clients = {}     
private_target = None
private_conn = None

def timestamp():
    return datetime.datetime.now().strftime("%H:%M:%S")

def broadcast(message, exclude=None):
    for conn in list(clients.keys()):
        if conn != exclude:
            try:
                conn.send(message.encode())
            except:
                pass

def handle_client(conn, addr):
    global private_target, private_conn

    conn.send("Masukkan username: ".encode())
    username = conn.recv(1024).decode().strip()
    clients[conn] = username

    print(f"[{timestamp()}] Client Connected")
    print(f"   Username : {username}")
    print(f"   Address  : {addr[0]}:{addr[1]}\n")

    broadcast(f"[{timestamp()}] INFO : {username} has joined the chat\n")

    print("Incoming messages:")
    print("------------------------------\n")

    while True:
        try:
            msg = conn.recv(1024).decode()
            if not msg:
                break
            if msg.strip() == "/chatserver":
                private_target = username
                private_conn = conn

                print(f"\nNow in PRIVATE MODE with {username}\n")
                private_conn.send("SERVER_PRIVATE_MODE_ACTIVE".encode())
                continue
            if private_target == username:

                if msg.strip() == "/exitpm":
                    print(f"{username} keluar dari private mode.\n")
                    private_conn.send("SERVER_PRIVATE_MODE_END".encode())
                    private_target = None
                    private_conn = None
                    continue

                print(f"[{timestamp()}] (PRIVATE) {username} : {msg}")
                continue

            if msg.startswith("@server "):
                private_text = msg.replace("@server ", "")
                print(f"[{timestamp()}] (PRIVATE) {username} : {private_text}")

                conn.send(
                    f"[{timestamp()}] SERVER (PRIVATE) : Pesan kamu sudah diterima.\n".encode()
                )
                continue

            if msg.strip() == "/exit":
                break

            print(f"[{timestamp()}] {username} : {msg}")
            broadcast(f"[{timestamp()}] {username} : {msg}", exclude=conn)

        except:
            break

    print(f"[{timestamp()}] Client Disconnected : {username}\n")
    broadcast(f"[{timestamp()}] INFO : {username} has left the chat\n")

    if private_target == username:
        print(f"Private mode cancelled (client '{username}' disconnected)\n")
        private_target = None
        private_conn = None

    del clients[conn]
    conn.close()


def server_console():
    global private_target, private_conn

    while True:
        if private_target:
            cmd = input(f"Server (private:{private_target}) > ")
        else:
            cmd = input("Server > ")

        if cmd.startswith("/chat "):
            uname = cmd.replace("/chat ", "").strip()

            for conn, user in clients.items():
                if user == uname:
                    private_target = uname
                    private_conn = conn
                    private_conn.send("SERVER_PRIVATE_MODE_ACTIVE".encode())
                    print(f"\nNow in PRIVATE MODE with {uname}\n")
                    break
            else:
                print("Username tidak ditemukan.\n")
            continue

        if cmd == "/exitpm":
            print("Keluar dari PRIVATE MODE\n")

            if private_conn:
                try:
                    private_conn.send("SERVER_PRIVATE_MODE_END".encode())
                except:
                    print("Gagal kirim notifikasi END ke client.\n")

            private_target = None
            private_conn = None
            continue

        if private_target:
            try:
                private_conn.send(
                    f"[{timestamp()}] SERVER (PRIVATE) : {cmd}\n".encode()
                )
            except:
                print("Error sending private message.\n")
            continue

        if cmd == "/clients":
            print("\n--- Clients Online ---")
            for c in clients.values():
                print(c)
            print("-----------------------\n")
            continue

        if cmd.startswith("/pm "):
            try:
                _, uname, text = cmd.split(" ", 2)
                for conn, user in clients.items():
                    if user == uname:
                        conn.send(f"[{timestamp()}] SERVER (PM) : {text}\n".encode())
                        print(f"PM sent to {uname}\n")
                        break
                else:
                    print("User tidak ditemukan.\n")
            except:
                print("Format: /pm username pesan\n")
            continue

        # Pesan normal
        broadcast(f"[{timestamp()}] SERVER : {cmd}\n")


def start_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind(("10.43.72.19", 9000))
    server.listen()

    print("=== Python Multi-Client Chat Server ===")
    print("Server running on 10.43.72.19:9000")
    print("Waiting for clients...\n")

    threading.Thread(target=server_console, daemon=True).start()

    while True:
        conn, addr = server.accept()
        threading.Thread(target=handle_client, args=(conn, addr), daemon=True).start()

start_server()
