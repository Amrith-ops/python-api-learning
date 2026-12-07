# Lesson 3's TCP client, wrapped in TLS. Talks to tls_server.py on 127.0.0.1:5443.
#
# Run it three ways (see README):
#   python tls_client.py                          normal browser rules: rejects the self-signed card
#   python tls_client.py --trust cert.pem         trust this one card on purpose: works
#   python tls_client.py --trust cert.pem --name grocery.com   card is real, but for the wrong name
import argparse
import socket
import ssl

HOST = "127.0.0.1"
PORT = 5443

parser = argparse.ArgumentParser(description="TLS client for the lesson 5 server")
parser.add_argument("--trust", metavar="CERT_FILE",
                    help="also trust this certificate, as if it were in your root store")
parser.add_argument("--name", default="localhost",
                    help="the name we expect on the server's card (default: localhost)")
args = parser.parse_args()

# Same rulebook as a browser: trust only your OS root store, check the chain and the name.
context = ssl.create_default_context()
if args.trust:
    # Add one extra notary we choose to trust. For a self-signed card, the card IS its own notary.
    context.load_verify_locations(cafile=args.trust)
    print(f"Trusting the OS root store plus {args.trust}")
else:
    print("Trusting only the OS root store (like a browser)")

# 1. TCP handshake, exactly like lesson 3.
plain = socket.create_connection((HOST, PORT), timeout=5)
print(f"TCP connected to {HOST}:{PORT} from port {plain.getsockname()[1]}. Not private yet.")

# 2. TLS handshake. server_hostname is put in the ClientHello (SNI) and is the name we
#    check the card against. Python does both checks here:
#    check 1: does the card's chain lead to a notary we trust?
#    check 2: did the holder sign this handshake with the card's private key (CertificateVerify)?
#    plus: does the name on the card match server_hostname?
try:
    tls = context.wrap_socket(plain, server_hostname=args.name)
except ssl.SSLCertVerificationError as e:
    print()
    print("REJECTED: this is Python's version of the browser's 'Your connection is not private' page.")
    print(f"  Reason from OpenSSL: {e.verify_message}")
    if "self-signed" in e.verify_message or "self signed" in e.verify_message:
        print("  The card was stamped by the shop itself, and no notary in your root store vouches for it.")
    elif "mismatch" in e.verify_message.lower():
        print(f"  The card is genuine, but it's for 'localhost', not '{args.name}'.")
    print("  We hung up before sending a single byte of our message.")
    raise SystemExit(1)

print(f"TLS handshake done: {tls.version()}, cipher {tls.cipher()[0]}")
cert = tls.getpeercert()
issued_to = dict(part[0] for part in cert["subject"])["commonName"]
stamped_by = dict(part[0] for part in cert["issuer"])["commonName"]
print(f"Card issued to '{issued_to}', stamped by '{stamped_by}'")

# 3. Talk. sendall() locks the bytes; recv() unlocks the reply.
tls.sendall(b"Hello from the TLS client!")
reply = tls.recv(1024)
print(f"Server replied: {reply.decode()}")

tls.close()
