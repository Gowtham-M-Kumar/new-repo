from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Prefetch, Q
from decimal import Decimal
import json
from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.core.paginator import Paginator

from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from decimal import Decimal, InvalidOperation
from datetime import datetime

from django.http import JsonResponse
import pdfkit
from django.db import IntegrityError, transaction

from .models import *

# Create your views here.
@login_required
def dashboard(request):
    return render(request, 'akgt/dashboard.html')

def category_add(request):
    context = {
        "form": {},
        "errors": {}
    }

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        hsn_code = request.POST.get("hsn_code", "").strip()
        gst_percent_raw = request.POST.get("default_gst_percent", "18").strip()
        requires_unique_unit = request.POST.get("default_requires_unique_unit") == "on"

        # Preserve form values
        context["form"] = {
            "name": name,
            "hsn_code": hsn_code,
            "default_gst_percent": gst_percent_raw,
            "default_requires_unique_unit": requires_unique_unit,
        }

        # Validation
        if not name:
            context["errors"]["name"] = "Category name is required."

        # GST validation
        try:
            gst_percent = Decimal(gst_percent_raw)
            if gst_percent < 0:
                raise ValueError
        except Exception:
            context["errors"]["default_gst_percent"] = "Enter a valid GST percentage."

        # Duplicate check
        if Category.objects.filter(name__iexact=name).exists():
            context["errors"]["name"] = "Category with this name already exists."

        if context["errors"]:
            return render(request, "akgt/category_add.html", context)

        # Save category
        Category.objects.create(
            name=name,
            hsn_code=hsn_code or None,
            default_gst_percent=gst_percent,
            default_requires_unique_unit=requires_unique_unit
        )

        messages.success(request, "Category added successfully.")
        return redirect("akgt:category_list")

    return render(request, "akgt/category_add.html", context)


def category_list(request):
    categories = Category.objects.filter(is_active=True)
    return render(request, "akgt/category_list.html", {
        "categories": categories
    })


def category_view(request, pk):
    category = get_object_or_404(Category, pk=pk)
    return render(request, "akgt/category_view.html", {
        "category": category,
        "form": {},
        "errors": {}
    })


def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk)
    errors = {}
    form = {}

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        hsn_code = request.POST.get("hsn_code", "").strip()
        gst_raw = request.POST.get("default_gst_percent", "18").strip()
        requires_unique = request.POST.get("default_requires_unique_unit") == "on"

        form = {
            "name": name,
            "hsn_code": hsn_code,
            "default_gst_percent": gst_raw,
            "default_requires_unique_unit": requires_unique,
        }

        if not name:
            errors["name"] = "Category name is required."

        try:
            gst = Decimal(gst_raw)
            if gst < 0:
                raise ValueError
        except Exception:
            errors["default_gst_percent"] = "Invalid GST value."

        if errors:
            return render(request, "akgt/category_view.html", {
                "category": category,
                "form": form,
                "errors": errors
            })

        category.name = name
        category.hsn_code = hsn_code or None
        category.default_gst_percent = gst
        category.default_requires_unique_unit = requires_unique
        category.save()

        messages.success(request, "Category updated successfully.")
        return redirect("akgt:category_view", pk=category.id)

    return redirect("akgt:category_view", pk=pk)


def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.is_active = False
    category.save()
    messages.success(request, "Category deleted successfully.")
    return redirect("akgt:category_list")







# List companies
def company_list(request):
    companies = Company.objects.filter(is_active=True).order_by("name")
    return render(request, "akgt/company_list.html", {"companies": companies})


# Add company
def company_add(request):
    context = {"form": {}, "errors": {}}
    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        country = request.POST.get("country", "").strip()
        website = request.POST.get("website", "").strip()

        context["form"] = {"name": name, "country": country, "website": website}

        errors = {}
        if not name:
            errors["name"] = "Company name is required."

        # duplicate check
        if Company.objects.filter(name__iexact=name).exists():
            errors["name"] = "Company with this name already exists."

        if errors:
            context["errors"] = errors
            return render(request, "akgt/company_add.html", context)

        try:
            Company.objects.create(name=name, country=country or None, website=website or None)
            messages.success(request, "Company added successfully.")
            return redirect("akgt:company_list")
        except IntegrityError:
            errors["name"] = "Company with this name already exists."
            context["errors"] = errors
            return render(request, "akgt/company_add.html", context)

    return render(request, "akgt/company_add.html", context)


# View company
def company_view(request, pk):
    company = get_object_or_404(Company, pk=pk)
    return render(request, "akgt/company_view.html", {"company": company, "form": {}, "errors": {}})


# Update company
def company_update(request, pk):
    company = get_object_or_404(Company, pk=pk)
    errors = {}
    form = {}

    if request.method == "POST":
        name = request.POST.get("name", "").strip()
        country = request.POST.get("country", "").strip()
        website = request.POST.get("website", "").strip()

        form = {"name": name, "country": country, "website": website}

        if not name:
            errors["name"] = "Company name is required."

        if Company.objects.filter(name__iexact=name).exclude(pk=company.pk).exists():
            errors["name"] = "Another company with this name already exists."

        if errors:
            return render(request, "akgt/company_view.html", {"company": company, "form": form, "errors": errors})

        company.name = name
        company.country = country or None
        company.website = website or None
        company.save()
        messages.success(request, "Company updated successfully.")
        return redirect("akgt:company_view", pk=company.pk)

    return redirect("akgt:company_view", pk=pk)


