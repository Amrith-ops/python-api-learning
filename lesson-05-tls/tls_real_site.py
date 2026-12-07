# TLS client for a real website: does DNS, the TCP handshake, then the TLS handshake,
# prints what the shop showed us (its ID card), and sends one HTTP request in the locked box.
#
# Analogy: TCP is the phone line. TLS is you and the shop agreeing on a private code
# (paint mixing) and checking the shop's ID card (certificate) before you read out your order.
#
# Run:  python tls_real_site.py                 (uses www.python.org)
#       python tls_real_site.py www.google.com
import socket
import ssl
import sys

HOST = sys.argv[1] if len(sys.argv) > 1 else "www.python.org"
PORT = 443  # the standard "extension number" for HTTPS

# A context is the rulebook for every TLS connection we make. create_default_context() means:
# - use your OS's root store (the list of notaries/CAs your computer already trusts)
# - check the certificate chain leads to one of them          (check 1: is the ID card real?)
# - check the name on the card matches HOST                   (is it the card for this shop?)
# - refuse old versions (TLS 1.0 / 1.1) and weak ciphers
context = ssl.create_default_context()

print(f"1. DNS: looking up {HOST} ...")
ip = socket.getaddrinfo(HOST, PORT, type=socket.SOCK_STREAM)[0][4][0]
print(f"   {HOST} -> {ip}")

# Lesson 1 and 3: the TCP handshake (SYN, SYN-ACK, ACK). No TLS yet, the line is open but not private.
print(f"2. TCP: connecting to {ip}:{PORT} (SYN, SYN-ACK, ACK) ...")
plain = socket.create_connection((HOST, PORT), timeout=10)
print(f"   connected from our temporary port {plain.getsockname()[1]}")

# THE TLS HANDSHAKE happens inside this one line. In order, on the wire:
#   ClientHello        -> we send: "TLS 1.3 please", our ciphers, our key share (orange paint),
#                         and server_hostname (SNI) so the server knows which shop's card to show
#   ServerHello        <- shop sends its key share (green paint). Both sides now mix the brown
#                         (shared secret) and derive session keys. Everything after this is locked.
#   Certificate        <- shop sends its ID card plus the intermediate CA's card (the chain)
#   CertificateVerify  <- shop signs the whole conversation so far with its private key
#                         (check 2: the holder of the card really is the shop, not a photocopy)
#   Finished           <- shop proves it saw the same conversation we did
#   Finished           -> we prove the same
# Python checks the chain, the name and the signature for us. If any check fails,
# wrap_socket raises ssl.SSLCertVerificationError and we never send a byte of HTTP.
print("3. TLS: handshake (ClientHello, ServerHello, Certificate, CertificateVerify, Finished) ...")
tls = context.wrap_socket(plain, server_hostname=HOST)
print("   handshake done, both checks passed")

print()
print(f"TLS version : {tls.version()}")
name, protocol, bits = tls.cipher()
print(f"Cipher      : {name}  ({bits}-bit session key)")
print("              AES/CHACHA20 = the lock for each message, SHA256/SHA384 = the hash used to make the keys")

# The shop's ID card, already checked. getpeercert() returns a dict.
cert = tls.getpeercert()


def flatten(name_parts):
    # Turns ((('commonName', 'www.python.org'),), ...) into "commonName=www.python.org, ..."
    return ", ".join(f"{k}={v}" for part in name_parts for (k, v) in part)


print()
print("The shop's ID card (certificate):")
print(f"  Issued to (subject) : {flatten(cert['subject'])}")
print(f"  Stamped by (issuer) : {flatten(cert['issuer'])}")
print(f"  Valid from          : {cert['notBefore']}")
print(f"  Valid until         : {cert['notAfter']}")
san = [value for (kind, value) in cert.get("subjectAltName", ())]
shown = ", ".join(san[:6]) + (f"  (+{len(san) - 6} more)" if len(san) > 6 else "")
print(f"  Names it covers(SAN): {shown}")
print(f"  Your HOST '{HOST}' must match one of these names, or the handshake fails.")

# The chain walk: shop's card -> stamped by an intermediate CA -> stamped by a root CA in your root store.
# get_verified_chain() is new in Python 3.13. Reading the cards needs the cryptography package.
print()
print("The chain Python walked (check 1, 'is the card real?'):")
if hasattr(tls, "get_verified_chain"):
    try:
        from cryptography import x509

        chain = tls.get_verified_chain()
        for depth, der in enumerate(chain):
            card = x509.load_der_x509_certificate(bytes(der))
            if depth == 0:
                label = "site (the shop)"
            elif depth == len(chain) - 1:
                label = "root (in your root store)"
            else:
                label = "intermediate CA"
            print(f"  {depth}. {label:26} {card.subject.rfc4514_string()}")
            print(f"     {'stamped by':26} {card.issuer.rfc4514_string()}")
    except ImportError:
        count = len(tls.get_verified_chain())
        print(f"  {count} cards in the chain. Run 'pip install cryptography' to see who each one is.")
else:
    print("  Needs Python 3.13+ to list. Idea: site card -> intermediate CA -> root CA in your OS root store.")

# Now HTTP, exactly like lesson 4, but inside the locked box. tls.sendall() locks (encrypts)
# the bytes and hands them to TCP. TCP only ever carries locked bytes.
request = (
    f"GET / HTTP/1.1\r\n"
    f"Host: {HOST}\r\n"
    f"User-Agent: lesson-05-tls\r\n"
    f"Accept: */*\r\n"
    f"Connection: close\r\n"
    f"\r\n"
)
tls.sendall(request.encode())

# tls.recv() takes locked bytes from TCP, unlocks (decrypts) and checks them, then gives us plain text.
reply = b""
while b"\r\n" not in reply:
    chunk = tls.recv(4096)
    if not chunk:
        break
    reply += chunk

status_line = reply.split(b"\r\n", 1)[0].decode(errors="replace")
print()
print(f"HTTP over TLS, first line of the reply: {status_line}")

tls.close()  # sends a TLS close_notify ("I'm done"), then TCP FIN
