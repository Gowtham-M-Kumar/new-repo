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
from django.db import transaction

from .models import *

# Create your views here.
@login_required
def dashboard(request):
    return render(request, 'akgt/dashboard.html')