# Lesson 3: TCP vs UDP and sockets

**Analogy first.** The operating system is a telephone exchange. A socket is a handset you get from it.

- **TCP** is a phone call: you dial, the other side picks up, everything you say arrives in order, and you hang up at the end.
- **UDP** is a postcard: you write an address and drop it in the post. No call, no "got it", and it may never arrive.

**The steps in code:**

| Client (TCP) | Server (TCP) |
| --- | --- |
| `socket()` pick up a handset | `socket()` pick up a handset |
| | `bind()` claim extension 5000 |
| | `listen()` switch the ringer on |
| `connect()` dial (SYN, SYN-ACK, ACK) | `accept()` answer, get a new handset for this caller |
| `sendall()` / `recv()` talk | `recv()` / `sendall()` talk |
| `close()` hang up (FIN) | `close()` hang up |

UDP drops `listen`, `accept` and `connect`, and uses `sendto()` / `recvfrom()` with an address on every message.

## Files

- `tcp_server.py` and `tcp_client.py`: one TCP conversation on port 5000
- `udp_server.py` and `udp_client.py`: one UDP exchange on port 5001

## Run it on Windows

Open two Command Prompt or PowerShell windows and `cd` into this folder in both.

**1. TCP.** In window 1:

```
python tcp_server.py
```

You'll see:

```
Server listening on 127.0.0.1:5000 ...
```

In window 2:

```
python tcp_client.py
```

Window 2 (client) prints:

```
Connected to 127.0.0.1:5000 from 127.0.0.1:53817
Server replied: Hello from the server!
```

Window 1 (server) then prints:

```
Connected by 127.0.0.1:53817  (their temporary port)
Received: Hello from the client!
Server closed
```

The `53817` will be a different number each time. That's the temporary port the OS picked for the client, the same idea as the connection table from lesson 1: one row is `127.0.0.1:53817 <-> 127.0.0.1:5000`.

**2. UDP.** In window 1 run `python udp_server.py`, then in window 2 run `python udp_client.py`.

Client:

```
Postcard sent to 127.0.0.1:5001
Reply from 127.0.0.1:5001: Hello back, by postcard!
```

Server:

```
UDP server waiting on 127.0.0.1:5001 ...
Got postcard from 127.0.0.1:61022: Hello by postcard!
UDP server closed
```

If Windows Firewall asks about Python, you can click Cancel: everything here stays on your own computer (127.0.0.1).

## Experiments

1. **Call nobody.** With no server running, run `python tcp_client.py`. You'll get `ConnectionRefusedError` (on Windows: `[WinError 10061] ... the target machine actively refused it`). The OS at the other end answered your SYN with "nobody is on extension 5000".
2. **Post to nobody.** With no server running, run `python udp_client.py`. `sendto()` succeeds with no error. You only find out something is wrong because no reply comes (a 2 second timeout), or Windows may say nobody was listening.
3. **Watch the connection table.** Start `python tcp_server.py` and, in a third window, run `netstat -ano | findstr 5000`. You'll see `LISTENING`. To catch `ESTABLISHED`, add `input("Press Enter to send...")` right after `client.connect(...)` in `tcp_client.py`, run the client, and run netstat again while it waits. After it finishes, run netstat once more and look for `TIME_WAIT`.
4. **Send a long message.** In `tcp_client.py`, change the message to `b"A" * 5000`. The server's `recv(1024)` only gives you the first 1024 bytes. TCP is a stream of bytes, not a list of messages, so a real server keeps calling `recv()` until it has everything. Sometimes the client also gets `ConnectionResetError`: the server hung up with unread bytes still waiting, so its OS sent a reset (RST) instead of a polite goodbye (FIN). HTTP solves this with headers like `Content-Length` (lesson 4).

## Questions to think about

- Why does `accept()` give the server a *new* socket instead of reusing the listening one?
- Where did the TCP handshake actually happen: in your Python code, or in the OS?
- For grocery checkout payments, would you pick TCP or UDP? And for a live cricket score that updates every second?
- After the server closes, why does the connection table keep a `TIME_WAIT` row for a while instead of forgetting the call at once?