# Soft-delete company
def company_delete(request, pk):
    company = get_object_or_404(Company, pk=pk)
    company.is_active = False
    company.save()
    messages.success(request, "Company deleted successfully.")
    return redirect("akgt:company_list")



def product_add(request):
    categories = Category.objects.filter(is_active=True)
    companies = Company.objects.filter(is_active=True)

    if request.method == "POST":
        Product.objects.create(
            name=request.POST["name"].strip(),
            sku=request.POST["sku"].strip(),
            category=Category.objects.get(id=request.POST["category"]),
            company=Company.objects.get(id=request.POST["company"]) if request.POST.get("company") else None,
            gst_percent=request.POST.get("gst_percent") or None,
            requires_unique_unit=bool(request.POST.get("requires_unique_unit")),
            min_stock=int(request.POST.get("min_stock", 0)),
            mrp=request.POST.get("mrp") or 0,
            warranty_months=int(request.POST.get("warranty_months", 0)),
            description=request.POST.get("description", "")
        )
        return redirect("akgt:product_list")

    return render(request, "akgt/product_add.html", {
        "categories": categories,
        "companies": companies
    })


def product_list(request):
    products = Product.objects.filter(is_active=True)\
        .select_related("category", "company")\
        .order_by("name")

    return render(request, "akgt/product_list.html", {
        "products": products
    })


def product_view(request, pk):
    product = get_object_or_404(Product, pk=pk)
    categories = Category.objects.filter(is_active=True)
    companies = Company.objects.filter(is_active=True)

    return render(request, "akgt/product_view.html", {
        "product": product,
        "categories": categories,
        "companies": companies,
    })


def product_update(request, pk):
    product = get_object_or_404(Product, pk=pk)

    if request.method == "POST":
        product.name = request.POST.get("name", "").strip()
        product.sku = request.POST.get("sku", "").strip()
        product.category = Category.objects.get(id=request.POST.get("category"))
        product.company = (
            Company.objects.get(id=request.POST.get("company"))
            if request.POST.get("company") else None
        )
        product.gst_percent = request.POST.get("gst_percent") or None
        product.requires_unique_unit = bool(request.POST.get("requires_unique_unit"))
        product.min_stock = int(request.POST.get("min_stock", 0))
        product.mrp = request.POST.get("mrp") or 0
        product.warranty_months = int(request.POST.get("warranty_months", 0))
        product.description = request.POST.get("description", "")

        product.save()
        return redirect("akgt:product_view", pk=product.id)

    return redirect("akgt:product_view", pk=pk)


