from django.core.management.base import BaseCommand

from reports.internal_links import derive_base_slug
from reports.models import Report


class Command(BaseCommand):
    help = "One-time backfill of Report.base_slug (strip region/country slug prefixes)."

    def handle(self, *args, **options):
        updated = 0
        for report in Report.objects.iterator(chunk_size=500):
            new_base = derive_base_slug(report)
            if report.base_slug != new_base:
                Report.objects.filter(pk=report.pk).update(base_slug=new_base)
                updated += 1
        self.stdout.write(
            self.style.SUCCESS(f"Updated base_slug on {updated} report(s).")
        )