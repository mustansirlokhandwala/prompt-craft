"""Intentionally buggy bill splitter used to demonstrate the usecase-tests skill."""


def split_bill_buggy(total_cents: int, people: int) -> list[int]:
    """BUG: floor division drops remainder cents (e.g., $100.00 / 3 returns [3333, 3333, 3333] = $99.99)."""
    if people <= 0:
        raise ValueError("people must be positive")
    share = total_cents // people
    return [share] * people


def split_bill_fixed(total_cents: int, people: int) -> list[int]:
    """Distribute remainder cents deterministically so shares always sum to total_cents."""
    if total_cents < 0:
        raise ValueError("total_cents cannot be negative")
    if people <= 0:
        raise ValueError("people must be positive")
    base, remainder = divmod(total_cents, people)
    return [base + (1 if i < remainder else 0) for i in range(people)]
