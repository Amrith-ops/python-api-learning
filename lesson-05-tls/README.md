# Lesson 5: TLS, the locked box on top of TCP

**Analogy first.** Lesson 3's TCP socket is a phone line, and lesson 4's HTTP is the order slip you read out over it. On café wifi, anyone between you and the shop can listen to that line, change your order, or pretend to be the shop. TLS fixes all three before you say a word:

- **Paint mixing (key agreement).** You and the shop each keep a secret colour (red, blue), mix it with the public yellow, and swap the mixes (orange, green). Each side adds its own secret to the other's mix and you both get the same brown. Listeners only ever saw yellow, orange and green. The brown becomes the session key that locks every message (AES).
- **The ID card (certificate).** The shop shows a card stamped by a notary (a CA). Your computer checks two things: the stamp leads to a notary in its root store (**the card is real**), and the shop signed this very conversation with the card's private key (**the holder is the owner**, not someone with a photocopy).

**In time** TLS starts right after the TCP handshake. **In layers** it sits between HTTP and TCP: HTTP hands TLS plain text, TLS locks it, and TCP only ever carries locked bytes.

**The steps in code:**

| Step | Python line | What happens on the wire |
| --- | --- | --- |
| 1. TCP | `socket.create_connection(...)` / `accept()` | SYN, SYN-ACK, ACK (same as lesson 3) |
| 2. TLS handshake | `context.wrap_socket(...)` | ClientHello (orange) → ServerHello (green), Certificate, CertificateVerify, Finished ← → Finished |
| 3. Talk | `tls.sendall()` / `tls.recv()` | locked bytes; you only ever see unlocked text |
| 4. Hang up | `tls.close()` | TLS close_notify, then TCP FIN |

## Files

- `tls_real_site.py`: connects to a real HTTPS site, prints the TLS version, cipher, the site's certificate and the chain Python checked, then sends one HTTP request inside TLS.
- `make_cert.py`: makes a **self-signed** certificate for `localhost` (`cert.pem`) and its private key (`key.pem`).
- `tls_server.py`: lesson 3's TCP server wrapped in TLS, on port 5443. Keeps running so you can try several clients.
- `tls_client.py`: lesson 3's TCP client wrapped in TLS. Rejects the self-signed card by default, accepts it with `--trust cert.pem`.

`cert.pem` and `key.pem` are in `.gitignore`. A private key never goes into git, not even a practice one.

## Set up on Windows (once)

Open Command Prompt or PowerShell, `cd` into this folder, then:

```
python -m pip install cryptography
```

`make_cert.py` needs it. `tls_real_site.py` uses it only to print the names in the chain, and still runs without it. (If `python` isn't found, try `py` instead in every command.)

## Run it

**1. A real site.** One window is enough:

```
python tls_real_site.py
```

You'll see something like this (dates, ports and the CA's name will differ):

```
1. DNS: looking up www.python.org ...
   www.python.org -> 151.101.0.223
2. TCP: connecting to 151.101.0.223:443 (SYN, SYN-ACK, ACK) ...
   connected from our temporary port 53122
3. TLS: handshake (ClientHello, ServerHello, Certificate, CertificateVerify, Finished) ...
   handshake done, both checks passed

TLS version : TLSv1.3
Cipher      : TLS_AES_128_GCM_SHA256  (128-bit session key)

The shop's ID card (certificate):
  Issued to (subject) : commonName=www.python.org
  Stamped by (issuer) : countryName=..., organizationName=..., commonName=...
  Valid from          : ...
  Valid until         : ...
  Names it covers(SAN): www.python.org, ...

The chain Python walked (check 1, 'is the card real?'):
  0. site (the shop)            CN=www.python.org
     stamped by                 CN=<an intermediate CA>
  1. intermediate CA            CN=<an intermediate CA>
     stamped by                 CN=<a root CA>
  2. root (in your root store)  CN=<a root CA>
     stamped by                 CN=<a root CA>        <- a root stamps itself; your OS trusts it anyway

HTTP over TLS, first line of the reply: HTTP/1.1 200 OK
```

Try another site: `python tls_real_site.py www.google.com`. The chain list needs Python 3.13 or newer; on older versions it prints the idea instead.

If the issuer shows your **company's** name instead of a public CA, your network is opening and re-locking HTTPS on the way (a TLS-inspecting proxy), and your laptop trusts the company's root. That's the same trick as a man-in-the-middle, done with permission.

**2. Your own TLS server.** Make the ID card first:

```
python make_cert.py
```

```
Wrote cert.pem (ID card) and key.pem (private key)
  Issued to : O=Lesson 5 Grocery (self-signed),CN=localhost
  Stamped by: O=Lesson 5 Grocery (self-signed),CN=localhost   <- same as above, so it's self-signed
  Valid for : localhost, 127.0.0.1 until 2027-12-07
```

No `pip`? If you have Git for Windows, its Git Bash has `openssl`, and this one line makes the same two files:

```
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes -keyout key.pem -out cert.pem -days 365 -subj "/CN=localhost" -addext "subjectAltName=DNS:localhost,IP:127.0.0.1"
```

