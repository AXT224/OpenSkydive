import unittest

from openskydive.policy import Risk, assess_action


class SafetyTests(unittest.TestCase):

    def test_safe_action(self):
        self.assertEqual(
            assess_action("read_screen"),
            Risk.SAFE
        )

    def test_sensitive_action_requires_approval(self):
        self.assertEqual(
            assess_action("delete_file"),
            Risk.APPROVAL_REQUIRED
        )

    def test_blocked_action(self):
        self.assertEqual(
            assess_action("steal_credentials"),
            Risk.BLOCKED
        )


if __name__ == "__main__":
    unittest.main()
