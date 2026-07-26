import secrets
from .aes_block.aes_core import encrypt_block

def init_generation(key, nonce):
    if nonce == None:
        nonce = secrets.token_bytes(12)

    H = encrypt_block(0x00.to_bytes(16, byteorder='big'), key)

    counter_0 = nonce + 0x01.to_bytes(4, byteorder='big')
    EK0 = int.from_bytes(encrypt_block(counter_0, key))

    return nonce, H, EK0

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

def padding(x:bytes, length:int = 16):
    x_len = len(x)
    if x_len == length:
        return int.from_bytes(x, byteorder='big')
    elif x_len < length:
        diff = length-x_len
        return int.from_bytes(x + b'\x00'*diff, byteorder='big')
    else:
        raise ValueError("ValueError: ADD Block is too long")
    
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

def encrypt_main(P:bytes, key:bytes, AAD:bytes = b'', nonce = None) -> bytes:
    if len(AAD) != 16:
        faliure = True
    
    nonce, H, EK0 = init_generation(key, nonce)
    H = int.from_bytes(H, byteorder='big')

    S = 0
    for block in to_blocks(AAD):
        S = gf_mul(S^block, H)

    C = b''
    for ii in range(0, len(P), 16):
        #Encryption step
        n = (ii // 16) + 2
        block = nonce + n.to_bytes(4, byteorder='big')
        enc_block = encrypt_block(block, key)
        Pn = P[ii : ii+16]

        #lenth check
        if not len(Pn) == len(enc_block):
            enc_block = enc_block[:len(Pn)]

        #XOR with plaintext
        Cn = int.from_bytes(Pn, byteorder="big") ^ int.from_bytes(enc_block, byteorder="big")
        Cn_bytes = Cn.to_bytes(len(Pn), byteorder='big')

        #verification step
        S ^= padding(Cn_bytes)
        S = gf_mul(S, H)

        C += Cn_bytes
    
    #including length block in verification
    length_block = (8*len(AAD)).to_bytes(8, byteorder='big') + (8*len(C)).to_bytes(8, byteorder='big')
    S ^= int.from_bytes(length_block, byteorder='big')
    S = gf_mul(S, H)
    tag = (S^EK0).to_bytes(16, byteorder="big")

    if faliure:
        return "FAIL"
    return nonce + AAD + C + tag
 