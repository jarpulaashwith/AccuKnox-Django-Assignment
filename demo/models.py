import uuid

from django.db import models


class Entry(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)


class Audit(models.Model):
    # Independent key so cascading deletes cannot explain the rollback.
    entry_id = models.UUIDField(unique=True)
