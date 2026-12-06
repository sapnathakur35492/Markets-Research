import re
import string

from django.utils.text import slugify

from .models import Report

# Confirm full list with Mohit; longest prefixes first.
SLUG_PREFIXES = [
    "north-america-",
    "south-america-",
    "asia-pacific-",
    "middle-east-",
    "europe-",
    "united-states-",
    "united-kingdom-",
    "us-",
    "u-s-",
    "uk-",
    "india-",
    "china-",
    "japan-",
    "germany-",
    "france-",
    "brazil-",
    "global-",
]

_TITLE_STOPWORDS = {
    "market",
    "markets",
    "report",
    "research",
    "analysis",
    "global",
    "the",
    "and",
    "for",
    "size",
    "forecast",
    "industry",
}


def derive_base_slug(report):
    slug = (report.slug or slugify(report.title or "")).strip()
    if not slug:
        return ""

    if report.region and "global" in report.region.lower():
        return slugify(slug) or slug

    lowered = slug.lower()
    for prefix in sorted(SLUG_PREFIXES, key=len, reverse=True):
        if lowered.startswith(prefix):
            remainder = slug[len(prefix) :]
            return slugify(remainder) or remainder

    region_prefix = slugify(report.region or "") + "-"
    if region_prefix and lowered.startswith(region_prefix):
        remainder = slug[len(region_prefix) :]
        return slugify(remainder) or remainder

    return slugify(slug) or slug


def _title_tokens(title):
    words = re.findall(r"[A-Za-z0-9]+", title or "")
    keywords = [
        w.lower()
        for w in words
        if len(w) >= 3 and w.lower() not in _TITLE_STOPWORDS
    ]
    bigrams = [
        f"{words[i]} {words[i + 1]}".lower()
        for i in range(len(words) - 1)
        if len(words[i]) >= 3 and len(words[i + 1]) >= 3
    ]
    return keywords, bigrams


def title_shares_main_word(source_title, other_title):
    keywords, bigrams = _title_tokens(source_title)
    other_lower = (other_title or "").lower()
    if any(phrase in other_lower for phrase in bigrams):
        return True
    return any(len(kw) >= 4 and kw in other_lower for kw in keywords)


def get_related_reports(report, limit=15):
    candidates = list(
        Report.objects.filter(category_id=report.category_id)
        .exclude(id=report.id)
        .select_related("category")
        .order_by("-publish_date", "-id")
    )
    primary = [r for r in candidates if title_shares_main_word(report.title, r.title)]
    primary_ids = {r.id for r in primary}
    secondary = [r for r in candidates if r.id not in primary_ids]
    return (primary + secondary)[:limit]


def get_regional_variants(report):
    base = (report.base_slug or "").strip()
    if not base:
        return Report.objects.none()
    return (
        Report.objects.filter(base_slug=base)
        .exclude(id=report.id)
        .select_related("category")
        .order_by("region", "title")
    )


AZ_LETTERS = list(string.ascii_lowercase) + ["0-9"]