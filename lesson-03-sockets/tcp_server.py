# TCP server: waits for one client, reads its message, replies, hangs up.
# Analogy: the OS is a telephone exchange, the socket is your handset.
import socket

HOST = "127.0.0.1"  # this computer only (loopback)
PORT = 5000         # the "extension number" clients will dial

# Pick up a handset. AF_INET = IPv4, SOCK_STREAM = TCP (a reliable call).
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Let us restart the server straight away. Without this, the old connection's
# TIME_WAIT row in the connection table can block port 5000 for a minute (on Mac/Linux).
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

# Claim extension 5000 at the exchange. Underneath: the OS ties this socket to IP+port.
server.bind((HOST, PORT))

# Switch the ringer on. Underneath: the OS starts answering SYNs for us (state LISTENING).
server.listen()
print(f"Server listening on {HOST}:{PORT} ...")

# Wait for a call and answer it. The handshake (SYN, SYN-ACK, ACK) is already done by the OS;
# accept() hands us a NEW handset just for this caller, plus the caller's address.
conn, (client_ip, client_port) = server.accept()
print(f"Connected by {client_ip}:{client_port}  (their temporary port)")

# Listen for what they say. Underneath: read up to 1024 bytes from the OS receive buffer.
data = conn.recv(1024)
print(f"Received: {data.decode()}")

# Talk back. Underneath: bytes go into the send buffer; TCP delivers and ACKs them.
conn.sendall(b"Hello from the server!")

# Hang up both handsets. Underneath: FIN/ACK closes the connection.
conn.close()
server.close()
print("Server closed")
