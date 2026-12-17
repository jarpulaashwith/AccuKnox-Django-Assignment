from django.test import SimpleTestCase, TransactionTestCase

from .proofs import demonstrate
from .rectangle import Rectangle


# TestCase wraps each test in a transaction, which would hide autocommit.
class SignalTests(TransactionTestCase):
    def test_receiver_finishes_before_return(self):
        self.assertEqual(demonstrate(False)["trace"], [
            "before save", "receiver started", "receiver finished", "save returned"
        ])

    def test_same_thread(self):
        result = demonstrate(False)
        self.assertEqual(result["caller"], result["receiver"])

    def test_atomic_rollback(self):
        result = demonstrate(True)
        self.assertEqual(result["before"], (1, 1))
        self.assertEqual(result["after"], (0, 0))

    def test_autocommit(self):
        result = demonstrate(False)
        self.assertEqual(result["before"], (1, 1))
        self.assertEqual(result["after"], (1, 1))


class RectangleTests(SimpleTestCase):
    def test_order_and_repeat_iteration(self):
        rectangle = Rectangle(10, 5)
        expected = [{"length": 10}, {"width": 5}]
        self.assertEqual(list(rectangle), expected)
        self.assertEqual(list(rectangle), expected)

    def test_requires_both_integers(self):
        for args in [(10,), ("10", 5), (10, 5.5), (True, 5)]:
            with self.subTest(args=args), self.assertRaises(TypeError):
                Rectangle(*args)
