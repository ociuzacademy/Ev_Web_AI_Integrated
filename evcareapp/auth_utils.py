"""Password helpers.

The project stores passwords in its own tables (tbl_register, tbl_station, ...)
instead of Django's User model. Earlier they were saved as plain text. These
helpers hash them with Django's standard hasher (PBKDF2) without changing any
table structure.

Old plain-text passwords keep working: the first successful login converts
them to a hash automatically, so an existing database needs no manual step.
"""
from django.contrib.auth.hashers import check_password, identify_hasher, make_password

# Shown in "edit profile" forms instead of the real (hashed) password.
# If the form comes back with this value, the password is left unchanged.
PASSWORD_PLACEHOLDER = '********'


def is_hashed(value):
    if not value:
        return False
    try:
        identify_hasher(value)
        return True
    except ValueError:
        return False


def hash_password(raw):
    return make_password(raw)


def verify_password(obj, field, raw):
    """Check `raw` against obj.<field>. Upgrades a plain-text password to a hash."""
    stored = getattr(obj, field) or ''
    if not raw:
        return False
    if is_hashed(stored):
        return check_password(raw, stored)
    # Legacy plain-text password.
    if stored == raw:
        type(obj).objects.filter(pk=obj.pk).update(**{field: make_password(raw)})
        return True
    return False


def password_for_update(submitted, current_value):
    """Value to store when a profile form is submitted.

    Keeps the current password when the field is empty or still shows the
    placeholder; otherwise hashes the new password.
    """
    if not submitted or submitted == PASSWORD_PLACEHOLDER or submitted == current_value:
        return current_value
    return make_password(submitted)


def mask_passwords(objects, field='pswd'):
    """Replace the password with a placeholder before showing it in a form."""
    for obj in objects:
        setattr(obj, field, PASSWORD_PLACEHOLDER)
    return objects


def mask_card_number(number):
    """Keep only the last 4 digits of a card number."""
    digits = ''.join(ch for ch in str(number or '') if ch.isdigit())
    if not digits:
        return ''
    return 'XXXX-XXXX-XXXX-' + digits[-4:]
