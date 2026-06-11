from .aes_key_schedule import key_expansion
from .aes_state import Matrix

num_iterations = {
    16:10,
    24:12,
    32:14
}

def encrypt_block(data, key):
    iters = num_iterations[len(key)]
    round_keys = key_expansion(key)
    matrix = Matrix(data)

    matrix.xor_addition(round_keys[0])
    for ii in range(iters):
        matrix.substitution()
        matrix.shift_rows()
        if not (ii == iters-1):
            matrix.mix_columns()
        matrix.xor_addition(round_keys[ii +1])

    return matrix.matrix.flatten("F").tobytes()
