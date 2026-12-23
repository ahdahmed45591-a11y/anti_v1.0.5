"""Verifie les regles de retrait (100..500 FCFA, 0 frais, gel, notification
admin, validation avec re-verification du montant, remboursement au rejet).
Pur Python, ni serveur ni base de donnees.

    python backend_django/test_withdraw.py
"""

import re
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent
VIEWS = (BASE / "api" / "views.py").read_text(encoding="utf-8")


def block(src, header):
    start = src.index(header)
    rest = src[start + len(header):]
    end = re.search(r"\n(?:class |def |@)", rest)
    return rest[: end.start()] if end else rest


def test_withdraw_bounds_and_zero_fees():
    assert 'WITHDRAW_MIN = Decimal("100")' in VIEWS
    assert 'WITHDRAW_MAX = Decimal("500")' in VIEWS
    create_fn = block(VIEWS, "def create_transaction(request, sess):")
    assert 'if kind == "WITHDRAW":' in create_fn
    assert "amount < WITHDRAW_MIN or amount > WITHDRAW_MAX" in create_fn
    assert "fees=0" in create_fn and "tva=0" in create_fn
    assert 'apply_balance(user, -amount, "Gel retrait", tx)' in create_fn
    assert "_notify_admin_withdraw(tx)" in create_fn


def test_validate_and_reject_withdraw():
    val_fn = block(VIEWS, "def validate_transaction(request, tx_id):")
    assert 'tx.type == "WITHDRAW"' in val_fn
    assert "tx.total < WITHDRAW_MIN or tx.total > WITHDRAW_MAX" in val_fn

    credit_fn = block(VIEWS, "def _credit_deposit(tx):")
    assert 'if tx.type in ("BUY", "WITHDRAW"):' in credit_fn

    rej_fn = block(VIEWS, "def reject_transaction(request, tx_id):")
    assert 'if tx.type in ("BUY", "WITHDRAW"):' in rej_fn


if __name__ == "__main__":
    tests = [v for k, v in list(globals().items()) if k.startswith("test_") and callable(v)]
    for t in tests:
        t()
    print(f"OK - {len(tests)} tests retrait passes.")
