import re
import unicodedata


def normalize_name(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "")
    value = value.casefold().strip()

    # Remove the @ symbol from Telegram usernames.
    value = value.replace("@", " ")

    # Replace punctuation and symbols with spaces.
    value = re.sub(r"[^\w]+", " ", value, flags=re.UNICODE)

    # Remove extra whitespace.
    return " ".join(value.split())


def identity_names(me, custom_alias=None):
    names = set()

    first_name = getattr(me, "first_name", None)
    last_name = getattr(me, "last_name", None)
    username = getattr(me, "username", None)

    if first_name:
        names.add(first_name)

    if last_name:
        names.add(last_name)

    if first_name and last_name:
        names.add(f"{first_name} {last_name}")

    if username:
        names.add(username)

    if custom_alias:
        names.add(custom_alias)

    return {
        normalize_name(name)
        for name in names
        if normalize_name(name)
    }


def addressed_to_bot(text, me, custom_alias=None):
    normalized_text = normalize_name(text)

    if not normalized_text:
        return False

    text_words = normalized_text.split()

    for name in identity_names(me, custom_alias):
        name_words = name.split()

        if not name_words:
            continue

        name_length = len(name_words)

        for index in range(
            len(text_words) - name_length + 1
        ):
            if text_words[index:index + name_length] == name_words:
                return True

    return False
