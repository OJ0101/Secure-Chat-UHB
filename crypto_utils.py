"""
crypto_utils.py — High-level wrapper over the custom AES implementation.
NO external cryptographic libraries used (no hashlib, no cryptography).
Pure custom code based entirely on aes_algorithm.py.
"""
from aes_algorithm import (
    split_blocks,
    bytes_to_state_columnwise,
    state_to_bytes_columnwise,
    encrypt_block,
    decrypt_block,
    pad_zero,
    text_to_bytes,
)
# -----------------------hashlib اﺷﺘﻘﺎق اﻟﻤﻔﺘﺎح ﺑﺪون 
#:)(aes_algorithm.prepare_key
# ------------------------------------------------------------------
def derive_key(password: str) -> bytes:
    if isinstance(password, str):
        password_bytes = text_to_bytes(password)
    else:
        password_bytes = list(password)
    

    if len(password_bytes) < 16:
        password_bytes = pad_zero(password_bytes, 16)
    return bytes(password_bytes[:16])
# ------------------------------------------------------------------state 4x4 ﺗﺤﻮﯾﻞ اﻟﻤﻔﺘﺎح ﺑﺎﯾﺘﺎت إﻟﻰ ﻣﺼﻔﻮﻓﺔ 
#
# ------------------------------------------------------------------
def _prepare_key_state(key_bytes: bytes):
    return bytes_to_state_columnwise(list(key_bytes))
# ------------------------------------------------------------------
# PKCS7 Padding (0 ﺿﺮوري ﻟﻠﻤﻠﻔﺎت اﻟﺜﻨﺎﺋﯿﺔ اﻟﻠﻲ ﺗﻨﺘﮭﻲ ﺑـx00)
# ------------------------------------------------------------------
def _pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:
    pad_len = block_size - (len(data) % block_size)
    return data + bytes([pad_len] * pad_len)
def _pkcs7_unpad(data: bytes) -> bytes:
    if not data:
        return data
    pad_len = data[-1]
    if pad_len < 1 or pad_len > 16:
        raise ValueError("Invalid PKCS7 padding")
    return data[:-pad_len]
# ------------------------------------------------------------------ﺗﺸﻔﯿﺮ اﻟﺒﯿﺎﻧﺎت )ﻧﺼﻮص أو ﺑﺎﯾﺘﺎت( 
#
# ------------------------------------------------------------------
def encrypt_data(key: bytes, data) -> bytes:
    if isinstance(data, str):
        data = data.encode("utf-8")
    padded = _pkcs7_pad(data, 16)
    key_state = _prepare_key_state(key)
    result = bytearray()
    for block in split_blocks(list(padded), 16):
        cipher_state = encrypt_block(block, key_state)
        result.extend(state_to_bytes_columnwise(cipher_state))
    return bytes(result)
# ------------------------------------------------------------------ﻓﻚ اﻟﺘﺸﻔﯿﺮ 
#
# ------------------------------------------------------------------
def decrypt_data(key: bytes, data: bytes) -> bytes:
    key_state = _prepare_key_state(key)
    plain = bytearray()
    for block in split_blocks(list(data), 16):
        plain_state = decrypt_block(bytes_to_state_columnwise(block), key_state)
        plain.extend(state_to_bytes_columnwise(plain_state))
    return _pkcs7_unpad(bytes(plain))
# ------------------------------------------------------------------
# Aliases (ﺗﺸﻔﯿﺮ ﻣﻠﻔﺎت) ﻟﻠﺤﻔﺎظ ﻋﻠﻰ ﻧﻔﺲ اﻟﻮاﺟﮭﺔ
# ------------------------------------------------------------------
def encrypt_file(key: bytes, data: bytes) -> bytes:
    return encrypt_data(key, data)
def decrypt_file(key: bytes, data: bytes) -> bytes:
    return decrypt_data(key, data)