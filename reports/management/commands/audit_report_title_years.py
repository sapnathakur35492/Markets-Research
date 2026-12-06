from django.core.management.base import BaseCommand

from reports.models import Report
from reports.templatetags.seo_filters import (
    build_report_display_title,
    extract_year_span,
)


class Command(BaseCommand):
    help = (
        "List reports where year spans in meta title, raw title, and display "
        "title (H1) do not match. Send output to Mohit before bulk title fixes."
    )

    def handle(self, *args, **options):
        mismatches = []
        for report in Report.objects.select_related("category").iterator():
            display_title = build_report_display_title(report)
            meta = report.meta_title or ""
            raw = report.title or ""

            meta_years = extract_year_span(meta)
            raw_years = extract_year_span(raw)
            display_years = extract_year_span(display_title)

            spans = {s for s in (meta_years, raw_years, display_years) if s}
            if len(spans) > 1:
                mismatches.append(
                    {
                        "id": report.id,
                        "slug": report.slug,
                        "meta_title": meta,
                        "title": raw,
                        "display_title": display_title,
                        "meta_years": meta_years,
                        "title_years": raw_years,
                        "display_years": display_years,
                    }
                )

        if not mismatches:
            self.stdout.write(self.style.SUCCESS("No title/H1 year mismatches found."))
            return

        self.stdout.write(f"Found {len(mismatches)} report(s) with differing year spans:\n")
        for row in mismatches:
            self.stdout.write("-" * 80)
            self.stdout.write(f"ID {row['id']} | {row['slug']}")
            self.stdout.write(f"  meta_years:     {row['meta_years']}")
            self.stdout.write(f"  title_years:    {row['title_years']}")
            self.stdout.write(f"  display_years:  {row['display_years']}")
            self.stdout.write(f"  meta_title:     {row['meta_title']}")
            self.stdout.write(f"  title:          {row['title']}")
            self.stdout.write(f"  display_title:  {row['display_title']}")