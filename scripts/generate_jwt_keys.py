#!/usr/bin/env python3
"""Generate RSA key pair for JWT RS256 signing."""

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.backends import default_backend


def generate_jwt_keys():
    """Generate and display RSA key pair for JWT."""
    # Generate private key
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
        backend=default_backend(),
    )

    # Get public key
    public_key = private_key.public_key()

    # Serialize private key
    private_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode("utf-8")

    # Serialize public key
    public_pem = public_key.public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode("utf-8")

    print("=" * 80)
    print("JWT RSA Key Pair Generated")
    print("=" * 80)
    print("\n✓ Add these to your .env file:\n")
    print("JWT_PRIVATE_KEY=" + repr(private_pem))
    print("\nJWT_PUBLIC_KEY=" + repr(public_pem))
    print("\n" + "=" * 80)


if __name__ == "__main__":
    generate_jwt_keys()
