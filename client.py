import socket
import threading
import datetime

private_mode = False

def timestamp():
    return datetime.datetime.now().strftime("%H:%M:%S")

def receive(sock):
    global private_mode

    while True:
        try:
            msg = sock.recv(1024).decode() # Menunggu pesan dari server

            if not msg:
                print("\n[Disconnected from server]")
                break

            # Server aktifkan private mode
            if msg == "SERVER_PRIVATE_MODE_ACTIVE":
                private_mode = True
                print("\n=== PRIVATE MODE WITH SERVER ===")
                print("Semua pesanmu hanya ke server")
                print("--------------------------------")
                continue

            # Server menutup private mode
            if msg == "SERVER_PRIVATE_MODE_END":
                private_mode = False
                print("\n=== PRIVATE MODE ENDED ===\n")
                continue

            # Pesan private dari server
            if "(PRIVATE)" in msg:
                print(msg)
                continue

            # Menampilkan group chat biasa
            print(msg)

        except:
            break


# Fungsi menghubungkan ke server & menangani input user
def start_client(): 
    global private_mode

    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.connect(("127.0.0.1", 9000))

    username_prompt = sock.recv(1024).decode()
    print(username_prompt, end="")
    username = input()
    sock.send(username.encode())

    print(f"\nConnected to server: 127.0.0.1:9000")
    print(f"Logged in as: {username}")
    print("\nMessages:")
    print("------------------------------\n")

    # Menjalankan thread penerima
    threading.Thread(target=receive, args=(sock,), daemon=True).start()

    while True:
        msg = input()

        # Keluar dari program
        if msg.strip() == "/exit":
            sock.send(msg.encode())
            break

        # Meminta private mode 2 arah ke server
        if msg.strip() == "/chatserver":
            sock.send(msg.encode())
            continue

        # Keluar dari private mode
        if msg.strip() == "/exitpm":
            sock.send(msg.encode())
            private_mode = False
            print("\n=== EXIT PRIVATE MODE ===\n")
            continue

        # Private mode aktif kirim ke server saja
        if private_mode:
            sock.send(msg.encode())
            continue

        # Normal (group chat)
        sock.send(msg.encode())

    sock.close()

start_client()