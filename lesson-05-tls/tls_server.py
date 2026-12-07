# Lesson 3's TCP server, wrapped in TLS. Same phone line, but now every word is locked.
#
# Order of events for each caller:
#   1. accept()       the TCP handshake (done by the OS, exactly like lesson 3)
#   2. wrap_socket()  the TLS handshake on top of that open line (ServerHello, Certificate, ...)
#   3. recv()/send()  talk. TCP carries locked bytes; we only ever see unlocked text.
#
# Run:  python make_cert.py   (once, to create cert.pem and key.pem)
#       python tls_server.py  (stop with Ctrl+C)
import socket
import ssl

HOST = "127.0.0.1"
PORT = 5443  # lesson 3 used 5000 for plain TCP; 5443 reminds us this one is TLS (like 443)

# The server's rulebook: "I am a server" (PROTOCOL_TLS_SERVER), and here is my ID card + private key.
# The card is sent in the Certificate message; the private key signs CertificateVerify.
context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
context.minimum_version = ssl.TLSVersion.TLSv1_2
context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
server.bind((HOST, PORT))
server.listen()
server.settimeout(1)  # wake up every second so Ctrl+C works on Windows
print(f"TLS server listening on {HOST}:{PORT}  (press Ctrl+C to stop)")

try:
    while True:
        try:
            conn, (client_ip, client_port) = server.accept()  # 1. TCP handshake already done
        except socket.timeout:
            continue

        print(f"\nTCP connected: {client_ip}:{client_port}. Line is open but NOT private yet.")
        conn.settimeout(5)
        try:
            # 2. TLS handshake. Underneath:
            #    <- ClientHello (their key share, orange)
            #    -> ServerHello (our key share, green) ... both mix the brown, session keys ready
            #    -> Certificate (cert.pem) -> CertificateVerify (signed with key.pem) -> Finished
            #    <- Finished
            # If the client doesn't trust our card, IT hangs up here and we get an SSLError.
            tls = context.wrap_socket(conn, server_side=True)
        except ssl.SSLError as e:
            print(f"TLS handshake failed: {e.reason or e}")
            print("  (The handshake didn't finish. Usually the client rejected our ID card,")
            print("   we couldn't agree on a TLS version, or it wasn't speaking TLS at all.)")
            conn.close()
            continue
        except (ConnectionError, socket.timeout) as e:
            print(f"Client went away during the handshake: {e}")
            conn.close()
            continue

        print(f"TLS handshake done: {tls.version()}, cipher {tls.cipher()[0]}")

        try:
            # 3. recv() pulls locked bytes off TCP, unlocks and checks them, gives us plain text.
            data = tls.recv(1024)
            print(f"Received (already unlocked): {data.decode(errors='replace')}")
            # sendall() locks our reply before TCP carries it.
            tls.sendall(b"Hello from the TLS server! Nobody on the wifi could read this.")
        except (ssl.SSLError, ConnectionError, socket.timeout) as e:
            print(f"Problem while talking: {e}")
        finally:
            tls.close()  # TLS close_notify, then TCP FIN
except KeyboardInterrupt:
    print("\nStopping")
finally:
    server.close()
