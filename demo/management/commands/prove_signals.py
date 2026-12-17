from django.core.management.base import BaseCommand, CommandError

from demo.proofs import demonstrate
from demo.rectangle import Rectangle


class Command(BaseCommand):
    help = "Show signal order, thread IDs, transaction behavior and iteration."

    def handle(self, *args, **options):
        normal = demonstrate(atomic=False)
        wrapped = demonstrate(atomic=True)
        write = self.stdout.write
        write("Q1: " + " -> ".join(normal["trace"]))
        write(f"Q2: caller={normal['caller']}, receiver={normal['receiver']}")
        write("Q3: (Entry rows, Audit rows) before and after the deliberate error")
        for label, result in [("Autocommit", normal), ("Atomic", wrapped)]:
            write(f"  {label}: {result['before']} -> {result['after']}")
            if (result["trace"] != ["before save", "receiver started",
                                    "receiver finished", "save returned"]
                    or result["caller"] != result["receiver"]
                    or result["before"] != (1, 1)):
                raise CommandError("Unexpected receiver behavior")
        if normal["after"] != (1, 1) or wrapped["after"] != (0, 0):
            raise CommandError("Unexpected rollback behavior")

        write("Rectangle(10, 5):")
        for dimension in Rectangle(10, 5):
            write(str(dimension))
