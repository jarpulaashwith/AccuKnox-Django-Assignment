import threading

from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import Audit, Entry


@receiver(post_save, sender=Entry)
def record_creation(sender, instance, created, using, **kwargs):
    if not created:
        return

    # The caller can inspect this temporary attribute as soon as save() returns.
    instance.receiver_thread = threading.get_ident()
    trace = getattr(instance, "trace", None)
    if trace is not None:
        trace.append("receiver started")

    Audit.objects.using(using).create(entry_id=instance.pk)

    if trace is not None:
        trace.append("receiver finished")
