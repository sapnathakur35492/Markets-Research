import re

from django import template
from django.utils.safestring import mark_safe

register = template.Library()

_YEAR_RANGE_RE = re.compile(r"20\d{2}\s*[-–—]?\s*20\d{2}")
_CONCAT_YEARS_RE = re.compile(r"(20\d{2})(20\d{2})")


def forecast_end_year(report):
    region = (report.region or "").lower()
    if "global" in region:
        return "2034"
    return "2033"


def forecast_start_year(report):
    if report.base_year:
        match = re.search(r"20\d{2}", str(report.base_year))
        if match:
            return match.group(0)
    return "2026"


def build_report_display_title(report):
    """Single source for <title> and page <h1>."""
    start_year = forecast_start_year(report)
    end_year = forecast_end_year(report)
    canonical_range = f"{start_year}–{end_year}"

    title = (report.title or "").strip()
    title = _CONCAT_YEARS_RE.sub(r"\1–\2", title)
    if _YEAR_RANGE_RE.search(title):
        title = _YEAR_RANGE_RE.sub(canonical_range, title, count=1)
    return title


def extract_year_span(text):
    if not text:
        return None
    match = _YEAR_RANGE_RE.search(text)
    if match:
        normalized = re.sub(r"\s+", "", match.group(0).replace("—", "-").replace("–", "-"))
        return normalized.lower()
    match = _CONCAT_YEARS_RE.search(text)
    if match:
        return f"{match.group(1)}-{match.group(2)}".lower()
    return None


def report_chart_alt(report):
    title = build_report_display_title(report)
    short = title.split(",")[0].split(" - ")[0].strip()[:120]
    start_year = forecast_start_year(report)
    end_year = forecast_end_year(report)
    return f"{short} Market size {start_year}–{end_year} chart"


@register.filter
def demote_h1(html):
    html = re.sub(r"<h1(\s|>)", r"<h2\1", html or "", flags=re.I)
    html = re.sub(r"</h1>", "</h2>", html, flags=re.I)
    # Remove whitespace-only headings (ghost blue bars)
    html = re.sub(
        r"<h[1-6][^>]*>(?:\s|&nbsp;|\u00a0|\u200b|\uFEFF)*</h[1-6]>",
        "",
        html or "",
        flags=re.I,
    )
    return mark_safe(html)


@register.simple_tag
def report_display_title(report):
    return build_report_display_title(report)


@register.simple_tag
def report_market_chart_alt(report):
    return report_chart_alt(report)