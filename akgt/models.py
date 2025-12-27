# core/models.py
from django.db import models
from decimal import Decimal
from django.utils import timezone


# -------------------------
# CATEGORY
# -------------------------
class Category(models.Model):
    """
    Product category. Holds default HSN and default GST% for convenience.
    The boolean below is a *default suggestion* for products in this category,
    not enforced — product-level field is authoritative.
    """
    name = models.CharField(max_length=150, unique=True)
    hsn_code = models.CharField(max_length=50, blank=True, null=True)
    default_gst_percent = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("18.00"),
        help_text="Suggested GST% for products in this category (UI default)."
    )

    # Suggested default for products in this category (UI helps prefill)
    default_requires_unique_unit = models.BooleanField(
        default=False,
        help_text="If true, most products in this category are individually tracked (phones, serialized items)."
    )

    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name


# -------------------------
# COMPANY (BRAND)
# -------------------------
class Company(models.Model):
    """
    Brand or manufacturer (e.g., Samsung, Apple).
    Kept intentionally small — extend if you need logos/links.
    """
    name = models.CharField(max_length=150, unique=True)
    country = models.CharField(max_length=120, blank=True, null=True)
    website = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["name"]

    def __str__(self):
        return self.name


# -------------------------
# VENDOR
# -------------------------
class Vendor(models.Model):
    """
    Suppliers / distributors
    Ledger-related fields (opening_balance) kept simple — ledger entries stored separately.
    """
    name = models.CharField(max_length=200)
    nickname = models.CharField(max_length=120, blank=True, null=True)
    phone1 = models.CharField(max_length=30, blank=True, null=True)
    phone2 = models.CharField(max_length=30, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    address = models.TextField(blank=True, null=True)
    country = models.CharField(max_length=80, blank=True)
    state = models.CharField(max_length=80, blank=True)
    city = models.CharField(max_length=80, blank=True)
    pincode = models.CharField(max_length=20, blank=True)
    company_name = models.CharField(max_length=200, blank=True)
    gstin = models.CharField(max_length=32, blank=True, null=True)
    opening_balance = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    is_active = models.BooleanField(default=True)

    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["name"]),
            models.Index(fields=["gstin"]),
        ]

    def __str__(self):
        return self.name


# -------------------------
# PRODUCT (SKU)
# -------------------------
class Product(models.Model):
    """
    Product or SKU. This is the model-level definition (what the product is).
    Inventory behaviour is controlled by `requires_unique_unit` (each physical piece tracked).
    """
    name = models.CharField(max_length=250)
    sku = models.CharField(max_length=100, unique=True, help_text="Human/ERP SKU/code")
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name="products")
    company = models.ForeignKey(Company, on_delete=models.SET_NULL, null=True, blank=True, related_name="products")

    # GST/HSN (optional; UI will use category.default_gst_percent if left blank)
    hsn_code = models.CharField(max_length=50, blank=True, null=True)
    gst_percent = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True,
                                      help_text="If empty, category default (or system default 18%) will be used")

    # FINAL: behavior flag (not tied to IMEI specifically)
    requires_unique_unit = models.BooleanField(
        default=False,
        help_text="If true: inventory is tracked per physical unit (IMEI/serial). If false: quantity/batch tracked."
    )

    # Business fields
    warranty_months = models.PositiveIntegerField(default=0)
    mrp = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    min_stock = models.PositiveIntegerField(default=0, help_text="Trigger low-stock alert when actual stock <= this")
    description = models.TextField(blank=True, null=True)

    # Active & audit fields
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["name"]
        indexes = [
            models.Index(fields=["sku"]),
            models.Index(fields=["name"]),
        ]

    def __str__(self):
        return f"{self.name} ({self.sku})"

    # Helper: get effective GST percent used in UI/business logic
    def get_effective_gst_percent(self):
        """
        Return the gst percent to be used for this product:
         - product.gst_percent if set
         - else category.default_gst_percent
         - else system default 18.00
        """
        if self.gst_percent is not None:
            return self.gst_percent
        if self.category and self.category.default_gst_percent is not None:
            return self.category.default_gst_percent
        return Decimal("18.00")

    # NOTE:
    # Stock/quantity methods (actual counts) are provided by InventoryUnit / PurchaseBatch models.
    # Example (conceptual):
    #   def stock_count(self):
    #       return InventoryUnit.objects.filter(product=self, status='IN_STOCK').count()
    # Keep such queries in services or manager methods to avoid heavy model methods in templates.


