from .aes_block.aes_core import encrypt_block

def init_generation(nonce:bytes, key:bytes):
    H = encrypt_block(0x00.to_bytes(16, byteorder='big'), key)

    counter_0 = nonce + 0x01.to_bytes(4, byteorder='big')
    EK0 = int.from_bytes(encrypt_block(counter_0, key))
    return H, EK0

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

def decrypt_main(message:bytes, key:bytes):
    nonce = message[:12]
    AAD = message[12:28]
    tag = message[-16:]
    C = message[28:-16]

    AAD_and_C = message[12:-16]

    H, EK0 = init_generation(nonce, key)
    H = int.from_bytes(H, byteorder='big')

    S = 0
    for block in to_blocks(AAD_and_C):
        S = gf_mul(S^block, H)
    length_block = (8*len(AAD)).to_bytes(8, byteorder='big') + (8*len(C)).to_bytes(8, byteorder='big')
    S ^= int.from_bytes(length_block, byteorder='big')
    S = gf_mul(S, H)
    tag = (S^EK0).to_bytes(16, byteorder="big")

    try:
        if S != tag:
            raise ValueError("Error: Invalid authentication - Cannot verify message validity")

        P = b''
        for ii in range(0, len(C), 16):
            n = (ii // 16) + 2
            block = nonce + n.to_bytes(4, byteorder='big')
            enc_block = encrypt_block(block, key)

            Cn = C[ii : ii+16]

            Pn = int.from_bytes(enc_block, byteorder="big") ^ int.from_bytes(Cn, byteorder="big")
            P += Pn.to_bytes(len(Cn), byteorder='big')

    except Exception as e:
        print(e)