def product_delete(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.is_active = False
    product.save()
    return redirect("akgt:product_list")





def vendor_list(request):
    vendors = Vendor.objects.filter(is_active=True).order_by("name")
    return render(request, "akgt/vendor_list.html", {"vendors": vendors})


def vendor_add(request):
    if request.method == "POST":
        Vendor.objects.create(
            name=request.POST["name"].strip(),
            company_name=request.POST.get("company_name", ""),
            phone1=request.POST.get("phone1", ""),
            phone2=request.POST.get("phone2", ""),
            email=request.POST.get("email", ""),
            gstin=request.POST.get("gstin", ""),
            opening_balance=request.POST.get("opening_balance") or 0,
            address=request.POST.get("address", ""),
            country=request.POST.get("country", ""),
            state=request.POST.get("state", ""),
            city=request.POST.get("city", ""),
            pincode=request.POST.get("pincode", ""),
            description=request.POST.get("description", "")
        )
        return redirect("akgt:vendor_list")

    return render(request, "akgt/vendor_add.html")


def vendor_view(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    return render(request, "akgt/vendor_view.html", {"vendor": vendor})


def vendor_update(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)

    if request.method == "POST":
        for field in [
            "name","company_name","phone1","phone2","email",
            "gstin","address","country","state","city","pincode","description"
        ]:
            setattr(vendor, field, request.POST.get(field, ""))

        vendor.opening_balance = request.POST.get("opening_balance") or 0
        vendor.save()
        return redirect("akgt:vendor_view", pk=vendor.id)

    return redirect("akgt:vendor_view", pk=pk)


def vendor_delete(request, pk):
    vendor = get_object_or_404(Vendor, pk=pk)
    vendor.is_active = False
    vendor.save()
    return redirect("akgt:vendor_list")









# akgt/views.py
import json
from decimal import Decimal
from itertools import zip_longest

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone

from .models import (
    Vendor, Product, Category, Company,
    Purchase, PurchaseItem, InventoryUnit, PurchasePayment
)


# -------------------------
# Helper: GST calculation
# -------------------------
def calculate_gst(amount: Decimal, gst_percent: Decimal, gst_type: str):
    """
    Returns tuple (cgst_amount, sgst_amount, igst_amount) for the given amount.
    gst_percent is a Decimal like 18.00
    gst_type is 'CGST_SGST', 'IGST', or 'NO_GST'
    """
    if not gst_percent:
        gst_percent = Decimal("0.00")
    gst_amount = (amount * gst_percent) / Decimal("100.00")
    if gst_type == "CGST_SGST":
        half = (gst_amount / 2).quantize(Decimal("0.01"))
        return half, half, Decimal("0.00")
    elif gst_type == "IGST":
        return Decimal("0.00"), Decimal("0.00"), gst_amount.quantize(Decimal("0.01"))
    else:
        return Decimal("0.00"), Decimal("0.00"), Decimal("0.00")





# yourapp/views.py
from django.http import FileResponse, Http404
from django.contrib.auth.decorators import login_required
from .utils.label_pdf import generate_labels_pdf





# akgt/views.py
import io
import base64
from django.shortcuts import render, get_object_or_404
from django.http import FileResponse, Http404
from django.contrib.auth.decorators import login_required
from django.urls import reverse
try:
    from weasyprint import HTML, CSS
except ImportError:
    HTML = None
    CSS = None
except OSError:
    HTML = None
    CSS = None

import qrcode
from PIL import Image


# --- helper: produce PNG data-uri QR (pure server-side) ---
def _make_qr_datauri(payload: str, px: int = 400) -> str:
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, box_size=4, border=1)
    qr.add_data(payload)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    img = img.resize((px, px), Image.LANCZOS)
    b = io.BytesIO()
    img.save(b, format="PNG")
    b.seek(0)
    return "data:image/png;base64," + base64.b64encode(b.read()).decode("ascii")

# --- helper: group flat labels list into pages of N columns each ---
def _group_into_pages(labels, cols=3):
    pages = []
    for i in range(0, len(labels), cols):
        pages.append(labels[i:i+cols])
    return pages

# --- UI page: iframe preview + controls (no heavy work here) ---
@login_required
def purchase_print_stickers(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)

    preview_url = reverse('akgt:purchase_labels_preview', args=[purchase.id])
    download_url = reverse('akgt:purchase_labels_pdf', args=[purchase.id])

    # sample list for quick UI display (small)
    sample = []
    items = PurchaseItem.objects.filter(purchase=purchase).select_related('product')[:8]
    for item in items:
        u = InventoryUnit.objects.filter(purchase_item=item).first()
        if not u:
            continue
        sample.append({
            'product': item.product.name or '',
            'sku': item.product.sku or '',
            'uid': u.unique_identifier or f"UNIT-{u.id}",
            'price': str(item.product.mrp or item.unit_cost or '')
        })

    return render(request, 'akgt/purchase_print_stickers.html', {
        'purchase': purchase,
        'preview_url': preview_url,
        'download_url': download_url,
        'sample_labels': sample,
    })


# --- Preview endpoint: renders printable HTML with embedded QR PNGs ---
@login_required
def purchase_labels_preview(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)

    # build labels one per inventory unit
    labels = []
    items = PurchaseItem.objects.filter(purchase=purchase).select_related('product')
    for item in items:
        units = InventoryUnit.objects.filter(purchase_item=item)
        for u in units:
            labels.append({
                'product': (item.product.name or '')[:36],
                'sku': item.product.sku or '',
                'uid': u.unique_identifier or f"UNIT-{u.id}",
                'price': str(item.product.mrp or item.unit_cost or '')
            })

    # generate qr data URIs (smaller for preview)
    for lbl in labels:
        lbl['qr_datauri'] = _make_qr_datauri(f"{lbl['sku']}|{lbl['uid']}", px=320)

    pages = _group_into_pages(labels, cols=3)

    # optional offset params for calibration (in mm)
    offset_x_mm = float(request.GET.get('offset_x_mm', '0') or '0')
    offset_y_mm = float(request.GET.get('offset_y_mm', '0') or '0')

    context = {
        'purchase': purchase,
        'pages': pages,
        'cols': 3,
        'ribbon_width_mm': 101.6,   # 4.0 in
        'label_height_mm': 20.32,   # 0.8 in
        'gap_mm': 4,
        'qr_size_mm': 12,
        'offset_x_mm': offset_x_mm,
        'offset_y_mm': offset_y_mm,
    }
    return render(request, 'akgt/labels_print_template.html', context)


# --- PDF download endpoint: render same HTML and convert to PDF via WeasyPrint ---
@login_required
def purchase_labels_pdf(request, pk):
    purchase = get_object_or_404(Purchase, pk=pk)

    labels = []
    items = PurchaseItem.objects.filter(purchase=purchase).select_related('product')
    for item in items:
        units = InventoryUnit.objects.filter(purchase_item=item)
        for u in units:
            labels.append({
                'product': (item.product.name or '')[:36],
                'sku': item.product.sku or '',
                'uid': u.unique_identifier or f"UNIT-{u.id}",
                'price': str(item.product.mrp or item.unit_cost or '')
            })

    # generate high-res QR data URIs for crisp PDF output
    for lbl in labels:
        lbl['qr_datauri'] = _make_qr_datauri(f"{lbl['sku']}|{lbl['uid']}", px=600)

    pages = _group_into_pages(labels, cols=3)

    # offsets for calibration (in mm)
    offset_x_mm = float(request.GET.get('offset_x_mm', '0') or '0')
    offset_y_mm = float(request.GET.get('offset_y_mm', '0') or '0')

    # render the same template HTML (server-side)
    html_string = render(request, 'akgt/labels_print_template.html', {
        'purchase': purchase,
        'pages': pages,
        'cols': 3,
        'ribbon_width_mm': 101.6,
        'label_height_mm': 20.32,
        'gap_mm': 4,
        'qr_size_mm': 12,
        'offset_x_mm': offset_x_mm,
        'offset_y_mm': offset_y_mm,
    }).content.decode('utf-8')

    if not HTML or not CSS:
        messages.error(request, "WeasyPrint is not properly installed on this system. Cannot generate PDF.")
        return redirect('akgt:purchase_print_stickers', pk=purchase.id)

    # ensure page size = ribbon band and zero margins
    css = CSS(string=f"@page {{ size: 101.6mm 20.32mm; margin: 0mm; }}")

    pdf_io = io.BytesIO()
    HTML(string=html_string, base_url=request.build_absolute_uri('/')).write_pdf(target=pdf_io, stylesheets=[css])
    pdf_io.seek(0)
    filename = f"purchase_{purchase.id}_labels.pdf"
    return FileResponse(pdf_io, as_attachment=True, filename=filename, content_type='application/pdf')





# -------------------------
# PURCHASE ADD (GET + POST)
# -------------------------
@login_required
def purchase_add(request):
    """
    Render purchase add page (GET).
    Handle purchase creation (POST) for both opening and regular purchases.
    Preserves form data on error via `form_data` in context.
    """
    if request.method == "POST":
        # Preserve raw POST for re-render if needed
        form_data = request.POST.copy()

        # Basic validation helpers
        def bad(msg):
            messages.error(request, msg)
            context = {
                "vendors": Vendor.objects.filter(is_active=True),
                "products": Product.objects.filter(is_active=True),
                "categories": Category.objects.filter(is_active=True),
                "companies": Company.objects.filter(is_active=True),
                "form_data": form_data,
            }
            return render(request, "akgt/purchase_add.html", context)

        try:
            # Input extraction
            is_opening = request.POST.get("is_opening") in ("1", "on", "true", "True")
            gst_type = request.POST.get("gst_type", "CGST_SGST")
            vendor_id = request.POST.get("vendor") or None
            vendor = Vendor.objects.filter(id=vendor_id).first() if vendor_id else None
            invoice_no = request.POST.get("invoice_no", "").strip()
            invoice_date_raw = request.POST.get("date")
            try:
                invoice_date = invoice_date_raw or timezone.now().date()
            except Exception:
                invoice_date = timezone.now().date()

            # Items arrays
            product_ids = request.POST.getlist("item_product[]")
            qtys = request.POST.getlist("item_qty[]")
            costs = request.POST.getlist("item_cost[]")

            # validate arrays
            if not product_ids:
                return bad("Add at least one item.")

            if not (len(product_ids) == len(qtys) == len(costs)):
                return bad("Malformed items data. Please try again.")

            # Begin transaction
            with transaction.atomic():
                # create purchase record (subtotal/taxes will be computed)
                purchase = Purchase.objects.create(
                    vendor=vendor,
                    invoice_no=invoice_no,
                    invoice_date=invoice_date,
                    gst_type=gst_type,
                    is_opening=is_opening,
                    created_by=request.user,
                )

                subtotal = Decimal("0.00")
                tax_total = Decimal("0.00")

                # iterate items
                for i, pid in enumerate(product_ids):
                    try:
                        product = Product.objects.get(id=pid)
                    except Product.DoesNotExist:
                        raise ValueError(f"Product (id={pid}) not found for row {i+1}")

                    # parse qty & cost
                    try:
                        qty = int(qtys[i] or 0)
                    except ValueError:
                        raise ValueError(f"Invalid qty for item {i+1}")
                    try:
                        unit_cost = Decimal(costs[i] or "0.00")
                    except Exception:
                        raise ValueError(f"Invalid cost for item {i+1}")

                    if qty <= 0:
                        raise ValueError(f"Quantity must be > 0 for item {i+1}")

                    line_total = (unit_cost * qty).quantize(Decimal("0.01"))
                    subtotal += line_total

                    gst_percent = (product.get_effective_gst_percent() or Decimal("0.00"))
                    cgst_amount, sgst_amount, igst_amount = calculate_gst(line_total, gst_percent, gst_type)
                    tax_total += (cgst_amount + sgst_amount + igst_amount)

                    # create purchase item
                    item = PurchaseItem.objects.create(
                        purchase=purchase,
                        product=product,
                        quantity=qty,
                        unit_cost=unit_cost,
                        line_total=line_total,
                        gst_percent_used=gst_percent,
                        cgst_amount=cgst_amount,
                        sgst_amount=sgst_amount,
                        igst_amount=igst_amount,
                    )

                    # INVENTORY: create InventoryUnit(s)
                    if product.requires_unique_unit:
                        imeis = request.POST.getlist(f"item_imeis_{i}[]")
                        # If IMEIs provided, ensure count matches qty (strict)
                        if imeis and len([x for x in imeis if x.strip()]) < qty:
                            raise ValueError(f"Not enough IMEIs provided for item {i+1}. Expected {qty}.")
                        for j in range(qty):
                            unique_id = None
                            if imeis and j < len(imeis):
                                unique_id = imeis[j].strip() or None
                            InventoryUnit.objects.create(
                                product=product,
                                purchase_item=item,
                                unique_identifier=unique_id,
                                cost_price=unit_cost,
                                status="IN_STOCK",
                            )
                    else:
                        # For non-serialized: create qty number of InventoryUnit rows (keeps uniform tracking)
                        for _ in range(qty):
                            InventoryUnit.objects.create(
                                product=product,
                                purchase_item=item,
                                cost_price=unit_cost,
                                status="IN_STOCK",
                            )

                # finalize purchase totals
                purchase.subtotal = subtotal.quantize(Decimal("0.01"))
                purchase.tax_total = tax_total.quantize(Decimal("0.01"))
                purchase.grand_total = (purchase.subtotal + purchase.tax_total).quantize(Decimal("0.01"))
                purchase.save()

                # PAYMENTS (only for non-opening)
                if not is_opening:
                    p_dates = request.POST.getlist("payment_date[]")
                    p_methods = request.POST.getlist("payment_method[]")
                    p_amounts = request.POST.getlist("payment_amount[]")
                    p_notes = request.POST.getlist("payment_note[]")

                    # iterate parallel lists (safely)
                    for d, m, a, n in zip_longest(p_dates, p_methods, p_amounts, p_notes, fillvalue=""):
                        try:
                            amt = Decimal(a or "0")
                        except Exception:
                            amt = Decimal("0")
                        if amt > 0:
                            pd = d or timezone.now().date()
                            PurchasePayment.objects.create(
                                purchase=purchase,
                                date=pd,
                                method=m or "cash",
                                amount=amt,
                                reference=n or "",
                            )

                # success
                action = request.POST.get('action', 'save')
                messages.success(request, "Purchase saved successfully.")

                if action == 'save_print':
                    # Redirect to print stickers page
                    return redirect('akgt:purchase_print_stickers', pk=purchase.id)
                elif action == 'save_download':
                    # Redirect to PDF download
                    return redirect('akgt:purchase_labels_pdf', pk=purchase.id)
                else:
                    # Default: redirect to list
                    return redirect('akgt:purchase_list')
                

        except Exception as exc:
            # preserve data and show friendly message
            messages.error(request, f"Error saving purchase: {str(exc)}")
            context = {
                "vendors": Vendor.objects.filter(is_active=True),
                "products": Product.objects.filter(is_active=True),
                "categories": Category.objects.filter(is_active=True),
                "companies": Company.objects.filter(is_active=True),
                "form_data": form_data,
            }
            return render(request, "akgt/purchase_add.html", context)

    # GET
    context = {
        "vendors": Vendor.objects.filter(is_active=True),
        "products": Product.objects.filter(is_active=True),
        "categories": Category.objects.filter(is_active=True),
        "companies": Company.objects.filter(is_active=True),
    }
    return render(request, "akgt/purchase_add.html", context)


# -------------------------
# AJAX: SEARCH PRODUCTS
# -------------------------
@login_required
def ajax_search_products(request):
    q = request.GET.get("q", "").strip()
    if not q:
        return JsonResponse({"status": "success", "results": []})

    products = Product.objects.filter(
        Q(name__icontains=q) | Q(sku__icontains=q),
        is_active=True
    ).order_by("name")[:40]

    results = []
    for p in products:
        stock = InventoryUnit.objects.filter(product=p, status="IN_STOCK").count()
        last_purchase_item = PurchaseItem.objects.filter(product=p).order_by("-id").first()
        last_cost = last_purchase_item.unit_cost if last_purchase_item else Decimal("0.00")

        results.append({
            "id": p.id,
            "display": f"{p.name} ({p.sku})",
            "name": p.name,
            "sku": p.sku,
            "unit_type": "pcs",
            "requires_unique_unit": bool(p.requires_unique_unit),
            "last_cost": str(last_cost),
            "stock_qty": stock,
            "gst_percent": str(p.get_effective_gst_percent()),
        })

    return JsonResponse({"status": "success", "results": results})


# -------------------------
# AJAX: CHECK INVOICE NUMBER
# -------------------------
@login_required
def ajax_check_invoice_number(request):
    """
    Check if an invoice number already exists.
    Returns JSON: {"exists": true/false}
    Optional GET param: exclude_id (to exclude current purchase from check)
    """
    invoice_no = request.GET.get("invoice_no", "").strip()
    exclude_id = request.GET.get("exclude_id", "").strip()
    
    if not invoice_no:
        return JsonResponse({"exists": False})
    
    # Check if invoice number exists (excluding empty/null values)
    qs = Purchase.objects.filter(invoice_no=invoice_no).exclude(invoice_no__isnull=True).exclude(invoice_no="")
    
    if exclude_id and exclude_id.isdigit():
        qs = qs.exclude(id=int(exclude_id))
        
    exists = qs.exists()
    
    return JsonResponse({"exists": exists})


# -------------------------
# AJAX: ADD VENDOR (quick-add)
# -------------------------
@login_required
def ajax_add_vendor(request):
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=400)

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)

    name = data.get("name", "").strip()
    if not name:
        return JsonResponse({"status": "error", "message": "Vendor name required"}, status=400)

    vendor = Vendor.objects.create(
        name=name,
        company_name=data.get("company_name", "").strip(),
        phone1=data.get("phone1", "").strip(),
        gstin=data.get("gstin", "").strip(),
        opening_balance=Decimal(str(data.get("opening_balance", "0"))),
        address=data.get("address", "").strip(),
    )

    return JsonResponse({
        "status": "success",
        "vendor": {"id": vendor.id, "display": vendor.name}
    })


