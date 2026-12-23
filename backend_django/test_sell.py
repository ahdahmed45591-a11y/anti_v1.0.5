"""Verifie que la vente (SELL) ne credite jamais le solde avant validation admin.
Pur Python, ni serveur ni base de donnees.

    python backend_django/test_sell.py
"""

import re
from pathlib import Path

BASE = Path(__file__).resolve().parent
VIEWS = (BASE / "api" / "views.py").read_text(encoding="utf-8")


def block(src, header):
    start = src.index(header)
    rest = src[start + len(header):]
    end = re.search(r"\n(?:class |def |@)", rest)
    return rest[: end.start()] if end else rest


def test_sell_is_pending_and_does_not_credit_on_create():
    create_fn = block(VIEWS, "def create_transaction(request, sess):")
    assert 'if kind == "SELL":' in create_fn
    assert 'status="pending"' in create_fn
    # Le bloc BUY/SELL apres WITHDRAW ne doit appeler apply_balance que pour BUY.
    tail = create_fn.split('if kind == "SELL":', 1)[1]
    assert 'if kind == "BUY":' in tail
    assert 'apply_balance(user, -grand_total, "Gel ordre BUY", tx)' in tail
    assert tail.count("apply_balance(") == 1


def test_sell_reserves_pending_quantity():
    owned_fn = block(VIEWS, "def _owned_quantity(user, ticker):")
    assert 'type="SELL"' in owned_fn
    assert 'status__in=("validated", "pending")' in owned_fn


def test_sell_credits_only_on_admin_validate():
    val_fn = block(VIEWS, "def validate_transaction(request, tx_id):")
    assert "_credit_deposit(tx)" in val_fn
    credit_fn = block(VIEWS, "def _credit_deposit(tx):")
    assert 'if tx.type in ("BUY", "WITHDRAW"):' in credit_fn
    assert 'apply_balance(user, tx.total, f"Crédit {tx.type} validé", tx)' in credit_fn


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        t()
    print(f"OK - {len(tests)} tests vente passes.")
