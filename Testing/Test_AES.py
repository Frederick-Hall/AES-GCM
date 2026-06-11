import numpy as np
from pathlib import Path

from Scripts.aes_block.aes_core import encrypt_block

def parse_rsp(filepath: str) -> dict[str, list[dict]]:
    """
    Parse a NIST .rsp file into a dict of sections,
    each containing a list of test case dicts.

        'ENCRYPT': [
            {'COUNT': '0', 'KEY': '0000...', 'IV': '0147...', 
             'PLAINTEXT': '0', 'CIPHERTEXT': '0'},
            ...
        ],
    """
    sections  : dict[str, list[dict]] = {}
    current_section : str  = None
    current_case    : dict = {}

    with open(filepath, 'r') as f:
        for line in f:
            line = line.strip()

            if not line or line.startswith('#'):   # skip blanks and comments
                continue

            if line.startswith('[') and line.endswith(']'):
                current_section = line[1:-1]       # e.g. 'ENCRYPT'
                sections[current_section] = []
                current_case = {}
                continue

            if '=' in line:
                key, _, value = line.partition('=')
                key   = key.strip()
                value = value.strip()

                current_case[key] = value

                # COUNT is always first — start fresh case
                # save completed case when we see the next COUNT
                if key == 'COUNT' and len(current_case) > 1:
                    sections[current_section].append(current_case)
                    current_case = {'COUNT': value}

        # don't forget the last case in each section
        if current_section and current_case:
            sections[current_section].append(current_case)

    return sections["ENCRYPT"]

def test_file(filepath):
    data = parse_rsp(filepath)

    Pass = 0
    Fail = 0

    for datum in data:
        key = bytes.fromhex(datum["KEY"])
        P = bytes.fromhex(datum["PLAINTEXT"])
        C = bytes.fromhex(datum["CIPHERTEXT"])

        test = encrypt_block(P, key)

        if test == C:
            Pass += 1
        else:
            Fail +=1

    return Pass, Fail

def test_block_encryption():
    vectors_dir = Path(__file__).parent / 'KAT_AES'
    files_to_use = list(vectors_dir.glob('ECB*.rsp'))
    
    Pass = 0
    Fail = 0

    for filepath in files_to_use:
        passed, failed = test_file(filepath)
        Pass += passed
        Fail += failed

    tot = Pass + Fail
    print(f"\nPassed: {Pass}/{tot}\nFailed: {Fail}/{tot}\n")

test_block_encryption()