# -------------------------
# AJAX: ADD PRODUCT (quick-add)
# -------------------------
@login_required
def ajax_add_product(request):
    """
    Expects JSON:
    {
      name, sku, category (id), company (id), gst_percent, requires_unique_unit (bool), mrp, min_stock, description
    }
    """
    if request.method != "POST":
        return JsonResponse({"status": "error", "message": "POST required"}, status=400)

    try:
        data = json.loads(request.body.decode("utf-8"))
    except Exception:
        return JsonResponse({"status": "error", "message": "Invalid JSON"}, status=400)

    name = (data.get("name") or "").strip()
    sku = (data.get("sku") or "").strip()
    cat_id = data.get("category")
    comp_id = data.get("company")
    gst_percent = data.get("gst_percent")
    requires_unique_unit = bool(data.get("requires_unique_unit", False))

    if not name:
        return JsonResponse({"status": "error", "message": "Product name is required"}, status=400)
    if not cat_id:
        return JsonResponse({"status": "error", "message": "Category is required"}, status=400)
    if not comp_id:
        return JsonResponse({"status": "error", "message": "Company is required"}, status=400)

    try:
        category = Category.objects.get(id=cat_id)
    except Category.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Category not found"}, status=400)

    try:
        company = Company.objects.get(id=comp_id)
    except Company.DoesNotExist:
        return JsonResponse({"status": "error", "message": "Company not found"}, status=400)

    if not sku:
        # generate human SKU
        base = name.strip().upper().replace(" ", "-")[:30]
        sku = f"{base}-{Product.objects.count() + 1}"

    try:
        product = Product.objects.create(
            name=name,
            sku=sku,
            category=category,
            company=company,
            gst_percent=Decimal(str(gst_percent)) if gst_percent is not None else None,
            requires_unique_unit=requires_unique_unit,
            mrp=Decimal(str(data.get("mrp", "0.00"))),
            min_stock=int(data.get("min_stock", 0)),
            description=(data.get("description") or "").strip(),
        )
    except Exception as exc:
        return JsonResponse({"status": "error", "message": f"Failed to create product: {exc}"}, status=500)

    return JsonResponse({
        "status": "success",
        "product": {"id": product.id, "display": f"{product.name} ({product.sku})"}
    })


