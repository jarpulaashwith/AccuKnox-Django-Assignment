import threading

from django.db import transaction

from .models import Audit, Entry


class DemoRollback(Exception):
    """Raised deliberately so we can check what survived."""


def row_counts(key):
    return (
        Entry.objects.filter(pk=key).count(),
        Audit.objects.filter(entry_id=key).count(),
    )


def demonstrate(atomic):
    entry = Entry()
    entry.trace = []
    caller_thread = threading.get_ident()

    def save_and_stop():
        entry.trace.append("before save")
        entry.save()
        entry.trace.append("save returned")
        # Confirm BOTH inserts happened before forcing the error.
        entry.before_error = row_counts(entry.pk)
        raise DemoRollback()

    try:
        if atomic:
            with transaction.atomic():
                save_and_stop()
        else:
            save_and_stop()
    except DemoRollback:
        # Catch outside atomic() so Django sees the exception and rolls back.
        pass

    try:
        return {
            "trace": entry.trace,
            "caller": caller_thread,
            "receiver": entry.receiver_thread,
            "before": entry.before_error,
            "after": row_counts(entry.pk),
        }
    finally:
        # Remove only this run's rows after measuring the autocommit case.
        if not atomic:
            Audit.objects.filter(entry_id=entry.pk).delete()
            Entry.objects.filter(pk=entry.pk).delete()