In window 1:

```
python tls_server.py
```

```
TLS server listening on 127.0.0.1:5443  (press Ctrl+C to stop)
```

If Windows Firewall asks about Python, you can click Cancel: everything stays on your own computer.

**2a. Like a browser: rejected.** In window 2:

```
python tls_client.py
```

```
Trusting only the OS root store (like a browser)
TCP connected to 127.0.0.1:5443 from port 53201. Not private yet.

REJECTED: this is Python's version of the browser's 'Your connection is not private' page.
  Reason from OpenSSL: self-signed certificate
  The card was stamped by the shop itself, and no notary in your root store vouches for it.
  We hung up before sending a single byte of our message.
```

Window 1 shows the shop's side: the TCP line opened, then the client hung up mid-handshake.

```
TCP connected: 127.0.0.1:53201. Line is open but NOT private yet.
TLS handshake failed: TLSV1_ALERT_UNKNOWN_CA
```

`UNKNOWN_CA` is the alert the client sent before hanging up: "I don't know who stamped your card."

**2b. Trust this one card on purpose: works.**

```
python tls_client.py --trust cert.pem
```

```
Trusting the OS root store plus cert.pem
TCP connected to 127.0.0.1:5443 from port 53210. Not private yet.
TLS handshake done: TLSv1.3, cipher TLS_AES_256_GCM_SHA384
Card issued to 'localhost', stamped by 'localhost'
Server replied: Hello from the TLS server! Nobody on the wifi could read this.
```

And in window 1:

```
TLS handshake done: TLSv1.3, cipher TLS_AES_256_GCM_SHA384
Received (already unlocked): Hello from the TLS client!
```

`--trust cert.pem` is the same as adding a notary to your root store, just for this one program. That's exactly what companies do with their internal CA.

## Experiments

1. **Right card, wrong shop.** Run `python tls_client.py --trust cert.pem --name grocery.com`. The card is trusted now, but it says `localhost`, so you get `Hostname mismatch, certificate is not valid for 'grocery.com'`. This is why the name check matters: a thief can get a real card for *their own* domain, but not for yours. For a real site with a broken card, try `python tls_real_site.py expired.badssl.com` or `self-signed.badssl.com` (badssl.com is a public test site with deliberately broken certificates) and read the last line of the error.
2. **Speak plain TCP to a TLS server.** In `..\lesson-03-sockets\tcp_client.py`, change `PORT = 5000` to `PORT = 5443` and run it. The client gets `ConnectionResetError` (on Windows `[WinError 10054]`), and the server prints `TLS handshake failed: WRONG_VERSION_NUMBER`. The server expected a ClientHello, whose first byte means "TLS handshake record", and got the letter `H` from "Hello" instead. Change the port back afterwards.
3. **Use a real browser.** With the server running, open https://localhost:5443 in Chrome or Edge. You get the real "Your connection is not private" page (`NET::ERR_CERT_AUTHORITY_INVALID`), the same rejection as step 2a. If you click Advanced and Proceed, the server window shows `Received (already unlocked): GET / HTTP/1.1 ...`: that's lesson 4's HTTP slip, arriving inside TLS. That's all HTTPS is. The browser then shows an error, because our server answers with a sentence, not an HTTP reply.
4. **See the paint mixing in the cipher name.** In `tls_client.py`, add `context.maximum_version = ssl.TLSVersion.TLSv1_2` right after `context = ssl.create_default_context()` and run with `--trust cert.pem`. The version becomes `TLSv1.2` and the cipher `ECDHE-ECDSA-AES256-GCM-SHA384`: **ECDHE** is the paint mixing, **ECDSA** is the kind of key on the card that signs, **AES256-GCM** is the lock, **SHA384** the hash. TLS 1.3 shortened the name to `TLS_AES_256_GCM_SHA384` because ECDHE is now the only choice. Then put `context.minimum_version = ssl.TLSVersion.TLSv1_3` in `tls_server.py`, restart it, and watch the TLS 1.2 client get refused (`TLSV1_ALERT_PROTOCOL_VERSION` on the client, `UNSUPPORTED_PROTOCOL` on the server). Undo both changes afterwards.
5. **Optional, with Wireshark.** Install Wireshark (tick Npcap with loopback support), capture on "Adapter for loopback traffic capture", and filter `tcp.port == 5000 || tcp.port == 5443`. Run lesson 3's plain pair and this lesson's pair. On 5000 you can read "Hello from the client!" in the bytes. On 5443 you'll see the Client Hello (with `localhost` still readable as the SNI name, like the hops widget showed), then only `Application Data` that you can't read.

## Questions to think about

- The server's private key never leaves `key.pem`. So what exactly travels in the Certificate message, and what in CertificateVerify?
- In experiment 1, the card is genuine and the signature is valid. Which check failed, and why would a browser be wrong to accept it?
- If someone copies `cert.pem` from your server, can they pretend to be your server? What if they copy `key.pem`?
- Your grocery API will run behind HTTPS. Where would you put the certificate: in your FastAPI code, or somewhere in front of it? (Lesson 6 answers this.)
