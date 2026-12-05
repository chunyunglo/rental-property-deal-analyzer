import math


def _num(data, key, default=None, lo=None, hi=None, required=False):
    v = data.get(key)
    if v is None or v == '':
        if required:
            raise ValueError(f'{key} is required')
        return default
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        raise ValueError(f'{key} must be a number')
    v = float(v)
    if not math.isfinite(v):
        raise ValueError(f'{key} must be a finite number')
    if lo is not None and v < lo:
        raise ValueError(f'{key} must be at least {lo}')
    if hi is not None and v > hi:
        raise ValueError(f'{key} must be at most {hi}')
    return v


def _scenario(name, rent, vac, c):
    effective = rent * (1 - vac / 100.0)
    opex = (c['tax'] / 12.0 + c['ins'] / 12.0 + c['hoa'] + c['other']
            + effective * c['mgmt'] / 100.0
            + rent * c['maint'] / 100.0
            + rent * c['capex'] / 100.0)
    noi = effective - opex
    cash_flow = noi - c['mortgage']
    annual_cf = cash_flow * 12
    cap = noi * 12 / c['price'] * 100
    coc = annual_cf / c['cash_in'] * 100 if c['cash_in'] > 0 else None
    dscr = noi / c['mortgage'] if c['mortgage'] > 0 else None
    rule = rent / (c['price'] + c['rehab']) * 100
    checks = [
        ('cashOnCashPct', coc, c['min_coc']),
        ('capRatePct', cap, c['min_cap']),
        ('dscr', dscr, c['min_dscr']),
        ('monthlyCashFlow', cash_flow, c['min_cf']),
    ]
    failed = []
    near = True
    for label, val, th in checks:
        if val is None:
            continue
        if val < th:
            failed.append(label)
            if val < 0.8 * th:
                near = False
    if not failed:
        verdict = 'PASS'
    elif near:
        verdict = 'NEAR-MISS'
    else:
        verdict = 'FAIL'
    r = lambda x: None if x is None else round(x, 2)
    return {
        'scenario': name,
        'monthlyRent': r(rent),
        'vacancyPct': r(vac),
        'monthlyMortgage': r(c['mortgage']),
        'noiMonthly': r(noi),
        'monthlyCashFlow': r(cash_flow),
        'annualCashFlow': r(annual_cf),
        'capRatePct': r(cap),
        'cashOnCashPct': r(coc),
        'dscr': r(dscr),
        'rentToPricePct': r(rule),
        'cashInvested': r(c['cash_in']),
        'verdict': verdict,
        'failedCriteria': failed,
        'summary': f'{name}: {verdict}, cash flow ${cash_flow:,.2f}/mo',
    }


def run(data: dict) -> list[dict]:
    if not isinstance(data, dict):
        raise ValueError('input must be an object')
    price = _num(data, 'purchasePrice', lo=1, hi=1e9, required=True)
    dp = _num(data, 'downPaymentPct', 20.0, 0, 100)
    rate = _num(data, 'interestRatePct', 7.0, 0, 50)
    years = _num(data, 'loanTermYears', 30.0, 1, 50)
    closing_pct = _num(data, 'closingCostPct', 3.0, 0, 50)
    rehab = _num(data, 'rehabCost', 0.0, 0, 1e9)
    rent = _num(data, 'marketRent', lo=0, hi=1e6, required=True)
    fmr = _num(data, 'sectionEightFmr', None, 0, 1e6)
    std = _num(data, 'paymentStandardPct', 100.0, 1, 300)
    vac = _num(data, 'vacancyPct', 5.0, 0, 100)
    vac8 = _num(data, 'sectionEightVacancyPct', None, 0, 100)
    if vac8 is None:
        vac8 = vac
    c = {
        'price': price,
        'rehab': rehab,
        'tax': _num(data, 'annualPropertyTax', 0.0, 0, 1e8),
        'ins': _num(data, 'annualInsurance', 0.0, 0, 1e8),
        'hoa': _num(data, 'monthlyHoa', 0.0, 0, 1e6),
        'other': _num(data, 'otherMonthlyExpenses', 0.0, 0, 1e6),
        'maint': _num(data, 'maintenancePct', 5.0, 0, 100),
        'mgmt': _num(data, 'managementPct', 8.0, 0, 100),
        'capex': _num(data, 'capexPct', 5.0, 0, 100),
        'min_coc': _num(data, 'minCashOnCashPct', 8.0, -100, 1000),
        'min_cap': _num(data, 'minCapRatePct', 6.0, -100, 1000),
        'min_dscr': _num(data, 'minDscr', 1.2, 0, 100),
        'min_cf': _num(data, 'minMonthlyCashFlow', 200.0, -1e6, 1e6),
    }
    down = price * dp / 100.0
    loan = price - down
    n = int(round(years)) * 12
    mr = rate / 1200.0
    if loan <= 0:
        mortgage = 0.0
    elif mr == 0:
        mortgage = loan / n
    else:
        mortgage = loan * mr / (1 - (1 + mr) ** (-n))
    c['mortgage'] = mortgage
    c['cash_in'] = down + price * closing_pct / 100.0 + rehab
    rows = [_scenario('Market rent', rent, vac, c)]
    if fmr is not None:
        rows.append(_scenario('Section 8 FMR', fmr * std / 100.0, vac8, c))
    return rows
