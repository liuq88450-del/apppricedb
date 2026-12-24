# Shopify app pricing data — verified, dated, machine-readable

Every plan band, overage rate and billing rule in this repository was read from the
vendor's own pricing page, and each record carries the date it was checked. The site
that publishes the same data with worked cost tables is **[apppricedb.com](https://apppricedb.com/)**.

**Read it as a report:** [2026 Shopify App Pricing Report](https://apppricedb.com/report/2026-shopify-app-pricing/) — 32 apps, 62 billing rules, 114 checked answers (PDF, JSON, CSV).

**AI search visibility check:** 20 buyer-style questions put to Google Gemini, a one-page report showing what the AI says about your brand and competitors, and 3 fixes. [Order on Fiverr →](https://www.fiverr.com/apppricedb/run-an-ai-search-visibility-geo-and-aeo-audit-for-your-brand)

## What is in here

| Path | What it holds |
| --- | --- |
| `data/apps.json` | One record per app: category, billing unit, plans with prices and what each includes, notes on the fees the plan fee hides, the vendor's pricing URL, and the date we checked it. 32 apps. |
| `data/rules.json` | The billing rules behind the bills: volume bands, metered add-ons, overage rates, annual discounts, minimum spends, trial patterns. 62 rules. |
| `data/answers.json` | Dated answers to the questions merchants ask. 114 answers. |
| `data/price-changes.json` | Dated log of what changed at each vendor, including changes that were **our own corrections**. |

The same files are served over HTTP with CORS enabled and no key:
`https://apppricedb.com/data/apps.json` — documentation at <https://apppricedb.com/api/>.

```js
const res = await fetch("https://apppricedb.com/data/apps.json");
const data = await res.json();
console.log(data.apps.gorgias.checked, data.apps.gorgias.plans.length);
```

## Rules this data keeps

- **An empty field means the vendor did not state it**, not that the answer is zero.
- **Where a vendor stops publishing a price, the value says quote.** We do not extrapolate an enterprise rate.
- **Money is in the currency the vendor publishes.** We do not convert it.
- **Plan fee and meter are separate facts.** An included allowance and its overage rate are different fields on purpose.
- **Every record carries a checked date.** A record without one is a record you should not trust.

One reading trap worth knowing: some vendors ship their price ladder inside the pricing
slider's JavaScript rather than the page text (LoyaltyLion is one). Reading the HTML alone
shows only the default tier and can make published steps look unpublished.

## Licence and credit

Data is published under **CC BY 4.0**. Reuse it, including commercially, with a visible
credit and a link to <https://apppricedb.com/>.

Suggested citation: *AppPriceDB (2026). Shopify app pricing data set. https://apppricedb.com/*

## Corrections

We publish our own mistakes. The public log is at <https://apppricedb.com/corrections/>,
and `data/price-changes.json` carries the same entries. If a figure here is wrong, open an
issue with the vendor page that shows the right one.

## What this is not

Not a price list for negotiating, not a forecast, and not a substitute for your invoice.
Where a vendor bills by usage, the only authority on your bill is the bill.
