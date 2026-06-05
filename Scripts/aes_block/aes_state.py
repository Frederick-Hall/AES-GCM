from .aes_key_schedule import s_box, inv_s_box
import numpy as np

class Matrix():
    def __init__(self, NC):
        self.matrix = np.frombuffer(NC, dtype=np.uint8).reshape(4, 4, order="F").copy()

    def xor_addition(self, key_segment):
        self.matrix ^= key_segment

    def substitution(self):
        self.matrix[:] = s_box[self.matrix]

    def inverse_substitution(self):
        self.matrix[:] = inv_s_box[self.matrix]
    
    def shift_rows(self):
        self.matrix[1] = np.roll(self.matrix[1], -1)
        self.matrix[2] = np.roll(self.matrix[2], -2)
        self.matrix[3] = np.roll(self.matrix[3], 1)
    
    def inverse_shift_rows(self):
        self.matrix[1] = np.roll(self.matrix[1], 1)
        self.matrix[2] = np.roll(self.matrix[2], 2)
        self.matrix[3] = np.roll(self.matrix[3], -1)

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

    def inverse_mix_columns(self):
        r0 = self.matrix[0].copy()
        r1 = self.matrix[1].copy()
        r2 = self.matrix[2].copy()
        r3 = self.matrix[3].copy()

        r0_mul_2 = gf_mul_2(r0); r0_mul_4 = gf_mul_2(r0_mul_2); r0_mul_8 = gf_mul_2(r0_mul_4)
        r1_mul_2 = gf_mul_2(r1); r1_mul_4 = gf_mul_2(r1_mul_2); r1_mul_8 = gf_mul_2(r1_mul_4)
        r2_mul_2 = gf_mul_2(r2); r2_mul_4 = gf_mul_2(r2_mul_2); r2_mul_8 = gf_mul_2(r2_mul_4)
        r3_mul_2 = gf_mul_2(r3); r3_mul_4 = gf_mul_2(r3_mul_2); r3_mul_8 = gf_mul_2(r3_mul_4)

        r0_mul_9 = r0_mul_8 ^ r0
        r0_mul_11 = r0_mul_8 ^ r0_mul_2 ^ r0
        r0_mul_13 = r0_mul_8 ^ r0_mul_4 ^ r0
        r0_mul_14 = r0_mul_8 ^ r0_mul_4 ^ r0_mul_2

        r1_mul_9 = r1_mul_8 ^ r1
        r1_mul_11 = r1_mul_8 ^ r1_mul_2 ^ r1
        r1_mul_13 = r1_mul_8 ^ r1_mul_4 ^ r1
        r1_mul_14 = r1_mul_8 ^ r1_mul_4 ^ r1_mul_2

        r2_mul_9 = r2_mul_8 ^ r2
        r2_mul_11 = r2_mul_8 ^ r2_mul_2 ^ r2
        r2_mul_13 = r2_mul_8 ^ r2_mul_4 ^ r2
        r2_mul_14 = r2_mul_8 ^ r2_mul_4 ^ r2_mul_2

        r3_mul_9 = r3_mul_8 ^ r3
        r3_mul_11 = r3_mul_8 ^ r3_mul_2 ^ r3
        r3_mul_13 = r3_mul_8 ^ r3_mul_4 ^ r3
        r3_mul_14 = r3_mul_8 ^ r3_mul_4 ^ r3_mul_2

        self.matrix[0] = (r0_mul_14 ^ r1_mul_11 ^ r2_mul_13 ^ r3_mul_9) & 0xff
        self.matrix[1] = (r0_mul_9 ^ r1_mul_14 ^ r2_mul_11 ^ r3_mul_13) & 0xff
        self.matrix[2] = (r0_mul_13 ^ r1_mul_9 ^ r2_mul_14 ^ r3_mul_11) & 0xff
        self.matrix[3] = (r0_mul_11 ^ r1_mul_13 ^ r2_mul_9 ^ r3_mul_14) & 0xff

def gf_mul_2(row):
    new_row = (row << 1) & 0xff
    mask = (row & 0x80) != 0
    new_row[mask] ^= 0x1b
    return new_row