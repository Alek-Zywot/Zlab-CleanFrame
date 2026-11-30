"""Compare owner-captured device facts with the reported LS03B configuration.

Offline only: no SDB, shell, network, signing or installation operations.
A matching report is not a hardware test or native Home authorization.
"""
import argparse
import json
from pathlib import Path

MODEL = 'QN55LS03BAFXZA'
REPORTED_FIRMWARE = 'T-PTMAKUC-1720.7'
FIELDS = {'platform_version', 'cpu_arch', 'architecture', 'core_abi'}

def parse_capabilities(source):
    values = {}
    for line in source.splitlines():
        key, sep, value = line.partition(':')
        key = key.strip()
        if not sep or key not in FIELDS:
            continue
        value = value.strip()
        if not value or (key in values and values[key] != value):
            raise ValueError('Missing or conflicting capability: ' + key)
        values[key] = value
    for key in ('platform_version', 'cpu_arch'):
        if key not in values:
            raise ValueError('Missing capability: ' + key)
    architecture = values.get('architecture')
    abi = values.get('core_abi')
    if abi is not None:
        if abi not in ('arm_32', 'arm_64'):
            raise ValueError('Unrecognized core_abi')
        bits = abi.split('_')[1]
        if architecture is not None and architecture != bits:
            raise ValueError('Conflicting architecture and core_abi')
        architecture = bits
    if architecture not in ('32', '64'):
        raise ValueError('Missing or unrecognized architecture')
    return {'platform_version': values['platform_version'],
            'cpu_arch': values['cpu_arch'], 'architecture': architecture}

def assess(model, firmware, source):
    values = parse_capabilities(source)
    if model.strip() != MODEL or values != {'platform_version': '6.5',
                                              'cpu_arch': 'armv7', 'architecture': '32'}:
        status = 'blocked'
    elif firmware.strip() == REPORTED_FIRMWARE:
        status = 'reported_revision'
    else:
        status = 'review_required'
    return {'status': status, 'capabilities': values,
            'native_home_supported': False,
            'scope': 'Standalone launcher compatibility evidence only; no device test.'}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--model', required=True)
    parser.add_argument('--firmware', required=True)
    parser.add_argument('--capabilities', required=True, type=Path,
                        help='Local text file of previously captured SDB capability output')
    args = parser.parse_args()
    try:
        result = assess(args.model, args.firmware, args.capabilities.read_text())
    except (OSError, UnicodeError, ValueError) as error:
        parser.exit(2, 'Preflight failed: ' + (str(error) if isinstance(error, ValueError) and not isinstance(error, UnicodeError) else 'cannot read capabilities') + '\n')
    print(json.dumps(result, indent=2))
    return {'reported_revision': 0, 'review_required': 1, 'blocked': 2}[result['status']]

if __name__ == '__main__':
    raise SystemExit(main())
