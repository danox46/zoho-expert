---
name: pos-label-printer-setup
description: "Plan, configure, and test barcode label printers for Zoho Inventory, Shopify products, and POS inventory workflows. Use when the user asks about label printer setup, barcode label sizes, product label printing, printer drivers, print alignment, or scanner-readable label tests."
---

# POS Label Printer Setup

Use this skill for barcode/QR label printing. Exact setup depends on printer model, driver, label size, browser print settings, and the source system's label generator.

Do not claim labels are verified unless a physical print and scan test passed.

## Workflow

1. Identify label source:
   - Zoho Inventory barcode/QR labels
   - Shopify product/variant labels
   - third-party label app
2. Identify printer:
   - model
   - connection type
   - driver/software
   - label dimensions
3. Confirm product data readiness:
   - SKU/barcode exists
   - barcode value length/symbology is compatible
4. Configure print settings:
   - page size
   - margins
   - scaling at 100%
   - orientation
5. Print sample labels and scan them.

## Output

```text
Label printer readiness:
- Label source:
- Printer model:
- Label size:
- Driver/software:
- Test product:
- Printed sample:
- Scanner-readable:
- Alignment issues:
- Next fix:
```

