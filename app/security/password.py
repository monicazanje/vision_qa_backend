import bcrypt

# bcrypt hashes at most the first 72 bytes of the input; truncate explicitly so
# longer passwords don't raise.
_MAX = 72


def hash_password(plain: str) -> str:
    return bcrypt.hashpw(plain.encode("utf-8")[:_MAX], bcrypt.gensalt()).decode("utf-8")


def verify_password(plain: str, hashed: str) -> bool:
    try:
        return bcrypt.checkpw(plain.encode("utf-8")[:_MAX], hashed.encode("utf-8"))
    except ValueError:
        return False
