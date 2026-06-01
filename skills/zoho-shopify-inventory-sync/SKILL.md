---
name: zoho-shopify-inventory-sync
description: "Plan, configure, audit, and troubleshoot Zoho Inventory and Shopify product, variant, stock, order, customer, warehouse, and location synchronization. Use when the user asks about Zoho Inventory Shopify integration, inventory sync direction, Shopify as storefront/POS channel, product catalog sync, stock drift, order sync, or source-of-truth decisions."
---

# Zoho Shopify Inventory Sync

Use this skill for software-side inventory integration between Zoho Inventory and Shopify. Prefer the native Zoho Inventory Shopify integration before custom sync logic.

Do not enable sync, change source-of-truth direction, overwrite stock, or connect a live Shopify store without explicit approval.

## Workflow

1. Identify source of truth:
   - Shopify storefront-first
   - Zoho Inventory operations-first
   - hybrid with explicit ownership
2. Inspect setup:
   - Zoho Inventory org, warehouses, items, SKUs, opening stock
   - Shopify store, products, variants, locations, inventory tracking
   - native Zoho Inventory Shopify integration status
3. Decide sync ownership:
   - product creation/update direction
   - inventory quantity direction
   - order import direction
   - customer import direction
   - tax/shipping handling
4. Check SKU matching and conflicts.
5. Produce a sync plan and approval summary before changes.

## Output

```text
Inventory sync plan:
- Source of truth:
- Product sync direction:
- Stock sync direction:
- Warehouses/locations:
- Orders/customers:
- SKU matching:
- Conflict policy:
- Risks:
- Next action:
```

Use Zoho Inventory API and Shopify Admin API for reconciliation and custom one-off fixes. Do not hand-roll ongoing sync unless native integration cannot support the required behavior.

