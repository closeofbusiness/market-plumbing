#!/usr/bin/env python3
"""Build docs/assets/data.js, the numbers behind the charts on docs/index.html, from committed CSV files only.

  python3 bin/build_page_data.py          # no network; asserts that headline sums match the page's text

Every series is read from the file named in its `csv` field, so a reader can check any point. Rounding is for size only.
Company figures in `ai` are the ones stated and sourced in section 04 of the page (company filings).
"""
import collections
import csv
import datetime as dt
import json
import os

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))


def rows(p):
    with open(p, encoding='utf-8') as f:
        return list(csv.DictReader(l for l in f if not l.startswith('#')))


def num(x):
    return float(x) if x not in ('', None) else None


def weekly(pairs):
    """Last observation of each ISO week: {(year, week): (date, value)}."""
    o = {}
    for d, v in sorted(pairs):
        o[dt.date.fromisoformat(d).isocalendar()[:2]] = (d, v)
    return o


D = {}

# 1. price = earnings x multiple, monthly, December 2014 = 100
p = '_research/2026-09-12-P2c-monthly_series.csv'
m = [r for r in rows(p) if r['year_month'] >= '2014-12' and r['E']]
b = m[0]
D['spx'] = dict(csv=p, x=[r['year_month'] for r in m],
                price=[round(100 * num(r['P']) / num(b['P']), 1) for r in m],
                eps=[round(100 * num(r['E']) / num(b['E']), 1) for r in m],
                pe=[round(100 * num(r['PE_trailing']) / num(b['PE_trailing']), 1) for r in m])
assert D['spx']['x'][0] == '2014-12' and D['spx']['x'][-1] == '2026-06'

# 2. US 10-year: real yield and breakeven, monthly averages
m = [r for r in rows(p) if r['real_yield_pct'] and r['breakeven_inflation_pct']]
D['ust10'] = dict(csv=p, x=[r['year_month'] for r in m],
                  real=[round(num(r['real_yield_pct']), 2) for r in m],
                  be=[round(num(r['breakeven_inflation_pct']), 2) for r in m])

# 3 and 4. equity issued, and equity bought by ETFs and mutual funds (Z.1)
p = 'data/z1_equity_netbuyers/netbuyers_quarterly_2026Q2.csv'
z = collections.defaultdict(dict)
for r in rows(p):
    z[(r['sector'], r['role'])][r['quarter']] = num(r['flow_bn']) or 0.0
q = sorted(z[('All sectors', 'total')])
etf, nfc = z[('Exchange-traded funds', 'issuer_detail')], z[('Nonfinancial corporate business', 'issuer')]
eb, mf = z[('Exchange-traded funds', 'holder')], z[('Mutual funds', 'holder')]
w = [k for k in q if k >= '2024']
assert abs(sum(etf[k] for k in w) - 3603.8) < .1 and abs(sum(nfc[k] for k in w) + 540.7) < .1
assert abs(sum(eb[k] for k in w) - 2460.9) < .1 and abs(sum(mf[k] for k in w) + 2009.0) < .1
D['issue'] = dict(csv=p, x=q, etf=[round(etf[k], 1) for k in q], nfc=[round(nfc[k], 1) for k in q])


def cum(s):
    t, o = 0, []
    for k in q:
        t += s[k]
        o.append(round(t, 1))
    return o


D['rotate'] = dict(csv=p, x=q, etf=cum(eb), mf=cum(mf))

# 5. swap spreads, weekly (last trading day of the week with a reading)
by = collections.defaultdict(list)
for y in (2024, 2025, 2026):
    for r in rows('data/swap_tape/ledger_%d.csv' % y):
        if r['measure'] == 'swap_spread' and r['spread_quoted_bp'] and r['status'] == 'ok':
            by[r['tenor_y']].append((r['date_utc'], round(num(r['spread_quoted_bp']), 1)))
