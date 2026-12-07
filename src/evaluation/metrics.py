"""Small, transparent metrics without claiming semantic correctness."""
def accuracy(values: list[bool | None]) -> float | None:
    observed = [v for v in values if v is not None]
    return sum(observed) / len(observed) if observed else None
