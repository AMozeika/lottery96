"""Read the public interface and constraint counts directly from Circom R1CS v1."""
import argparse
import struct
from pathlib import Path


def counts(path):
    with path.open('rb') as stream:
        magic, version, sections = struct.unpack('<4sII', stream.read(12))
        if (magic, version) != (b'r1cs', 1):
            raise ValueError(f'Unsupported R1CS in {path}')
        for _ in range(sections):
            kind, length = struct.unpack('<IQ', stream.read(12))
            if kind != 1:
                stream.seek(length, 1)
                continue
            field_size, = struct.unpack('<I', stream.read(4))
            stream.seek(field_size, 1)
            _, outputs, inputs, _, _, constraints = struct.unpack('<IIIIQI', stream.read(28))
            return inputs, outputs, constraints
    raise ValueError(f'Missing header in {path}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('generalized', type=Path)
    args = parser.parse_args()
    print('circuit,public_inputs,public_outputs,baseline,generalized,delta,percent')
    for name in ('c8', 'pol_c8'):
        a, b = [counts(folder / (name + '.r1cs'))
                for folder in (args.baseline, args.generalized)]
        if a[:2] != b[:2]:
            raise ValueError(f'Changed public interface for {name}')
        print(name, *a, b[2], b[2]-a[2], f'{100*(b[2]-a[2])/a[2]:.5f}', sep=',')
