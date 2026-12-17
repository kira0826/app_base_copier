def normalize_name(legal_name: str | None) -> str:
    """Port of StringNormalizer.normalizeName: trim, collapse spaces, lower case, capitalize each word."""
    if legal_name is None or not legal_name.strip():
        return ""
    return " ".join(word[:1].upper() + word[1:] for word in legal_name.strip().lower().split())
