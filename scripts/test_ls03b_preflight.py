"""Offline compatibility preflight tests; no device/network access."""
import unittest
from ls03b_preflight import assess, parse_capabilities

MODEL = 'QN55LS03BAFXZA'
FW = 'T-PTMAKUC-1720.7'
CAP = 'platform_version:6.5\ncpu_arch:armv7\narchitecture:32\nsecure_protocol:enabled\n'

class PreflightTests(unittest.TestCase):
    def test_reported_revision(self):
        result = assess(MODEL, FW, CAP)
        self.assertEqual(result['status'], 'reported_revision')
        self.assertFalse(result['native_home_supported'])

    def test_other_revision_requires_review(self):
        self.assertEqual(assess(MODEL, 'T-PTMAKUC-9999.9', CAP)['status'], 'review_required')

    def test_wrong_target(self):
        for model, cap in [('QA55LS03BAKXXV', CAP), (MODEL, CAP.replace('6.5', '9.0')),
                           (MODEL, CAP.replace('armv7', 'aarch64')), (MODEL, CAP.replace('32', '64'))]:
            with self.subTest(model=model, cap=cap):
                self.assertEqual(assess(model, FW, cap)['status'], 'blocked')

    def test_missing_and_conflicting_values(self):
        for cap in ['', 'platform_version:6.5\ncpu_arch:armv7',
                    CAP + 'platform_version:9.0\n', CAP + 'architecture:64\n']:
            with self.subTest(cap=cap):
                with self.assertRaises(ValueError):
                    assess(MODEL, FW, cap)

    def test_core_abi_alias(self):
        self.assertEqual(assess(MODEL, FW, CAP.replace('architecture:32', 'core_abi:arm_32'))['status'], 'reported_revision')
        with self.assertRaises(ValueError):
            assess(MODEL, FW, CAP + 'core_abi:arm_64\n')

    def test_private_fields_not_returned(self):
        result = assess(MODEL, FW, CAP + 'duid:private-value\n')
        self.assertNotIn('private-value', str(result))
        self.assertNotIn('duid', parse_capabilities(CAP + 'duid:private-value\n'))

    def test_missing_firmware(self):
        for fw in ['', 'Unknown', '1720.7']:
            self.assertEqual(assess(MODEL, fw, CAP)['status'], 'review_required')

if __name__ == '__main__':
    unittest.main()
