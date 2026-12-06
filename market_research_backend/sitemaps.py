import string

from django.contrib.sitemaps import Sitemap
from django.utils.text import slugify

from blog.models import BlogPost
from reports.models import Category, Report


class MarketsNxtSitemap(Sitemap):
    protocol = "https"

    def get_domain(self, site=None):
        return "marketsnxt.com"


class CategoryReportSitemap(MarketsNxtSitemap):
    """Global reports in one category (split by limit)."""

    limit = 5000

    def __init__(self, category_id):
        self.category_id = category_id

    def items(self):
        return (
            Report.objects.filter(
                category_id=self.category_id,
                region__icontains="Global",
            )
            .select_related("category")
            .order_by("id")
        )

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class CountryReportSitemap(MarketsNxtSitemap):
    """Country-specific reports for one region."""

    limit = 5000

    def __init__(self, region):
        self.region = region

    def items(self):
        return (
            Report.objects.filter(region=self.region)
            .select_related("category")
            .order_by("id")
        )

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class BlogPostSitemap(MarketsNxtSitemap):
    limit = 5000

    def items(self):
        return BlogPost.objects.filter(is_published=True).order_by("id")

    def lastmod(self, obj):
        return obj.updated_at

    def location(self, obj):
        return obj.get_absolute_url()


class StaticSitemap(MarketsNxtSitemap):
    def items(self):
        items = [
            "/",
            "/reports/",
            "/reports/a-z/",
            "/reports/country-reports/",
            "/blog/",
            "/about/",
            "/methodology/",
            "/contact/",
        ]
        for letter in string.ascii_lowercase:
            items.append(f"/reports/a-z/{letter}/")
        items.append("/reports/a-z/0-9/")
        return items

    def location(self, item):
        return item


def build_sitemaps():
    maps = {"pages": StaticSitemap()}

    for cat in Category.objects.all().only("id", "slug"):
        maps[f"reports-{cat.slug}"] = CategoryReportSitemap(cat.id)

    regions = (
        Report.objects.exclude(region__icontains="Global")
        .values_list("region", flat=True)
        .distinct()
    )
    for region in regions:
        if not region:
            continue
        section = f"reports-country-{slugify(region)}"
        maps[section] = CountryReportSitemap(region)

    maps["blog"] = BlogPostSitemap()

    return maps