# Rental Property Deal Analyzer (Section 8 FMR & Cash Flow Verdict)

Paste the numbers for a rental property and get a clear verdict on whether it meets **your** investment criteria. The tool compares a **market-rent** scenario with an optional **Section 8 (HUD Fair Market Rent)** scenario side by side. It runs fully offline: no scraping, no logins, no external data calls.

## What it does

For each rent scenario it calculates:

- Monthly mortgage payment (standard amortization; 0% interest supported)
- Net operating income (NOI) after vacancy, property tax, insurance, HOA, maintenance, management, CapEx and other expenses
- Monthly and annual cash flow after debt service
- Cap rate, cash-on-cash return, DSCR (for financed deals) and rent-to-price ratio (the 1% rule)
- A verdict against your thresholds:
  - **PASS**: every metric meets your minimum.
  - **NEAR-MISS**: at least one metric misses, but every metric is within 80% of its minimum.
  - **FAIL**: at least one metric is below 80% of its minimum.

Section 8 FMR is entered by you (look it up on the HUD website for the unit size and ZIP code). The Section 8 rent is `FMR x payment standard %`, since housing authorities typically set 90-110% of FMR.

## Input example

```json
{
  "purchasePrice": 150000,
  "downPaymentPct": 20,
  "interestRatePct": 7,
  "marketRent": 1500,
  "sectionEightFmr": 1650,
  "paymentStandardPct": 100,
  "annualPropertyTax": 1800,
  "annualInsurance": 900,
  "minCashOnCashPct": 8,
  "minCapRatePct": 6,
  "minDscr": 1.2,
  "minMonthlyCashFlow": 200
}
```

## Output example

One row per scenario:

```json
{
  "scenario": "Section 8 FMR",
  "monthlyRent": 1650.0,
  "monthlyMortgage": 798.36,
  "noiMonthly": 1113.5,
  "monthlyCashFlow": 315.14,
  "capRatePct": 8.91,
  "cashOnCashPct": 9.7,
  "dscr": 1.39,
  "verdict": "PASS",
  "failedCriteria": [],
  "summary": "Section 8 FMR: PASS, cash flow $315.14/mo"
}
```

(Figures above are illustrative.)

## Pricing

US$0.01 per deal analyzed (one run = one event, regardless of the number of scenarios).

## Limits and notes

- The tool does not look up FMR, rents, taxes or prices. You supply the numbers.
- Cap rate uses purchase price (not including rehab); cash-on-cash uses down payment + closing costs + rehab as cash invested.
- Management fee applies to collected rent (after vacancy); maintenance and CapEx apply to gross rent.
- The verdict is a screening aid based on your own thresholds, not financial advice. It is not the DoorVault IDEAL scoring rubric.
- Section 8 scenarios ignore program-specific costs such as inspection delays and rent-reasonableness caps.

## Credits

Built from standard, public real estate formulas (mortgage amortization, NOI, cap rate, cash-on-cash, DSCR). No third-party library is used, so there is no upstream project or license to credit. Not affiliated with DoorVault or HUD.


---
**Hosted version:** [Apify Store](https://apify.com/chun_yung_lo/rental-property-deal-analyzer) · **Docs:** [https://chunyunglo.github.io/afw-tools/rental-property-deal-analyzer/](https://chunyunglo.github.io/afw-tools/rental-property-deal-analyzer/)
