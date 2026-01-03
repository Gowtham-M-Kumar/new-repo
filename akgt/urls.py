from django.urls import path
from . import views

app_name = 'akgt'

urlpatterns = [
    path('', views.dashboard, name='akgt-dashboard'),
    path("categories/", views.category_list, name="category_list"),
    path("categories/add/", views.category_add, name="category_add"),
    path("categories/<int:pk>/", views.category_view, name="category_view"),
    path("categories/<int:pk>/update/", views.category_update, name="category_update"),
    path("categories/<int:pk>/delete/", views.category_delete, name="category_delete"),


    path("companies/", views.company_list, name="company_list"),
    path("companies/add/", views.company_add, name="company_add"),
    path("companies/<int:pk>/", views.company_view, name="company_view"),
    path("companies/<int:pk>/update/", views.company_update, name="company_update"),
    path("companies/<int:pk>/delete/", views.company_delete, name="company_delete"),


    path("products/add/", views.product_add, name="product_add"),
    path("products/<int:pk>/", views.product_view, name="product_view"),
    path("products/<int:pk>/update/", views.product_update, name="product_update"),
    path("products/<int:pk>/delete/", views.product_delete, name="product_delete"),
    path("products/", views.product_list, name="product_list"),


    path("vendors/", views.vendor_list, name="vendor_list"),
    path("vendors/add/", views.vendor_add, name="vendor_add"),
    path("vendors/<int:pk>/", views.vendor_view, name="vendor_view"),
    path("vendors/<int:pk>/update/", views.vendor_update, name="vendor_update"),
    path("vendors/<int:pk>/delete/", views.vendor_delete, name="vendor_delete"),



    path("purchase/add/", views.purchase_add, name="purchase_add"),
    path("ajax/search-products/", views.ajax_search_products, name="ajax_search_products"),
    path("ajax/check-invoice-number/", views.ajax_check_invoice_number, name="ajax_check_invoice_number"),
    path("ajax/add-vendor/", views.ajax_add_vendor, name="ajax_add_vendor"),
    path("ajax/add-product/", views.ajax_add_product, name="ajax_add_product"),
    path("purchase/list/", views.purchase_list, name="purchase_list"),
    path("purchase/<int:pk>/", views.purchase_view, name="purchase_view"),
    path("purchase/<int:pk>/edit/", views.purchase_update, name="purchase_update"),
    path("purchase/<int:pk>/delete/", views.purchase_delete, name="purchase_delete"),
    path(
        'purchase/<int:pk>/print-stickers/',
        views.purchase_print_stickers,
        name='purchase_print_stickers'
    ),
    path(
        'purchase/<int:pk>/labels/preview/',
        views.purchase_labels_preview,
        name='purchase_labels_preview'
    ),
    path(
        'purchase/<int:pk>/labels.pdf',
        views.purchase_labels_pdf,
        name='purchase_labels_pdf'
    ),

]