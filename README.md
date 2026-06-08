# AES-GCM algorithm

## Important note
> ⚠️ **This implementation is for educational purposes only. 
> Do not use for production encryption. 
> Use a vetted library such as `cryptography` instead.**

- This algorithm is written in python and all explanations will use python examples.
- DO NOT ever use the key.py file when encrypting, it is an example only.

## Requirements
- Python 3.10+
- Libraries in requirements.txt
    - numpy

Install dependencies with: 

```bash
pip install -r requirements.txt
```

## Use

This is a CLI tool where the file `__main__.py` should be run using python 3.10:

```
usage: __main__.py [-h] [-e | -d] -f <path> -o <path> [-k <path>]

AES-GCM encryption and decryption tool

options:
  -h, --help               show this help message and exit
  -e, --encrypt            encrypt the input file
  -d, --decrypt            decrypt the input file
  -f, --file   <path>      path to input file
  -o, --fileout <path>     path to output file
  -k, --key    <path>      path to key file (optional, generates if absent)
```

Command using example files:
```bash
# Encryption
python3 __main__.py -e -f Example.txt -o Encrypted.txt -k key.txt

# Decryption
python3 __main__.py -d -f Encrypted.txt -o Decrypted.txt -k key.txt
```

## Explanation of the algorithm

Advanced Encryption Standard (AES) is a cryptographically secure encryption algorithm used for modern internet traffic. The GCM variant of the algorithm is the most widely adopted authenticated encryption mode built on AES. It uses a block encryption using AES as the baseline of the algorithm with additional functions built around this core encryption to provide both confidentiality and authentication to transform the AES algorithm into a usable and useful method.

There are a number of different sections of the message which are all required for secure communication. A diagram is included below for clarity. The encryption key is sent separately, most likely using some combination of RSA and ECDH key exchange. Note: || is the symbol for append.

```
Sent message = [nonce (as plaintext) || AAD (as plaintext) || ciphertext (C) || tag]
```

### The GCM section

This algorithm consists of two parts: Encryption and Authentication. The encryption section uses AES as the algorithm with logistics around the encryption logic and the authentication section uses GHASH as the algorithm. Both these sections are equally important for secure communication to ensure the data is secure, and the data hasn't been tampered with or altered during the transmission process.

#### Encryption:

Before encryption can start, we must generate some important values from the key. These values are H, EK0 and nonce. H is used in the GHASH algorithm for authentication, $EK0$ is used to create the authentication tag from S (output of GHASH) and the nonce is used to generate the keystreams for encryption. In decryption, H and EK0 are generated exactly the same, but the nonce is always the first 12 bytes of the sent message (sent without any encryption).

H is created by encrypting a 16 bytes block of zeros with the key.
```Python
H = encrypt_block(b'\x00'*16, key)
```

The nonce is created by generating 12 bytes of (pseudo)random numbers.
```Python
nonce = secrets.token_bytes(12)
```

$EK0$ is created by encrypting the first counter block, the 4 byte counter of value 1 appended to the nonce.
```Python
counter_0 = nonce || 0x00000001
EK0 = encrypt_block(counter_0, key)
```

The main encryption works by encrypting a series of N $^{th}$ keystream blocks with the key and then XORing the encrypted block with the corresponding block of plaintext. The keystreams are a combination of a counter and a pre-generated nonce. It is worth noting that using a counter of 4 bytes limits the length of any key, nonce pair to ~68GB long. However, this is not a practical limit and the security limitations are explained under the security section. The counter starts from 2 as 1 is already used in generating $EK0$.

The plaintext is separated into 16 byte blocks (`P1`, `P2`, ... , `Pk`) and produces ciphertext in the same length blocks (`C1`, `C2`, ... , `Ck`). On the last block padding is not used, instead simply take the appropriate number of bits from keystream_k and XOR that with final `Pk` block. 

```Python
counter_n = nonce || N.to_bytes(4, byteorder='big')
# e.g. counter_2 = nonce || 0x00000002

keystream_n = encrypt_block(counter_n, key)

Cn = Pn XOR keystream_n
```

