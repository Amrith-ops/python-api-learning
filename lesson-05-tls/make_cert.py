# Makes a self-signed certificate for "localhost", so our local TLS server has an ID card.
#
# Analogy: a real shop gets its ID card stamped by a notary (a CA like Let's Encrypt).
# Here the shop stamps its OWN card. It works, but nobody's root store trusts that stamp,
# so a normal client says "Your connection is not private". That's the point of the lesson.
#
# Run once:  pip install cryptography
#            python make_cert.py
# Creates:   cert.pem (the ID card, public, fine to share)
#            key.pem  (the private key, the shop's secret pen. Never share or commit it.)
import datetime
import ipaddress

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.x509.oid import ExtendedKeyUsageOID, NameOID

# Step 1: the shop makes its own key pair. The private key stays here; the public key goes on the card.
private_key = ec.generate_private_key(ec.SECP256R1())

# Step 2: fill in the card. Subject = who the card is for. Issuer = who stamped it.
# Self-signed means subject and issuer are the same shop.
name = x509.Name([
    x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Lesson 5 Grocery (self-signed)"),
])
now = datetime.datetime.now(datetime.timezone.utc)

card = (
    x509.CertificateBuilder()
    .subject_name(name)
    .issuer_name(name)  # same as subject: "I vouch for myself"
    .public_key(private_key.public_key())
    .serial_number(x509.random_serial_number())
    .not_valid_before(now - datetime.timedelta(minutes=5))
    .not_valid_after(now + datetime.timedelta(days=365))
    # SAN = the names this card is valid for. Clients check the hostname against this list.
    .add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.IPAddress(ipaddress.ip_address("127.0.0.1")),
        ]),
        critical=False,
    )
    # The card is its own root, so mark it as one that can stamp (a CA) and say what the key may do.
    .add_extension(x509.BasicConstraints(ca=True, path_length=0), critical=True)
    .add_extension(
        x509.KeyUsage(
            digital_signature=True, key_cert_sign=True, crl_sign=False,
            content_commitment=False, key_encipherment=False, data_encipherment=False,
            key_agreement=False, encipher_only=False, decipher_only=False,
        ),
        critical=True,
    )
    .add_extension(x509.ExtendedKeyUsage([ExtendedKeyUsageOID.SERVER_AUTH]), critical=False)
    .add_extension(x509.SubjectKeyIdentifier.from_public_key(private_key.public_key()), critical=False)
    .add_extension(
        x509.AuthorityKeyIdentifier.from_issuer_public_key(private_key.public_key()), critical=False
    )
    # Step 3: stamp it. Here the shop signs with its OWN private key (a real CA would sign with theirs).
    .sign(private_key, hashes.SHA256())
)

with open("cert.pem", "wb") as f:
    f.write(card.public_bytes(serialization.Encoding.PEM))

with open("key.pem", "wb") as f:
    f.write(private_key.private_bytes(
        serialization.Encoding.PEM,
        serialization.PrivateFormat.PKCS8,
        serialization.NoEncryption(),
    ))

print("Wrote cert.pem (ID card) and key.pem (private key)")
print(f"  Issued to : {card.subject.rfc4514_string()}")
print(f"  Stamped by: {card.issuer.rfc4514_string()}   <- same as above, so it's self-signed")
print(f"  Valid for : localhost, 127.0.0.1 until {card.not_valid_after_utc:%Y-%m-%d}")
