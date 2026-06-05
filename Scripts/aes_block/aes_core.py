import numpy as np
from .aes_key_schedule import key_expansion
from .aes_state import Matrix

def encrypt_block(data, key):
    round_keys = key_expansion(key)
    matrix = Matrix(data)

    matrix.xor_addition(round_keys[0])
    for ii in range(10):
        matrix.substitution()
        matrix.shift_rows()
        if not (ii == 9):
            matrix.mix_columns()
        matrix.xor_addition(round_keys[ii +1])

    return matrix.matrix.flatten("F").tobytes()


def decrypt_block(data, key):
    round_keys = key_expansion(key)
    matrix = Matrix(data)

    for ii in range(10):
        matrix.xor_addition(round_keys[-(ii+1)])
        if not (ii == 0):
            matrix.inverse_mix_columns()
        matrix.inverse_shift_rows()
        matrix.inverse_substitution()
    
    matrix.xor_addition(round_keys[0])

    return matrix.matrix.flatten("F").tobytes()