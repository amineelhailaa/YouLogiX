"""Generation of the public tracking number of a parcel."""

import secrets

# No 0/O or 1/I/L: people read and type this number by hand.
ALPHABET = "23456789ABCDEFGHJKMNPQRSTUVWXYZ"
LENGTH = 12


def generate_tracking_number() -> str:
    """Return a random tracking number, for example "YL7K2MPX9RTB4C".

    Whoever has it can follow the parcel without an account. It must therefore
    stay random, never based on the id or the date.
    """
    return "YL" + "".join(secrets.choice(ALPHABET) for _ in range(LENGTH))
