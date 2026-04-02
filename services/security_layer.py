"""
Security Layer - Quantum-Safe Simulation
Simulates quantum-resistant security using:
- AES-256 encryption (via pycryptodome) to protect call logs
- SHA-3 hashing (hashlib) for tamper-proof log integrity

Note: True quantum-safe encryption would use algorithms like CRYSTALS-Kyber
or CRYSTALS-Dilithium (NIST PQC standards). AES-256 is used here as a
practical approximation, as it has strong quantum resistance properties.
"""

import json
import hashlib
import base64
import os
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad


# --- AES Encryption Key (256-bit = 32 bytes) ---
# In production: store this in environment variables or a key vault!
AES_KEY = os.environ.get("AES_SECRET_KEY", "quantum_shield_32byte_key_______").encode("utf-8")[:32]

# AES block size (always 16 bytes for AES)
BLOCK_SIZE = 16


def encrypt_data(plaintext: str) -> dict:
    """
    Encrypt a string using AES-256 in CBC mode.

    AES-256 has 2^256 possible keys, making it resistant even to
    quantum computing attacks (Grover's algorithm only halves effective key length).

    Args:
        plaintext: The string to encrypt

    Returns:
        Dictionary with 'iv' and 'ciphertext' as base64 strings
    """
    # Generate a random 16-byte initialization vector (IV)
    # IV ensures same plaintext → different ciphertext each time
    iv = os.urandom(BLOCK_SIZE)

    # Create AES cipher object
    cipher = AES.new(AES_KEY, AES.MODE_CBC, iv)

    # Pad plaintext to be a multiple of BLOCK_SIZE
    padded = pad(plaintext.encode("utf-8"), BLOCK_SIZE)

    # Encrypt
    ciphertext = cipher.encrypt(padded)

    return {
        "iv": base64.b64encode(iv).decode("utf-8"),
        "ciphertext": base64.b64encode(ciphertext).decode("utf-8")
    }


def hash_sha3(data: str) -> str:
    """
    Hash data using SHA-3 (Keccak-256).

    SHA-3 is NIST-standardized and has better quantum resistance
    than SHA-2. Used here to create a tamper-proof fingerprint of the log.

    Args:
        data: String to hash

    Returns:
        Hexadecimal hash string
    """
    return hashlib.sha3_256(data.encode("utf-8")).hexdigest()


def encrypt_and_hash_log(log_data: dict) -> dict:
    """
    Encrypt and hash a call analysis log entry.

    Steps:
    1. Serialize log to JSON string
    2. Encrypt with AES-256
    3. Hash the original data with SHA-3 for integrity verification

    Args:
        log_data: Dictionary containing call analysis results

    Returns:
        Dictionary with encrypted payload and SHA-3 hash
    """
    # Convert dict to JSON string
    log_json = json.dumps(log_data, sort_keys=True)

    # Encrypt the log
    encrypted = encrypt_data(log_json)

    # Hash the original for integrity verification
    integrity_hash = hash_sha3(log_json)

    return {
        "encrypted_payload": encrypted,
        "sha3_integrity_hash": integrity_hash
    }
