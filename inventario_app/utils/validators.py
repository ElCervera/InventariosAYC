def is_positive_int(value) -> bool:
    try:
        return int(value) > 0
    except Exception:
        return False


def non_empty(text: str) -> bool:
    return bool(text and text.strip())