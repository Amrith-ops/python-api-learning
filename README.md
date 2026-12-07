# Python API learning

Lesson-by-lesson code while I learn networking and production-grade Python APIs.
It starts with how computers talk (sockets, HTTP, TLS) and ends in a case study: an online grocery order service.

## Get the code

```
git clone https://github.com/Amrith-ops/python-api-learning.git
cd python-api-learning
```

## What you need

- Python 3.10 or newer (`python --version` to check)
- Lessons 3 and 4 use only Python's standard library, so there is nothing to install.
- Lesson 5 needs one package to make a practice certificate: `python -m pip install cryptography`

## Lessons

1. Layers, IP, ports and the TCP handshake (in chat, no code)
2. DNS (in chat, no code)
3. [TCP vs UDP and sockets](lesson-03-sockets/)
4. [HTTP in depth: a tiny HTTP server on raw sockets](lesson-04-http/)
5. [TLS and HTTPS: the locked box on top of TCP](lesson-05-tls/)
6. Proxies, load balancers and API styles (coming)

After the foundations: the grocery order service, built step by step.
