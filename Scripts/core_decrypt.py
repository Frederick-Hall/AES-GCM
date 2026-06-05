import numpy as np

from aes_block.aes_core import decrypt_block, encrypt_block

class AuthenticationError(Exception):
    pass

def init_generation(P:bytes, key:bytes):
    nonce = P[:12]

    H = encrypt_block(0x00.to_bytes(16, byteorder='big'), key)

    counter_0 = nonce + 0x01.to_bytes(4, byteorder='big')
    EK0 = encrypt_block(counter_0, key)

    return nonce, H, EK0

def to_blocks(x:bytes, length:int = 16):
    out = []
    if len(x) == 0:
        return []
    
    for ii in range(0, len(x), length):
        block = x[ii: ii+length]
        if len(block) < length:
            diff = length - len(block)
            block += b'\x00'*diff
        out.append(int.from_bytes(block, byteorder='big'))

    return out

def gf_mul(X:int, H:int):
    R = 0xE1000000000000000000000000000000
    result = 0
    for _ in range(128):
        # if MSB of X is 1, XOR current H into result
        if X & 0x80000000000000000000000000000000:
            result ^= H
        # shift X left by 1 to move to next bit
        X <<= 1
        # if LSB of H is 1, shift right and reduce
        if H & 1:
            H = (H >> 1) ^ R
        else:
            H >>= 1
    return result

def decrypt_main(C:bytes, key:bytes):
    nonce, H, EK0 = init_generation(C, key)
    H = int.from_bytes(H, byteorder='big')

    tag = C[-16:]
    aad_and_c = C[12:-16]

    S = 0
    for block in to_blocks(aad_and_c):
        S = gf_mul(S^block, H)

    if not S == tag:
        raise AuthenticationError("Error: Invalid authentication - Cannot verify message validity")

    C = aad_and_c[16:] #assuming constant AAD of 16 bytes

    P = b''
    for ii in range(0, len(C), 16):
        block = nonce + ii.to_bytes(4, byteorder='big')
        enc_block = encrypt_block(block, key)

        Cn = C[ii : ii+16]

        Pn = int.from_bytes(enc_block, byteorder="big") ^ int.from_bytes(Cn, byteorder="big")
        P += Pn.to_bytes(len(Cn), byteorder='big')
        
    return P
