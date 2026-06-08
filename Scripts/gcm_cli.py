"""
To get the data and key from the user for processing.
-Get data and key
-Store as bytes
-

Accepted files:
ADV: [".txt", ".rtf", ".md", ".html", ".json", ".xml"]
BASIC: [".txt", ".md"]

"""
import argparse
import time
import struct
import secrets
from .core_encrypt import encrypt_main
from .core_decrypt import decrypt_main
    

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog        = "aes-gcm",
        description = "AES-GCM authenticated encryption and decryption tool"
    )

    # mutually exclusive group — one of these is required
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("-e", "--encrypt", action="store_true", help="encrypt the input file")
    mode.add_argument("-d", "--decrypt", action="store_true", help="decrypt the input file")

    parser.add_argument("-f", "--file",    required=True,  metavar="<path>", help="path to input file")
    parser.add_argument("-o", "--fileout", required=True,  metavar="<path>", help="path to output file")
    parser.add_argument("-k", "--key", default=None, required=False, metavar="<path>", help="path to key file (generates new key if omitted)")
    return parser


def create_aad(sender_id: int = 1, receiver_id: int = 2, version: int = 1) -> bytes:
    """
    16-byte AAD layout:
    [0:2]  - version      (2 bytes)
    [2:6]  - sender_id    (4 bytes)
    [6:10] - receiver_id  (4 bytes)
    [10:14]- timestamp    (4 bytes, unix time truncated to 32 bits)
    [14:16]- reserved     (2 bytes, zero-padded)
    """
    return struct.pack('>HIII H',
        version,
        sender_id,
        receiver_id,
        int(time.time()) & 0xFFFFFFFF,
        0
    )

def check_key_validity(key):
    pass

def main():
    # CLI arguements
    parser = build_parser()
    args = parser.parse_args()

    '''if not any([".txt", ".md"] in args.file):
        raise TypeError("Error: Invalid file type. Choose from: .txt, .md")
    '''
    with open(args.file, "rb") as f:
        inpt = f.read()

    if args.key == None:
        key = secrets.token_bytes(32)
        with open("Key_used.txt", "wb") as f:
            f.write(key)
    else:
        with open(args.key, "rb") as f:
            key = f.read()

    # AAD
    AAD = create_aad()

    if args.encrypt:
        output = encrypt_main(inpt, key, AAD)
    elif args.decrypt:
        output = decrypt_main(inpt, key)

    with open(args.fileout, "wb") as f:
        f.write(output)
