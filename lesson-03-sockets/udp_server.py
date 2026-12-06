# UDP server: no calls, just a mailbox. Postcards arrive, we read one and send one back.
import socket

HOST = "127.0.0.1"
PORT = 5001

# Get a mailbox. SOCK_DGRAM = UDP (datagrams, like postcards).
server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Put our address on the mailbox. There is no listen() and no accept(): no calls to answer.
server.bind((HOST, PORT))
print(f"UDP server waiting on {HOST}:{PORT} ...")

# Wait for one postcard. recvfrom() gives the bytes AND the sender's return address.
data, (client_ip, client_port) = server.recvfrom(1024)
print(f"Got postcard from {client_ip}:{client_port}: {data.decode()}")

# Send a postcard back to that address. Nothing confirms it arrived.
server.sendto(b"Hello back, by postcard!", (client_ip, client_port))

server.close()
print("UDP server closed")
