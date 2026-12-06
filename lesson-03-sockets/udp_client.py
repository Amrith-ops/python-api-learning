# UDP client: drops a postcard in the post and waits a little for one back.
import socket

HOST = "127.0.0.1"
PORT = 5001

# Get a mailbox. SOCK_DGRAM = UDP. No connect(): no handshake, no call.
client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Don't wait forever: UDP never tells us if the postcard was lost.
client.settimeout(2)

# Post it. sendto() returns as soon as the bytes leave; nobody confirms delivery.
client.sendto(b"Hello by postcard!", (HOST, PORT))
print(f"Postcard sent to {HOST}:{PORT}")

try:
    reply, server_addr = client.recvfrom(1024)
    print(f"Reply from {server_addr[0]}:{server_addr[1]}: {reply.decode()}")
except socket.timeout:
    print("No reply after 2 seconds. Lost? Nobody home? UDP can't tell us.")
except ConnectionResetError:
    # Windows only: the OS may report that nobody was at that port.
    print("Windows says nobody was listening on that port.")

client.close()
