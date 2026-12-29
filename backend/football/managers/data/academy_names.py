"""Localised Faker-backed names for academy intakes."""
import random
import re
import unicodedata
from faker import Faker

COUNTRY_LOCALES = {
    "England": ("en_GB",),
    "Spain": ("es_ES",),
    "France": ("fr_FR",),
    "Germany": ("de_DE",),
    "Belgium": ("nl_BE", "fr_BE"),
    "Turkey": ("tr_TR",),
    "Italy": ("it_IT",),
    "Portugal": ("pt_PT",),
    "Russia": ("ru_RU",),
    "Ukraine": ("uk_UA",),
    "Netherlands": ("nl_NL",),
    "Austria": ("de_AT",),
    "Denmark": ("da_DK",),
    "Scotland": ("en_GB",),
    "Czech Republic": ("cs_CZ",),
}
FALLBACK_LOCALES = ("en_GB", "en_US")
_FAKERS = {}

def _faker_for(locale):
    if locale not in _FAKERS:
        _FAKERS[locale] = Faker(locale)
    return _FAKERS[locale]

def _normalise_name(value):
    value = unicodedata.normalize("NFKC", str(value or ""))
    return re.sub(r"\s+", " ", value).strip().casefold()

def _make_name(faker):
    try:
        first_name = faker.first_name_male()
    except (AttributeError, NotImplementedError):
        first_name = faker.first_name()
    try:
        last_name = faker.last_name_male()
    except (AttributeError, NotImplementedError):
        last_name = faker.last_name()
    return f"{first_name.strip()} {last_name.strip()}".strip()

def generate_academy_name(country, existing_names=None):
    """Generate a localised full name not already used by this club."""
    used = {_normalise_name(name) for name in (existing_names or ())}
    locales = list(COUNTRY_LOCALES.get(country, FALLBACK_LOCALES))
    random.shuffle(locales)
    for locale in locales + list(FALLBACK_LOCALES):
        try:
            faker = _faker_for(locale)
            for _ in range(250):
                name = _make_name(faker)
                if name and _normalise_name(name) not in used:
                    return name
        except (AttributeError, ImportError, NotImplementedError, ValueError):
            continue
    faker = _faker_for(FALLBACK_LOCALES[0])
    base = _make_name(faker)
    candidate, suffix = base, 2
    while _normalise_name(candidate) in used:
        candidate = f"{base} {suffix}"
        suffix += 1
    return candidate
