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
import getpass
from .core_encrypt import encrypt_main
from .core_decrypt import decrypt_main
    
def build_parser():
    parser = argparse.ArgumentParser()
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--encrypt", action="store_true", help="Encrypt the input")
    group.add_argument("--decrypt", action="store_true", help="Decrypt the input")
    parser.add_argument("--file", type=str, required=True, help="Filename for input (and output file if no output is given)")
    parser.add_argument("--fileout", type=str, default=None, required=False, help="Filename for utput file")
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
    # Key logic
    key = getpass.getpass("Enter your key: ")
    check_key_validity(key)

    # CLI arguements
    parser = build_parser()
    args = parser.parse_args()

    if not any([".txt", ".md"] in args.file):
        raise TypeError("Error: Invalid file type. Choose from: .txt, .md")
    
    with open(args.file,  "rb") as f:
        inpt = f.read()

    # AAD
    AAD = create_aad()

    if args.encrypt:
        output = encrypt_main(inpt, key, AAD)
    elif args.decrypt:
        output = decrypt_main(inpt, key)


    fileout = args.file if args.fileout == None else args.fileout
    with open(fileout, "wb") as f:
        f.write(output)

def main2():
    #TESTING
    key = 0xc1fb9117bb973fb9559244d624430b97.to_bytes(16, byteorder="big")
    inpt = 0xc1fb9117bb973fb9559244d624430b97c1fb9117bb973fb9559244d624430b97c1fb9117bb973fb9559244d624430b97.to_bytes(48, byteorder="big")
    encrypted = b'eD\xccs\xc7.\x83:\xc9T\x8f\xc7\x00\x01\x00\x00\x00\x01\x00\x00\x00\x02j"\xb9R\x00\x0068~\x0c\xcbf\xb3F\xb6<\xcc\xe2\x1c,\xc6,#}\xe8x!\xdd\x93\xa1\xce\x9e\xe4]\x1b\x93\xabm\xe8^\xd7\xe7\x1b\x90q\xa9\xb0\xfc\'\xf2\x7f\xfb9z\xaf\xe6\xa1\xab\xa21\xfe\xf49I\xda\xa4\x9e#Y\xf8'
    # AAD
    AAD = create_aad()

    encrypt = False

    if encrypt:
        output = encrypt_main(inpt, key, AAD)
    else:
        output = decrypt_main(encrypted, key)

    print(output)

#main2()
