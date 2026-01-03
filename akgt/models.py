# core/models.py
from django.conf import settings
from django.db import models
from decimal import Decimal
from django.utils import timezone

from accounts.models import User
import uuid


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
# -------------------------
# PRODUCT (SKU)
# -------------------------
class Product(models.Model):
    """
    Product / SKU definition.
    Stock & cost are handled via Purchase → InventoryUnit / PurchaseBatch.
    """

    name = models.CharField(max_length=250)
    sku = models.CharField(
        max_length=100,
        unique=True,
        help_text="Internal SKU / product code"
    )

    category = models.ForeignKey(
        Category, on_delete=models.PROTECT, related_name="products"
    )
    company = models.ForeignKey(
        Company, on_delete=models.SET_NULL,
        null=True, blank=True, related_name="products"
    )

    # Tax
    hsn_code = models.CharField(max_length=50, blank=True, null=True)
    gst_percent = models.DecimalField(
        max_digits=5, decimal_places=2,
        null=True, blank=True,
        help_text="Overrides category GST if set"
    )

    # Inventory behavior (core flag)
    requires_unique_unit = models.BooleanField(
        default=False,
        help_text="Track each physical unit (IMEI / serial)"
    )

    # Business info
    warranty_months = models.PositiveIntegerField(default=0)
    mrp = models.TextField(blank=True, null=True)
    min_stock = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True, null=True)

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

    def get_effective_gst_percent(self):
        """
        Product GST → Category GST → Default 18%
        """
        if self.gst_percent is not None:
            return self.gst_percent
        if self.category and self.category.default_gst_percent is not None:
            return self.category.default_gst_percent
        return Decimal("18.00")




# -------------------------
# PURCHASE & ITEMS
# -------------------------
# -------------------------
# PURCHASE
# -------------------------
class Purchase(models.Model):
    GST_CHOICES = [
        ("CGST_SGST", "CGST + SGST"),
        ("IGST", "IGST"),
        ("NO_GST", "No GST"),
    ]

    vendor = models.ForeignKey(Vendor, on_delete=models.SET_NULL, null=True, blank=True, related_name="purchases")
    invoice_no = models.CharField(max_length=100, blank=True, unique=True, null=True)
    invoice_date = models.DateField(default=timezone.now)
    gst_type = models.CharField(max_length=20, choices=GST_CHOICES, default="CGST_SGST")
    is_opening = models.BooleanField(default=False)

    subtotal = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    tax_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    grand_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))

    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-invoice_date", "-id"]

    def __str__(self):
        return f"Purchase #{self.id} - {self.invoice_no or self.created_at.date()}"


# -------------------------
# PURCHASE ITEM (line)
# -------------------------
class PurchaseItem(models.Model):
    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="items")
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)
    unit_cost = models.DecimalField(max_digits=12, decimal_places=2)
    gst_percent_used = models.DecimalField(max_digits=5, decimal_places=2, default=Decimal("0.00"))

    cgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    sgst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    igst_amount = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))

    line_total = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.product.name} (Purchase {self.purchase.id})"


# -------------------------
# INVENTORY UNIT (one physical unit)
# -------------------------
class InventoryUnit(models.Model):
    STATUS_CHOICES = [
        ("IN_STOCK", "In Stock"),
        ("RESERVED", "Reserved"),
        ("SOLD", "Sold"),
        ("RETURNED", "Returned"),
        ("DAMAGED", "Damaged"),
        ("UNDER_SERVICE", "Under Service"),
        ("RETURNED_TO_VENDOR", "Returned to Vendor"),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name="inventory_units")
    purchase_item = models.ForeignKey(PurchaseItem, on_delete=models.SET_NULL, null=True, blank=True, related_name="inventory_units")

    unique_identifier = models.CharField(max_length=100, blank=True, null=True, help_text="IMEI / Serial Number")
    cost_price = models.DecimalField(max_digits=12, decimal_places=2, default=Decimal("0.00"))
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default="IN_STOCK")

    reserved_by = models.CharField(max_length=100, blank=True)
    reserved_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        indexes = [
            models.Index(fields=["unique_identifier"]),
            models.Index(fields=["status"]),
        ]

    def __str__(self):
        return f"{self.product.name} - {self.unique_identifier or str(self.id)}"


# -------------------------
# PURCHASE PAYMENT
# -------------------------
class PurchasePayment(models.Model):
    METHOD_CHOICES = [
        ("cash", "Cash"),
        ("bank", "Bank"),
        ("upi", "UPI"),
        ("other", "Other"),
    ]

    purchase = models.ForeignKey(Purchase, on_delete=models.CASCADE, related_name="payments")
    date = models.DateField(default=timezone.now)
    method = models.CharField(max_length=20, choices=METHOD_CHOICES, default="cash")
    amount = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    reference = models.CharField(max_length=200, blank=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Payment #{self.id} - {self.amount}"
