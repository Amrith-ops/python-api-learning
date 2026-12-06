# TCP client: dials the server, says something, prints the reply, hangs up.
import socket

HOST = "127.0.0.1"  # who to call (this computer)
PORT = 5000         # which extension

# Pick up a handset. SOCK_STREAM = TCP.
client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

# Dial. Underneath: the OS picks a temporary port for us and runs SYN -> SYN-ACK -> ACK.
# If nobody is listening, this fails with "connection refused".
client.connect((HOST, PORT))
my_ip, my_port = client.getsockname()
print(f"Connected to {HOST}:{PORT} from {my_ip}:{my_port}")

# Speak. Underneath: TCP splits bytes into segments and resends any that get lost.
client.sendall(b"Hello from the client!")

# Wait for the answer (up to 1024 bytes).
reply = client.recv(1024)
print(f"Server replied: {reply.decode()}")

# Hang up. Underneath: FIN/ACK.
client.close()
