from django.conf import settings
from django.urls import path
from django.views.decorators.cache import cache_page

from .views import (
    ReportListView, ReportDetailView, ReportMethodologyView,
    CountryReportListView, GlobalReportListView, CategoryOrReportView,
    CountryCategoryOrReportView, ReportAzIndexView, ReportAzListView,
)
from leads.views import LeadCaptureView, CheckoutView

# 12-hour page cache for report and category list/detail pages (Task 4; off when DEBUG)
_CACHE_12H = (
    cache_page(60 * 60 * 12) if not settings.DEBUG else (lambda view: view)
)
_cached_report_list = _CACHE_12H(ReportListView.as_view())
_cached_global_list = _CACHE_12H(GlobalReportListView.as_view())
_cached_country_list = _CACHE_12H(CountryReportListView.as_view())
_cached_report_detail = _CACHE_12H(ReportDetailView.as_view())
_cached_category_or_report = _CACHE_12H(CategoryOrReportView.as_view())
_cached_country_cat_or_report = _CACHE_12H(CountryCategoryOrReportView.as_view())

urlpatterns = [
    # --- A–Z report index ---
    path("a-z/", ReportAzIndexView.as_view(), name="reports-az-index"),
    path("a-z/<str:letter>/", ReportAzListView.as_view(), name="reports-az-letter"),
    path(
        "a-z/<str:letter>/page=<int:page>/",
        ReportAzListView.as_view(),
        name="reports-az-letter-paginated",
    ),

    # --- Global Reports ---
    # /reports/                           → all global reports (default)
    path('', _cached_report_list, name='report-list'),
    path('page=<int:page>/', _cached_report_list, name='report-list-paginated'),


    # /reports/global/                    → global report listing
    # /reports/global/<sector>/           → global filtered by sector
    path('global/', _cached_global_list, name='global-report-list'),
    path('global/page=<int:page>/', _cached_global_list, name='global-report-list-paginated'),
    path('global/<slug:category_slug>/', _cached_global_list, name='global-report-list-category'),
    path('global/<slug:category_slug>/page=<int:page>/', _cached_global_list, name='global-report-list-category-paginated'),

    # /reports/global/<sector>/<slug>/    → global report detail
    path('global/<slug:category_slug>/<slug:slug>/', _cached_report_detail, name='report-detail-global'),
    path('global/<slug:category_slug>/<slug:slug>/methodology/', ReportMethodologyView.as_view(), name='report-methodology-global'),

    # --- Country Reports ---
    # /reports/country-reports/                         → all country reports
    # /reports/country-reports/<country>/               → filter by country (SEO)
    path('country-reports/', _cached_country_list, name='country-reports'),
    path('country-reports/page=<int:page>/', _cached_country_list, name='country-reports-paginated'),
    path('country-reports/<slug:country_slug>/', _cached_country_list, name='country-report-list'),
    path('country-reports/<slug:country_slug>/page=<int:page>/', _cached_country_list, name='country-report-list-paginated'),

    # Country report detail OR Category filter dispatcher (excluded category from URL for detail)
    # /reports/country-reports/<country>/<slug>/
    path('country-reports/<slug:country_slug>/<slug:slug>/', _cached_country_cat_or_report, name='report-detail-country'),
    path('country-reports/<slug:country_slug>/<slug:slug>/', _cached_country_cat_or_report, name='country-report-list-category'),
    path('country-reports/<slug:country_slug>/<slug:category_slug>/page=<int:page>/', _cached_country_list, name='country-report-list-category-paginated'),
    path('country-reports/<slug:country_slug>/<slug:slug>/methodology/', ReportMethodologyView.as_view(), name='report-methodology-country'),

    # --- SEO friendly Category and Report detail dispatcher ---
    # This handles both /reports/<category-slug>/ and /reports/<report-slug>/
    path('<slug:slug>/', _cached_category_or_report, name='report-detail'),
    path('<slug:category_slug>/page=<int:page>/', _cached_report_list, name='category-report-list-paginated'),
    path('<slug:category_slug>/', _cached_report_list, name='category-report-list'),
    path('<slug:slug>/methodology/', ReportMethodologyView.as_view(), name='report-methodology'),

    # --- Lead Forms ---
    path('request-sample/<slug:slug>/', LeadCaptureView.as_view(), name='request-sample'),
    path('ask-for-discount/<slug:slug>/', LeadCaptureView.as_view(), name='ask-for-discount'),
    path('request-customization/<slug:slug>/', LeadCaptureView.as_view(), name='request-customization'),
    path('speak-to-analyst/<slug:slug>/', LeadCaptureView.as_view(), name='speak-to-analyst'),
]