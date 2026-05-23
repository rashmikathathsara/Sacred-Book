import os
from Crypto.Random import get_random_bytes
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad, unpad

CHUNK_SIZE = 4096  # bytes per encrypted unit


def _derive_key(password: str, salt: bytes) -> bytes:
    return PBKDF2(password, salt, dkLen=32)


def encrypt_to_bytes(text: str, password: str) -> bytes:
    """
    Returns a fully serialized encrypted payload suitable for direct DB storage.
    Format:
        [16-byte salt]
        repeat {
            2-byte iv_len
            iv
            4-byte cipher_len
            cipher_chunk
        }
    """

    raw = text.encode()
    salt = get_random_bytes(16)
    key = _derive_key(password, salt)

    buffer = bytearray()
    buffer.extend(salt)

    offset = 0

    while offset < len(raw):
        chunk = raw[offset:offset + CHUNK_SIZE]
        offset += CHUNK_SIZE

        cipher = AES.new(key, AES.MODE_CBC)
        iv = cipher.iv
        encrypted = cipher.encrypt(pad(chunk, AES.block_size))

        buffer.extend(len(iv).to_bytes(2, "big"))
        buffer.extend(iv)

        buffer.extend(len(encrypted).to_bytes(4, "big"))
        buffer.extend(encrypted)

    return bytes(buffer)


def decrypt_from_bytes(blob: bytes, password: str) -> str:
    """
    Reverses `encrypt_to_bytes`. Suitable for DB retrieval.
    """

    pos = 0
    salt = blob[pos:pos + 16]
    pos += 16

    key = _derive_key(password, salt)
    #key = _derive_key(password.encode('utf-8'), salt)
    out = bytearray()

    while pos < len(blob):
        iv_len = int.from_bytes(blob[pos:pos + 2], "big")
        pos += 2

        iv = blob[pos:pos + iv_len]
        pos += iv_len

        cipher_len = int.from_bytes(blob[pos:pos + 4], "big")
        pos += 4

        encrypted_chunk = blob[pos:pos + cipher_len]
        pos += cipher_len

        cipher = AES.new(key, AES.MODE_CBC, iv=iv)
        decrypted = unpad(cipher.decrypt(encrypted_chunk), AES.block_size)

        out.extend(decrypted)

    return out.decode()



def encrypt_to_bytes_img(data: bytes, password: str) -> bytes:
    """
    Encrypts binary data (images, files, etc.)
    Returns a serialized encrypted blob.
    """

    salt = get_random_bytes(16)
    key = _derive_key(password, salt)

    buffer = bytearray()
    buffer.extend(salt)

    offset = 0

    while offset < len(data):
        chunk = data[offset:offset + CHUNK_SIZE]
        offset += CHUNK_SIZE

        cipher = AES.new(key, AES.MODE_CBC)
        iv = cipher.iv
        encrypted = cipher.encrypt(pad(chunk, AES.block_size))

        buffer.extend(len(iv).to_bytes(2, "big"))
        buffer.extend(iv)

        buffer.extend(len(encrypted).to_bytes(4, "big"))
        buffer.extend(encrypted)

    return bytes(buffer)


def decrypt_from_bytes_img(blob: bytes, password: str) -> bytes:
    """
    Decrypts binary data.
    """

    pos = 0
    salt = blob[pos:pos + 16]
    pos += 16

    key = _derive_key(password, salt)
    out = bytearray()

    while pos < len(blob):
        iv_len = int.from_bytes(blob[pos:pos + 2], "big")
        pos += 2

        iv = blob[pos:pos + iv_len]
        pos += iv_len

        cipher_len = int.from_bytes(blob[pos:pos + 4], "big")
        pos += 4

        encrypted_chunk = blob[pos:pos + cipher_len]
        pos += cipher_len

        cipher = AES.new(key, AES.MODE_CBC, iv=iv)
        decrypted = unpad(cipher.decrypt(encrypted_chunk), AES.block_size)

        out.extend(decrypted)

    return bytes(out)