# -------------------------
# PURCHASE LIST
# -------------------------
@login_required
def purchase_list(request):
    """
    Display all purchases with filtering, search, and pagination.
    """
    purchases = Purchase.objects.all().select_related('vendor', 'created_by').order_by('-invoice_date', '-created_at')
    
    # Search
    search_query = request.GET.get('search', '').strip()
    if search_query:
        purchases = purchases.filter(
            Q(invoice_no__icontains=search_query) |
            Q(vendor__name__icontains=search_query) |
            Q(vendor__company_name__icontains=search_query)
        )
    
    # Filter by vendor
    vendor_id = request.GET.get('vendor', '').strip()
    if vendor_id:
        purchases = purchases.filter(vendor_id=vendor_id)
    
    # Filter by date range
    date_from = request.GET.get('date_from', '').strip()
    date_to = request.GET.get('date_to', '').strip()
    if date_from:
        try:
            purchases = purchases.filter(invoice_date__gte=date_from)
        except Exception:
            pass
    if date_to:
        try:
            purchases = purchases.filter(invoice_date__lte=date_to)
        except Exception:
            pass
    
    # Filter by payment status
    payment_status = request.GET.get('payment_status', '').strip()
    if payment_status:
        purchases = purchases.filter(payment_status=payment_status)
    
    # Filter by is_opening
    is_opening = request.GET.get('is_opening', '').strip()
    if is_opening == '1':
        purchases = purchases.filter(is_opening=True)
    elif is_opening == '0':
        purchases = purchases.filter(is_opening=False)
    
    # Pagination
    paginator = Paginator(purchases, 25)  # 25 items per page
    page_number = request.GET.get('page', 1)
    try:
        page_obj = paginator.get_page(page_number)
    except Exception:
        page_obj = paginator.get_page(1)
    
    context = {
        'page_obj': page_obj,
        'vendors': Vendor.objects.filter(is_active=True).order_by('name'),
        'search_query': search_query,
        'selected_vendor': vendor_id,
        'date_from': date_from,
        'date_to': date_to,
        'payment_status': payment_status,
        'is_opening': is_opening,
    }
    return render(request, 'akgt/purchase_list.html', context)


