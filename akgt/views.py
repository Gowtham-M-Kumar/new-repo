from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Sum, Count, Prefetch
from decimal import Decimal
import json
from datetime import date, timedelta
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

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




