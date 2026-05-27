import zlib

SECRET_KEY = "malware808"

SECRET_INT = zlib.crc32(SECRET_KEY.encode())

ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"


def encode_base62(num):
    if num == 0:
        return ALPHABET[0]

    arr = []

    while num:
        num, rem = divmod(num, 62)
        arr.append(ALPHABET[rem])

    return ''.join(reversed(arr))


def decode_base62(string):
    num = 0

    for char in string:
        num = num * 62 + ALPHABET.index(char)

    return num


def encrypt_user_id(user_id):
    encrypted = int(user_id) ^ SECRET_INT
    return encode_base62(encrypted)


def decrypt_user_id(token):
    encrypted = decode_base62(token)
    return encrypted ^ SECRET_INT