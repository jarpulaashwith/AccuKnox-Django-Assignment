# AccuKnox | Django Trainee Assignment

This Django project runs from the command line. It uses SQLite and needs no web server.
Tested with Python 3.12 and Django 5.2.20.

## Run

Open a terminal in the directory containing manage.py. Create a virtual environment
with `python -m venv .venv`. Activate it with `.venv\Scripts\activate.bat` in Windows
Command Prompt or `source .venv/bin/activate` on Linux/macOS.

```sh
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py prove_signals
python manage.py test demo -v 2
```

## How the experiment works

Read demo/proofs.py (caller) alongside demo/signals.py (receiver).
DemoConfig.ready() imports the receiver when Django starts. Saving a new Entry
fires post_save. The receiver writes one Audit row with the same UUID.

### 1. Does the caller wait?

Yes. For a normal def receiver and synchronous model save, the observed order is

    before save -> receiver started -> receiver finished -> save returned

The receiver records its final event after the audit insert. The caller records
the last event immediately after save() returns. No timing estimates are needed.

### 2. Which thread runs the receiver?

Both sides call threading.get_ident(). The IDs match within the same save call.
The numeric value may change each run. This is a separate check because a caller
could also wait for work performed by a different thread. These conclusions
cover synchronous dispatch with a regular def receiver. Django also supports
async def receivers and asynchronous dispatch with asend().

### 3. Do the two writes share a transaction?

A synchronous receiver using the same connection joins an existing transaction.
Signal dispatch alone does not create a shared transaction. Each run raises
DemoRollback after confirming both inserts. The exception is caught outside the
atomic block. Each pair counts (Entry, Audit) rows for that run only.

| Mode | Before exception | After exception |
| --- | --- | --- |
| Default autocommit | (1, 1) | (1, 1) |
| transaction.atomic() | (1, 1) | (0, 0) |

In autocommit each successful insert has already committed. In the atomic block
the exception rolls both inserts back together. Cleanup happens after counting.
The tests use TransactionTestCase so the test runner does not mask autocommit.

### 4. Iterable Rectangle

See demo/rectangle.py. Both constructor arguments are required. The class
checks for integers and rejects booleans. Each loop calls __iter__ to create a
fresh generator. Each yield gives the loop one dictionary and pauses until
the next iteration.

```python
from demo.rectangle import Rectangle

for item in Rectangle(10, 5):
    print(item)
# {'length': 10}
# {'width': 5}
```

[Django signals](https://docs.djangoproject.com/en/5.2/topics/signals/) ·
[Database transactions](https://docs.djangoproject.com/en/5.2/topics/db/transactions/)
