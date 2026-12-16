import time
_last = {}
def allowed(key, seconds):
    now = time.monotonic()
    previous = _last.get(key, 0)
    if now - previous < seconds:
        return False
    _last[key] = now
    return True
