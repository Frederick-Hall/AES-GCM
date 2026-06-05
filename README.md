# AES-GCM algorithm



## Important notes
- This is not for public implementation, it should only be used as a learning tool.


## Use

This is a CLI tool where the file `__main__.py` should be run using python 3.10:

```bash
python __main__.py [--encrypt] [--decrypt] [--file] [--fileout]
```

You will then be prompted to enter an encryption key using the getpass format.

## Explanation of the algorithm

Advanced Encryption Standard (AES) is a cryptographically secure encryption algorithm used for modern internet traffic. 

## Requirements
- Python 3.10+
- Libraries in requirements.txt

Install dependancies with: 

```bash
pip install -r requirements.txt
```

## Project Structure

```
.
├── 128_hex_str.txt
├── README.md
├── requirements.txt
└── Scripts
    ├── __main__.py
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

Frederick Fall