# -------------------------
# PURCHASE DETAIL
# -------------------------
@login_required
def purchase_view(request, pk):
    """
    View detailed purchase information.
    """
    purchase = get_object_or_404(
        Purchase.objects.select_related('vendor', 'created_by'),
        pk=pk
    )
    
    items = PurchaseItem.objects.filter(purchase=purchase).select_related('product', 'product__category', 'product__company')
    payments = PurchasePayment.objects.filter(purchase=purchase).order_by('date')
    
    context = {
        'purchase': purchase,
        'items': items,
        'payments': payments,
    }
    return render(request, 'akgt/purchase_view.html', context)


# -------------------------
# PURCHASE UPDATE
# -------------------------
@login_required
def purchase_update(request, pk):
    """
    Edit an existing purchase.
    GET: Load purchase data and render edit form
    POST: Update purchase with new data
    """
    purchase = get_object_or_404(
        Purchase.objects.select_related('vendor', 'created_by'),
        pk=pk
    )
    
    if request.method == "POST":
        # Preserve raw POST for re-render if needed
        form_data = request.POST.copy()

        # Basic validation helpers
        def bad(msg):
            messages.error(request, msg)
            context = {
                "purchase": purchase,
                "vendors": Vendor.objects.filter(is_active=True),
                "products": Product.objects.filter(is_active=True),
                "categories": Category.objects.filter(is_active=True),
                "companies": Company.objects.filter(is_active=True),
                "form_data": form_data,
                "items_data": "[]",
                "payments_data": "[]",
            }
            return render(request, "akgt/purchase_edit.html", context)

        try:
            # Input extraction
            is_opening = request.POST.get("is_opening") in ("1", "on", "true", "True")
            gst_type = request.POST.get("gst_type", "CGST_SGST")
            vendor_id = request.POST.get("vendor") or None
            vendor = Vendor.objects.filter(id=vendor_id).first() if vendor_id else None
            invoice_no = request.POST.get("invoice_no", "").strip()
            invoice_date_raw = request.POST.get("date")
            try:
                invoice_date = invoice_date_raw or timezone.now().date()
            except Exception:
                invoice_date = timezone.now().date()

            # Items arrays
            product_ids = request.POST.getlist("item_product[]")
            qtys = request.POST.getlist("item_qty[]")
            costs = request.POST.getlist("item_cost[]")
            row_indices = request.POST.getlist("row_indices[]")

            # validate arrays
            if not product_ids:
                return bad("Add at least one item.")

            if not (len(product_ids) == len(qtys) == len(costs)):
                return bad("Malformed items data. Please try again.")

            # Check invoice no uniqueness (exclude current)
            if invoice_no:
                 if Purchase.objects.filter(invoice_no=invoice_no).exclude(pk=purchase.pk).exists():
                     return bad(f"Invoice number '{invoice_no}' already exists.")

            # Begin transaction
            with transaction.atomic():
                # Delete existing items and inventory units
                for item in purchase.items.all():
                    InventoryUnit.objects.filter(purchase_item=item).delete()
                purchase.items.all().delete()
                
                # Delete existing payments
                PurchasePayment.objects.filter(purchase=purchase).delete()

                # Update purchase record
                purchase.vendor = vendor
                purchase.invoice_no = invoice_no
                purchase.invoice_date = invoice_date
                purchase.gst_type = gst_type
                purchase.is_opening = is_opening

                subtotal = Decimal("0.00")
                tax_total = Decimal("0.00")

                # iterate items
                for i, pid in enumerate(product_ids):
                    # Determine correct row index suffix for IMEIs
                    idx = row_indices[i] if row_indices and i < len(row_indices) else i
                    try:
                        product = Product.objects.get(id=pid)
                    except Product.DoesNotExist:
                        raise ValueError(f"Product (id={pid}) not found for row {i+1}")

                    # parse qty & cost
                    try:
                        qty = int(qtys[i] or 0)
                    except ValueError:
                        raise ValueError(f"Invalid qty for item {i+1}")
                    try:
                        unit_cost = Decimal(costs[i] or "0.00")
                    except Exception:
                        raise ValueError(f"Invalid cost for item {i+1}")

                    if qty <= 0:
                        raise ValueError(f"Quantity must be > 0 for item {i+1}")

                    line_total = (unit_cost * qty).quantize(Decimal("0.01"))
                    subtotal += line_total

                    gst_percent = (product.get_effective_gst_percent() or Decimal("0.00"))
                    cgst_amount, sgst_amount, igst_amount = calculate_gst(line_total, gst_percent, gst_type)
                    tax_total += (cgst_amount + sgst_amount + igst_amount)

                    # create purchase item
                    item = PurchaseItem.objects.create(
                        purchase=purchase,
                        product=product,
                        quantity=qty,
                        unit_cost=unit_cost,
                        line_total=line_total,
                        gst_percent_used=gst_percent,
                        cgst_amount=cgst_amount,
                        sgst_amount=sgst_amount,
                        igst_amount=igst_amount,
                    )

                    # INVENTORY: create InventoryUnit(s)
                    if product.requires_unique_unit:
                        imeis = request.POST.getlist(f"item_imeis_{idx}[]")
                        # If IMEIs provided, ensure count matches qty (strict)
                        if imeis and len([x for x in imeis if x.strip()]) < qty:
                            raise ValueError(f"Not enough IMEIs provided for item {i+1}. Expected {qty}.")
                        for j in range(qty):
                            unique_id = None
                            if imeis and j < len(imeis):
                                unique_id = imeis[j].strip() or None
                            InventoryUnit.objects.create(
                                product=product,
                                purchase_item=item,
                                unique_identifier=unique_id,
                                cost_price=unit_cost,
                                status="IN_STOCK",
                            )
                    else:
                        # For non-serialized: create qty number of InventoryUnit rows
                        for _ in range(qty):
                            InventoryUnit.objects.create(
                                product=product,
                                purchase_item=item,
                                cost_price=unit_cost,
                                status="IN_STOCK",
                            )

                # finalize purchase totals
                purchase.subtotal = subtotal.quantize(Decimal("0.01"))
                purchase.tax_total = tax_total.quantize(Decimal("0.01"))
                purchase.grand_total = (purchase.subtotal + purchase.tax_total).quantize(Decimal("0.01"))
                purchase.save()

                # PAYMENTS (only for non-opening)
                if not is_opening:
                    p_dates = request.POST.getlist("payment_date[]")
                    p_methods = request.POST.getlist("payment_method[]")
                    p_amounts = request.POST.getlist("payment_amount[]")
                    p_notes = request.POST.getlist("payment_note[]")

                    # iterate parallel lists (safely)
                    for d, m, a, n in zip_longest(p_dates, p_methods, p_amounts, p_notes, fillvalue=""):
                        try:
                            amt = Decimal(a or "0")
                        except Exception:
                            amt = Decimal("0")
                        if amt > 0:
                            pd = d or timezone.now().date()
                            PurchasePayment.objects.create(
                                purchase=purchase,
                                date=pd,
                                method=m or "cash",
                                amount=amt,
                                reference=n or "",
                            )

                # success
                messages.success(request, "Purchase updated successfully.")
                return redirect('akgt:purchase_view', pk=purchase.id)

        except Exception as exc:
            # preserve data and show friendly message
            messages.error(request, f"Error updating purchase: {str(exc)}")
            context = {
                "purchase": purchase,
                "vendors": Vendor.objects.filter(is_active=True),
                "products": Product.objects.filter(is_active=True),
                "categories": Category.objects.filter(is_active=True),
                "companies": Company.objects.filter(is_active=True),
                "form_data": form_data,
            }
            return render(request, "akgt/purchase_edit.html", context)

    # GET - Load existing purchase data
    items = PurchaseItem.objects.filter(purchase=purchase).select_related('product')
    payments = PurchasePayment.objects.filter(purchase=purchase).order_by('date')
    
    # Prepare items data for template
    items_data = []
    for item in items:
        # Get IMEIs for this item
        imeis = []
        units = InventoryUnit.objects.filter(purchase_item=item)
        for unit in units:
            if unit.unique_identifier:
                imeis.append(unit.unique_identifier)
        
        items_data.append({
            'product_id': item.product.id,
            'product_name': item.product.name,
            'product_sku': item.product.sku,
            'display': f"{item.product.name} ({item.product.sku})",
            'quantity': item.quantity,
            'unit_cost': str(item.unit_cost),
            'gst_percent': str(item.gst_percent_used),
            'requires_unique_unit': item.product.requires_unique_unit,
            'imeis': imeis,
            'stock_qty': InventoryUnit.objects.filter(product=item.product, status="IN_STOCK").count(),
        })
    
    # Prepare payments data for template
    payments_data = []
    for payment in payments:
        payments_data.append({
            'date': payment.date.strftime('%Y-%m-%d') if payment.date else '',
            'method': payment.method,
            'amount': str(payment.amount),
            'reference': payment.reference,
        })
    
    context = {
        "purchase": purchase,
        "vendors": Vendor.objects.filter(is_active=True),
        "products": Product.objects.filter(is_active=True),
        "categories": Category.objects.filter(is_active=True),
        "companies": Company.objects.filter(is_active=True),
        "items_data": json.dumps(items_data),
        "payments_data": json.dumps(payments_data),
    }
    return render(request, "akgt/purchase_edit.html", context)


