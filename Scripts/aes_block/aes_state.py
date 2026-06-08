from .aes_key_schedule import s_box
import numpy as np

class Matrix():
    def __init__(self, NC):
        self.matrix = np.frombuffer(NC, dtype=np.uint8).reshape(4, 4, order="F").copy()

    def xor_addition(self, key_segment):
        self.matrix ^= key_segment

    def substitution(self):
        self.matrix[:] = s_box[self.matrix]

    def shift_rows(self):
        self.matrix[1] = np.roll(self.matrix[1], -1)
        self.matrix[2] = np.roll(self.matrix[2], -2)
        self.matrix[3] = np.roll(self.matrix[3], 1)

    def mix_columns(self):
        r0 = self.matrix[0].copy()
        r1 = self.matrix[1].copy()
        r2 = self.matrix[2].copy()
        r3 = self.matrix[3].copy()

        r0_mul_2 = gf_mul_2(r0)
        r1_mul_2 = gf_mul_2(r1)
        r2_mul_2 = gf_mul_2(r2)
        r3_mul_2 = gf_mul_2(r3)

        self.matrix[0] = (r0_mul_2 ^ r1_mul_2 ^ r1 ^ r2 ^ r3) & 0xff
        self.matrix[1] = (r0 ^ r1_mul_2 ^ r2_mul_2 ^ r2 ^ r3) & 0xff
        self.matrix[2] = (r0 ^ r1 ^ r2_mul_2 ^ r3_mul_2 ^ r3) & 0xff
        self.matrix[3] = (r0_mul_2 ^ r0 ^ r1 ^ r2 ^ r3_mul_2) & 0xff

def gf_mul_2(row):
    new_row = (row << 1) & 0xff
    mask = (row & 0x80) != 0
    new_row[mask] ^= 0x1b
    return new_row