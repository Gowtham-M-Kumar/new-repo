# Invoice Number Uniqueness Validation - Implementation Summary

## Overview
Implemented real-time invoice number uniqueness validation for the Purchase Add page with AJAX checking, visual feedback, and button state management.

## Changes Made

### 1. Database Model (`akgt/models.py`)
- **Modified**: `Purchase.invoice_no` field
- **Change**: Added `unique=True` and `null=True` constraints
- **Purpose**: Enforce database-level uniqueness while allowing blank/null values for opening stock entries

```python
invoice_no = models.CharField(max_length=100, blank=True, unique=True, null=True)
```

### 2. Backend View (`akgt/views.py`)
- **Added**: New AJAX endpoint `ajax_check_invoice_number()`
- **Location**: After `ajax_search_products()` function
- **Functionality**: 
  - Accepts `invoice_no` as GET parameter
  - Returns JSON: `{"exists": true/false}`
  - Excludes empty/null values from uniqueness check

### 3. URL Routing (`akgt/urls.py`)
- **Added**: New URL pattern
```python
path("ajax/check-invoice-number/", views.ajax_check_invoice_number, name="ajax_check_invoice_number")
```

### 4. Template (`akgt/templates/akgt/purchase_add.html`)

#### HTML Changes:
- **Added**: `id="invoiceNoInput"` to invoice number input field
- **Purpose**: Enable JavaScript targeting

#### JavaScript Changes:
- **Added**: Complete invoice validation system with:
  - Real-time AJAX checking (debounced to 500ms)
  - Visual feedback:
    - ❌ Red border + red shadow when duplicate detected
    - ✅ Green border + green shadow when unique (auto-clears after 2s)
  - Button state management:
    - Disables all save buttons when duplicate detected
    - Re-enables when invoice number is changed to unique value
  - User notifications:
    - SweetAlert popup if available
    - Fallback to browser `alert()` if SweetAlert not loaded
  - Empty invoice numbers are allowed (optional field)

### 5. Database Migration
- **Created**: `akgt/migrations/0009_alter_purchase_invoice_no.py`
- **Applied**: Successfully migrated database schema

## User Experience Flow

1. **User types invoice number** → JavaScript debounces input (500ms delay)
2. **AJAX request sent** → Backend checks if invoice number exists
3. **If duplicate found**:
   - Input field shows red border
   - SweetAlert/alert popup appears
   - All save buttons disabled
   - User must change invoice number
4. **If unique**:
   - Input field shows green border (briefly)
   - All save buttons remain enabled
   - User can proceed
5. **If empty**:
   - No validation (optional field)
   - Buttons remain enabled

## Technical Features

✅ **No template logic**: All validation in JavaScript/Django view  
✅ **Debounced AJAX**: Prevents excessive server requests  
✅ **Fail-open design**: On AJAX error, allows submission  
✅ **Professional UX**: Visual feedback + clear error messages  
✅ **Database-enforced**: Unique constraint prevents duplicates at DB level  
✅ **Null-safe**: Allows multiple blank invoice numbers for opening stock  

## Testing Checklist

- [ ] Try entering a duplicate invoice number
- [ ] Verify red border appears
- [ ] Verify popup alert shows
- [ ] Verify save buttons are disabled
- [ ] Change to unique invoice number
- [ ] Verify green border appears briefly
- [ ] Verify save buttons are re-enabled
- [ ] Leave invoice number blank
- [ ] Verify no validation occurs
- [ ] Verify save buttons remain enabled
- [ ] Submit form with unique invoice number
- [ ] Verify purchase is created successfully

## Notes

- The lint errors shown in the IDE are false positives from JavaScript linter trying to parse Django template syntax (line 469). They do not affect functionality.
- Invoice numbers can be left blank (optional field)
- The validation is case-sensitive
- WeasyPrint warnings during migration are unrelated and can be ignored