# -------------------------
# PURCHASE DELETE
# -------------------------
@login_required
def purchase_delete(request, pk):
    """
    Delete a purchase (with confirmation).
    """
    purchase = get_object_or_404(Purchase, pk=pk)
    
    if request.method == 'POST':
        try:
            with transaction.atomic():
                # Delete related inventory units
                for item in purchase.items.all():
                    InventoryUnit.objects.filter(purchase_item=item).delete()
                
                # Delete purchase (cascade will handle items and payments)
                purchase.delete()
                
                messages.success(request, f'Purchase #{purchase.id} deleted successfully.')
                return redirect('akgt:purchase_list')
        except Exception as e:
            messages.error(request, f'Error deleting purchase: {str(e)}')
            return redirect('akgt:purchase_detail', pk=pk)
    
    context = {'purchase': purchase}
    return render(request, 'akgt/purchase_delete_confirm.html', context)


# -------------------------
# AJAX: PURCHASE STATS (for dashboard)
# -------------------------
@login_required
def ajax_purchase_stats(request):
    """
    Return purchase statistics for dashboard or analytics.
    """
    from django.db.models import Sum, Count
    from datetime import datetime, timedelta
    
    today = timezone.now().date()
    
    # Today's purchases
    today_purchases = Purchase.objects.filter(invoice_date=today).aggregate(
        total=Sum('grand_total'),
        count=Count('id')
    )
    
    # This month's purchases
    month_start = today.replace(day=1)
    month_purchases = Purchase.objects.filter(invoice_date__gte=month_start).aggregate(
        total=Sum('grand_total'),
        count=Count('id')
    )
    
    # Pending payments
    pending = Purchase.objects.filter(payment_status__in=['unpaid', 'partial']).aggregate(
        total=Sum('grand_total'),
        count=Count('id')
    )
    
    # Total unpaid amount
    unpaid_amount = Decimal('0.00')
    for purchase in Purchase.objects.filter(payment_status__in=['unpaid', 'partial']):
        paid = PurchasePayment.objects.filter(purchase=purchase).aggregate(Sum('amount'))['amount__sum'] or Decimal('0')
        unpaid_amount += (purchase.grand_total - paid)
    
    return JsonResponse({
        'status': 'success',
        'today': {
            'total': str(today_purchases['total'] or 0),
            'count': today_purchases['count'] or 0,
        },
        'month': {
            'total': str(month_purchases['total'] or 0),
            'count': month_purchases['count'] or 0,
        },
        'pending': {
            'total': str(pending['total'] or 0),
            'count': pending['count'] or 0,
            'unpaid_amount': str(unpaid_amount),
        }
    })