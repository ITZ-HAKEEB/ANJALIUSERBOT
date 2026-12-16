import re
import unicodedata

def normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(ch for ch in value if not unicodedata.combining(ch))
    value = value.casefold()
    value = re.sub(r"[^a-z0-9\u0900-\u097f]+", "", value)
    return value

def identity_names(me, custom_alias=None):
    names = {me.first_name or ""}
    if me.last_name:
        names.add(me.last_name)
        names.add(f"{me.first_name} {me.last_name}")
    if me.username:
        names.add(me.username)
    if custom_alias:
        names.add(custom_alias)
    return {normalize_name(x) for x in names if normalize_name(x)}

def addressed_to_bot(text, me, custom_alias=None):
    normalized = normalize_name(text)
    if not normalized:
        return False
    for name in identity_names(me, custom_alias):
        if name and name in normalized:
            return True
    return False
