---
name: pos-barcode-scanner-setup
description: "Plan, configure, and test barcode scanners for Shopify POS, Zoho Inventory, and retail inventory workflows. Use when the user asks about scanner compatibility, Bluetooth/USB scanner setup, scan suffixes, testing scanner input, or POS item lookup by barcode/SKU."
---

# POS Barcode Scanner Setup

Use this skill for barcode scanner setup and testing. Most scanners behave like keyboard input; platform support still depends on Shopify POS, device, OS, and scanner model.

Do not claim a scanner is verified unless it has been physically connected and tested. Without hardware, mark results as documentation-based.

## Workflow

1. Identify platform:
   - Shopify POS
   - Zoho Inventory
   - browser/admin inventory screen
2. Identify hardware:
   - scanner model
   - Bluetooth, USB, or integrated
   - POS device/tablet/phone
3. Check official compatibility docs where available.
4. Configure:
   - pair/connect scanner
   - set suffix to Enter/Return when needed
   - confirm barcode symbology support
5. Test scanning into:
   - plain text field
   - item search
   - POS cart

## Test Script

```text
Scanner test:
1. Open a plain text field.
2. Scan sample label.
3. Confirm raw scanned value:
4. Open POS item search.
5. Scan same label.
6. Confirm matching product:
7. Add product to cart/order:
8. Mark pass/fail:
```

