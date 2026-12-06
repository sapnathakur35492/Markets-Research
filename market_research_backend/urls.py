from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.sitemaps import views as sitemap_views
from django.views.decorators.cache import cache_page
from .sitemaps import build_sitemaps
from django.views.generic import RedirectView, TemplateView
from reports.views import HomeView
from leads.views import CheckoutView

SITEMAP_CACHE = cache_page(60 * 60 * 6)


def cached_sitemap_index(request):
    return sitemap_views.index(
        request,
        sitemaps=build_sitemaps(),
        sitemap_url_name="sitemap-section",
    )


def cached_sitemap_section(request, section):
    return sitemap_views.sitemap(request, sitemaps=build_sitemaps(), section=section)


urlpatterns = [
    path('', HomeView.as_view(), name='home'), # Homepage
    path('admin/', admin.site.urls),
    path('checkout/<slug:slug>/<str:license_type>/', CheckoutView.as_view(), name='checkout'), 
    path('checkout/<slug:slug>/', CheckoutView.as_view(), name='checkout_default'), # Fallback for indexer or manual entry
    path('reports/', include('reports.frontend_urls')), # Frontend Reports
    path('api/', include('reports.urls')),
    path('api/leads/', include('leads.urls')),
    path("robots.txt", TemplateView.as_view(template_name="robots.txt", content_type="text/plain")),
    path('blog/', include('blog.urls')),
    path('', include('pages.urls')),  # Static pages
    path("sitemap.xml", SITEMAP_CACHE(cached_sitemap_index), name="sitemap-index"),
    path(
        "sitemap-<section>.xml",
        SITEMAP_CACHE(cached_sitemap_section),
        name="sitemap-section",
    ),
    path("ckeditor5/", include('django_ckeditor_5.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