wk = {t: weekly(s) for t, s in by.items()}
keys = sorted(wk['10'])
D['swap'] = dict(csv='data/swap_tape/ledger_2026.csv', x=[wk['10'][k][0] for k in keys])
for t in ('2', '5', '10', '30'):
    D['swap']['t' + t] = [wk[t][k][1] if k in wk[t] else None for k in keys]

# 6. the Fed's reverse repo against sponsored repo, weekly
a = weekly([(r['as_of'], num(r['value'])) for r in rows('data/history/fed_on_rrp_bn.csv')])
c = weekly([(r['as_of'], num(r['value'])) for r in rows('data/history/ficc_sponsored_total_bn.csv')])
keys = sorted(k for k in set(a) & set(c) if c[k][0] >= '2021-10')  # the first row, 3 Sep 2021, is a 0.1 start-up value
D['repo'] = dict(csv='data/history/ficc_sponsored_total_bn.csv', x=[c[k][0] for k in keys],
                 rrp=[round(a[k][1]) for k in keys], spon=[round(c[k][1]) for k in keys])

# 7. Treasury futures, net position in face value, six contracts
FACE = {'042601': 200000, '044601': 100000, '043602': 100000, '043607': 100000, '020601': 100000, '020604': 100000}
p = 'data/cftc_tff/raw_tff_futonly_treasury.csv'
f = collections.defaultdict(lambda: [0, 0, 0])
for r in rows(p):
    k, u = f[r['report_date']], FACE[r['code']] / 1e9
    k[0] += (int(r['lev_long']) - int(r['lev_short'])) * u
    k[1] += (int(r['am_long']) - int(r['am_short'])) * u
    k[2] += 1
x = sorted(d for d in f if f[d][2] == 6)
D['tff'] = dict(csv=p, x=x, lev=[round(f[d][0], 1) for d in x], am=[round(f[d][1], 1) for d in x])
i = x.index('2026-11-17')
assert D['tff']['lev'][i] == -864.3 and D['tff']['am'][i] == 1169.9  # data/history/cftc_tff_all6_*_net_notional_bn.csv

# 8. US crude oil stocks, weekly, million barrels
p = 'data/crude/us_weekly_ledger.csv'
r8 = [r for r in rows(p) if r['comm_stocks_kb'] and r['spr_kb']]
D['crude'] = dict(csv=p, x=[r['week_end'] for r in r8],
                  comm=[round(num(r['comm_stocks_kb']) / 1000, 2) for r in r8],
                  spr=[round(num(r['spr_kb']) / 1000, 2) for r in r8])

# 9. the November 2026 sell-off: change in net futures position by trader class, 10 to 24 November
p = 'data/selloff_positioning/results.csv'
cl = [('lev_money', 'Leveraged funds'), ('asset_mgr', 'Asset managers'), ('dealer', 'Dealers'),
      ('other_rept', 'Other large traders'), ('nonrept', 'Small traders')]
g = {(r['code'], r['class']): int(float(r['change'])) for r in rows(p)
     if r['window'] == 'primary' and r['field'] == 'net'}
D['sell'] = dict(csv=p, cls=[n for _, n in cl], spx=[g[('13874A', k)] for k, _ in cl],
                 ndx=[g[('209742', k)] for k, _ in cl])
assert sum(D['sell']['spx']) == 0 and sum(D['sell']['ndx']) == 0  # futures net to zero across all classes

# 10. company figures as stated in section 04 of the page
D['ai'] = dict(csv='_research/2026-11-07-Q3-Leases-And-Bonds-Score.md',
               firms=['Microsoft', 'Meta', 'Alphabet', 'Oracle', 'Amazon'], free=[60, 29, 20, -29, -47])

with open('docs/assets/data.js', 'w', encoding='utf-8') as o:
    o.write('/* built by bin/build_page_data.py from the file named in each "csv" field; do not edit by hand */\nwindow.MP=')
    json.dump(D, o, separators=(',', ':'))
    o.write(';\n')
for k, v in D.items():
    xs = v.get('x') or v.get('cls') or v.get('firms')
    print('%-7s %5d  %s  %s' % (k, len(xs), xs[0], xs[-1]))
