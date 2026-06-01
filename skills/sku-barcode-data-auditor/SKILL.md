---
name: sku-barcode-data-auditor
description: "Audit and prepare product SKU, barcode, QR code, variant, and label data for Zoho Inventory, Shopify, and POS workflows. Use when the user asks to clean SKUs, generate barcodes, check barcode uniqueness, prepare product labels, map Shopify variants to Zoho items, or make inventory data scanner-ready."
---

# SKU Barcode Data Auditor

Use this skill for product identifier hygiene. Treat SKU/barcode correctness as a prerequisite for POS, scanner, label, and inventory sync work.

Do not bulk-change SKU or barcode values without explicit approval.

## Workflow

1. Export or read product/item data from Zoho Inventory and/or Shopify.
2. Check:
   - every sellable item/variant has a SKU
   - barcode values exist where labels/scanners are needed
   - SKU uniqueness
   - barcode uniqueness
   - variant-to-item mapping
   - invalid characters or whitespace
   - duplicate or missing labels
3. Recommend barcode strategy:
   - use existing manufacturer UPC/EAN when present
   - use internal SKU as barcode when appropriate
   - generate internal barcode values only with owner approval
4. Produce an audit report and proposed fix file.

## Output

```text
SKU/barcode audit:
- Total items/variants:
- Missing SKUs:
- Missing barcodes:
- Duplicate SKUs:
- Duplicate barcodes:
- Variant mapping issues:
- Proposed fixes:
- Approval needed:
```

Zoho Inventory can use SKU/barcode values for scanning and barcode/QR generation. Exact print output depends on label size, browser print settings, and printer driver.