Decryption requires only AES encryption, never AES decryption, since CTR mode generates an identical keystream regardless of the encryption direction. This encryption is reversed by exactly the same process generating the keystreams, then they are XORed with the ciphertext instead of the plaintext making use of the reversible nature of the XOR function. However, this only happens after authentication has been performed and verified.

#### GHASH:

Additional Authentication Data (AAD) is additional data sent alongside the message and includes information like routing metadata, session information and context identifiers. This is input into the GHASH algorithm alongside the ciphertext (C) to ensure no tampering with the AAD or ciphertext.

GHASH works by feeding blocks of 128 bit data into a tag (S) using the constant update rule

$$
S_{n+1} = (S_n \ \oplus \ block) \otimes H
$$

where $\oplus$ is a XOR operation and $\otimes$ is a multiplication within $\mathbf{GF}(2^{128})$. This multiplication is implemented entirely using XOR and bit shifts, there is no conventional multiplication involved. H is the value created in the first step of the encryption stage from encrypting $0$ with the key. After all blocks have been processed into S, a length block is added which contains 8 bytes of the length of the AAD and 8 bytes of the length of C. This is to create a difference between trailing zeros and the zero padding used in the GHASH algorithm. This produces a 16 byte string (S) which is XORed with $EK0$ to create the authentication tag, appended to the end of the message. 

When the message is authenticated, the AAD and ciphertext (including length block) are input into GHASH and $EK0$ generated again from the key then XORed with the GHASH output. This generated string is compared to the received tag, if they are identical the message is valid and decryption can begin. If they are different, the message cannot be declared authentic and an error is produced. 


### The AES block encryption

#### Input:
- 128 bit block (bytes object)
- 128/192/256 bit key (bytes object)

#### Output:
- 128 bit encrypted output (bytes object)

#### Process:

- Step 1: Expand key into 11/13/15 keys based on the initial key length. AES-128, AES-192, AES-256 respectively ```key -> round_keys```

- Step 2: XOR addition (```round_keys[0]```)

- Step 3: Matrix substitution (substitute with ```s_box```)

- Step 4: Shift rows

- Step 5: Mix columns (not on last iteration)

- Step 6: XOR addition (```round_keys[n+1]```)

Repeat steps 3-6 (inclusive) until all keys have been used up, a different number of iterations depending on the input key size. On the last iteration do not perform the mix columns step as it has no practical use without the other permutation steps. Code is below for the implementation of this process. The class ```Matrix``` represents a class with all the arithmetic for each step contained internally.

```Python
matrix = Matrix(data)
round_keys = key_expansion(key)

matrix.xor_addition(round_keys[0])
    for ii in range(N):
        matrix.substitution()
        matrix.shift_rows()
        if not (ii+1 == N):
            matrix.mix_columns()
        matrix.xor_addition(round_keys[ii +1])
```

### Algorithmic security

The important security note with this algorithm is the necessity for the nonce to be unique for every message encrypted under the same key. If the nonce is reused under the same key, we get repeatable keystreams which is catastrophic for the security of the GCM algorithm.. The nonce is regenerated for every message, meaning that there are $2^{96}$ possible options for the nonce to take. Using the birthday bound we know that collisions are likely after $\sqrt{2^{96}} = 2^{48}$ messages. So, the key should be changed well within $2^{48}$ messages. This is the limit for key use, not the 68 GB mentioned earlier. 


## Project Structure

```
.
├── __main__.py
├── README.md
├── requirements.txt
└── Scripts
    ├── __init__.py
    ├── aes_block
    │   ├── __init__.py
    │   ├── aes_core.py
    │   ├── aes_key_schedule.py
    │   └── aes_state.py
    ├── core_decrypt.py
    ├── core_encrypt.py
    └── gcm_cli.py
```

## Project Colaborators

Frederick Hall

## TO DO:
- NIST test vectors + test directory in the project file.