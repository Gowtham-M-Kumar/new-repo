from django.contrib import admin

# Register your models here.

admin.site.site_header = "AK GT Admin"
admin.site.site_title = "AK GT Admin Portal"
admin.site.index_title = "Welcome to AK GT Admin Portal"
from .models import Category, Company, Product, Vendor, Purchase, PurchaseItem
admin.site.register(Category)
admin.site.register(Company)
admin.site.register(Product)
admin.site.register(Vendor)
admin.site.register(Purchase)
admin.site.register(PurchaseItem)
