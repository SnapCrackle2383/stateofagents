"""Build the State of Agents page. Follows DESIGN.md. Writes dist/embed.html and dist/preview.html."""
import html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from data import *

HERE = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(HERE, '..', 'dist')
C = dict(graphite='#2B2B2B', g2='#5E5E58', pencil='#9A9A94', rule='#DCDCD5', ledger='#2F6B4F', correction='#C8352B', paper='#F7F7F4')
def e(x):
    return html.escape(str(x), quote=False).replace('"', '&quot;')



def fig(x):
    x = e(str(x))
    return '<span class="fig">' + re.sub(r'([.,:])', r'<span class="p">\1</span>', x) + '</span>'




# ---------- chart primitives (inline SVG, DESIGN.md section 6) ----------
def svg(w, h, body, label, cls):
    return (f'<svg class="{cls}" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{e(label)}">'
            + ''.join(body) + '</svg>')


def t(x, y, s, size=13, fill=None, anchor='start', weight=500):
    """SVG text. Defaults (size 13/12, weight 500, graphite-2, start) come from CSS and are omitted."""
    a = f'<text x="{x:.1f}" y="{y:.1f}"'.replace('.0"', '"')
    if size not in (12, 13):
        a += f' font-size="{size}"'
    if weight != 500:
        a += f' font-weight="{weight}"'
    if fill and fill != C['g2']:
        a += f' fill="{fill}"'
    if anchor != 'start':
        a += f' text-anchor="{anchor}"'
    return a + f'>{e(str(s))}</text>'


def hbars(rows, W, label, fmt, maxv=None, lw=None, bar=18, gap=14, ref=None):
    """rows: (label, value, colour). Labels above bars on mobile widths, left on desktop."""
    mobile = W < 500
    fs = 12 if mobile else 13
    maxv = maxv or max(r[1] for r in rows)
    lw = 0 if mobile else (lw or 230)
    vw = 84
    pw = W - lw - vw
    o, y = [], 0
    for lab, v, col in rows:
        if mobile:
            o.append(t(0, y + 12, lab, fs, C['graphite']))
            y += 18
            by = y
        else:
            by = y
            o.append(t(0, by + bar / 2 + 4.5, lab, fs, C['graphite']))
        w = max(pw * v / maxv, 1.5)
        o.append(f'<rect x="{lw}" y="{by}" width="{w:.1f}" height="{bar}" fill="{col}"/>')
        o.append(t(lw + w + 8, by + bar / 2 + 4.5, fmt(v), fs, C['graphite'], weight=600))
        y = by + bar + gap
    if ref is not None:
        x = lw + pw * ref / maxv
        o.insert(0, f'<line x1="{x:.1f}" x2="{x:.1f}" y1="-4" y2="{y - gap + 4}" stroke="{C["pencil"]}" stroke-width="1" stroke-dasharray="2 3"/>')
    return svg(W, y - gap + 6, o, label, 'm' if mobile else 'd')


def columns(labels, series, W, H, label, ymax, yticks, yfmt, xlab_every=1, short=None):
    """Stacked columns. series: list of (values, colour, mode) where mode is 'fill' or 'outline'."""
    mobile = W < 500
    fs = 12 if mobile else 13
    L, B, T = (34 if mobile else 44), (36 if short else 22), 8
    pw, ph = W - L, H - B - T
    n = len(labels)
    slot = pw / n
    bw = slot * (0.62 if mobile else 0.66)
    o = []
    for v in yticks:
        y = T + ph - ph * v / ymax
        if v:
            o.append(f'<line x1="{L}" x2="{W}" y1="{y:.1f}" y2="{y:.1f}" stroke="{C["rule"]}" stroke-width="1"/>')
        o.append(t(L - 8, y + 4, yfmt(v), fs, anchor='end'))
    for i in range(n):
        x = L + slot * i + (slot - bw) / 2
        base = 0
        for vals, col, mode in series:
            v = vals[i]
            if v <= 0:
                continue
            h = ph * v / ymax
            y = T + ph - ph * (base + v) / ymax
            gap = 1.5 if base else 0
            if mode == 'outline':
                o.append(f'<rect x="{x + .75:.1f}" y="{y + .75:.1f}" width="{bw - 1.5:.1f}" height="{max(h - gap - 1.5, 0):.1f}" fill="none" stroke="{col}" stroke-width="1.5"/>')
            else:
                o.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{max(h - gap, 0):.1f}" fill="{col}"/>')
            base += v
        lab = (short or labels)[i]
        if i % xlab_every == 0 or i == n - 1:
            o.append(t(x + bw / 2, H - (18 if short else 4), lab, fs, anchor='middle'))
        if short and (i == 0 or labels[i].startswith('Jan')):
            o.append(t(x + bw / 2, H - 2, labels[i][-4:], fs, C['graphite'], anchor='middle', weight=600))
    o.append(f'<line x1="{L}" x2="{W}" y1="{T + ph}" y2="{T + ph}" stroke="{C["graphite"]}" stroke-width="1"/>')
    return svg(W, H, o, label, 'm' if mobile else 'd')


def line(labels, vals, W, H, label, ymax, yticks, yfmt, col, endfmt, startfmt=None, short=None, xlab_every=1, ymin=0):
    mobile = W < 500
    fs = 12 if mobile else 13
    L, B, T, R = (34 if mobile else 44), (36 if short else 22), 14, (40 if mobile else 52)
    pw, ph = W - L - R, H - B - T
    n = len(vals)
    xs = [L + pw * i / (n - 1) for i in range(n)]
    sy = lambda v: T + ph - ph * (v - ymin) / (ymax - ymin)
    ys = [sy(v) for v in vals]
    o = []
    for v in yticks:
        y = sy(v)
        if v != ymin:
            o.append(f'<line x1="{L}" x2="{L + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="{C["rule"]}" stroke-width="1"/>')
        o.append(t(L - 8, y + 4, yfmt(v), fs, anchor='end'))
    o.append(f'<line x1="{L}" x2="{L + pw}" y1="{T + ph}" y2="{T + ph}" stroke="{C["graphite"]}" stroke-width="1"/>')
    pts = ' '.join(f'{x:.1f},{y:.1f}' for x, y in zip(xs, ys))
    o.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round"/>')
    o.append(f'<circle cx="{xs[-1]:.1f}" cy="{ys[-1]:.1f}" r="3.5" fill="{col}"/>')
    o.append(t(xs[-1] + 8, ys[-1] + 4.5, endfmt(vals[-1]), fs, col, weight=600))
    if startfmt:
        o.append(f'<circle cx="{xs[0]:.1f}" cy="{ys[0]:.1f}" r="3" fill="{C["graphite"]}"/>')
        o.append(t(xs[0] + 8, ys[0] + 16, startfmt(vals[0]), fs, C['graphite'], weight=600))
    for i, lab in enumerate(short or labels):
        if i % xlab_every == 0 or i == n - 1:
            o.append(t(xs[i], H - (18 if short else 4), lab, fs, anchor='middle'))
        if short and (i == 0 or labels[i].startswith('Jan')):
            o.append(t(xs[i], H - 2, labels[i][-4:], fs, C['graphite'], anchor='middle', weight=600))
    return svg(W, H, o, label, 'm' if mobile else 'd')


def stack100(rows, W, label):
    """One 100% bar with a keyed list beneath. rows: (label, pct, colour, mode)."""
    mobile = W < 500
    fs = 12 if mobile else 13
    o, x = [], 0
    for lab, p, col, mode in rows:
        w = W * p / 100
        if mode == 'outline':
            o.append(f'<rect x="{x + .75:.1f}" y=".75" width="{max(w - 3.5, 0):.1f}" height="26.5" fill="none" stroke="{col}" stroke-width="1.5"/>')
        else:
            o.append(f'<rect x="{x:.1f}" y="0" width="{max(w - 2, 0):.1f}" height="28" fill="{col}"/>')
        x += w
    y = 54
    for lab, p, col, mode in rows:
        sw = (f'<rect x=".75" y="{y - 10.25}" width="9.5" height="9.5" fill="none" stroke="{col}" stroke-width="1.5"/>' if mode == 'outline'
              else f'<rect x="0" y="{y - 11}" width="11" height="11" fill="{col}"/>')
        o.append(sw)
        o.append(t(20, y, f'{p}%', fs + 1, C['graphite'], weight=600))
        o.append(t(58, y, lab, fs, C['graphite']))
        y += 22
    return svg(W, y - 8, o, label, 'm' if mobile else 'd')


def chart(title, sub, desktop, mobile, source, table):
    return (f'<figure class="chart"><div class="cap">{title}<span>{sub}</span></div>{desktop}{mobile}'
            f'<figcaption class="source">{source}</figcaption>{table}</figure>')


def dtable(caption, head, rows):
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    tb = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in r) + '</tr>' for r in rows)
    return (f'<details class="data"><summary>Show the numbers</summary><table class="d"><caption class="small" style="text-align:left;padding:6px 0">{caption}</caption>'
            f'<thead><tr>{th}</tr></thead><tbody>{tb}</tbody></table></details>')


def quote(k):
    q, who, url = QUOTES[k]
    return f'<blockquote cite="{url}"><p>{e(q)}</p><footer>{e(who)}. <a href="{url}">Watch</a></footer></blockquote>'


def note(text):
    return f'<p class="note">{text}</p>'


def section(sid, n, topic, title, main, notes=''):
    ref = f'<div class="ref"><b>{n}</b>{topic}</div>' if n else f'<div class="ref">{topic}</div>'
    return (f'<section class="sec" id="{sid}" aria-labelledby="{sid}-h"><div class="wrap row">{ref}'
            f'<div class="main"><h2 id="{sid}-h">{title}</h2>{main}</div><aside class="notes">{notes}</aside></div></section>')


def money_m(v):
    return f'${v:,.2f}M' if abs(v) < 10 else f'${v:,.1f}M'


# ---------- page ----------
def recon_rows(rows, big=False):
    out = []
    for row in rows:
        lab, v, kind = row[:3]
        why = row[3] if len(row) > 3 else ''
        if kind == 'claimed':
            amt = fig(f"${v:.2f}")
        elif kind == 'verified':
            amt = fig(f"${v:.2f}")
        else:
            amt = fig(f'−{abs(v):.2f}' if v < 0 else f'{v:.2f}')
        cls = {'claimed': 'claimed', 'less': 'less', 'set': 'less', 'verified': 'verified'}[kind]
        prefix = {'less': 'Less ', 'set': 'Set aside: '}.get(kind, '')
        labtxt = prefix + (lab[0].lower() + lab[1:] if prefix else lab)
        out.append(f'<tr class="{cls}"><td class="lbl">{e(labtxt)}{f'<small class="why">{e(why)}</small>' if why else ''}</td><td class="amt">{amt}</td></tr>')
    return ''.join(out)


def build():
    S = []
    assert round(NOV_RECON[0][1] / NOV_RECON[-1][1]) == 8, "update the $1 in $8 line"
    # Opening: the reconciliation is the hero.
    S.append(f'''<section class="sec open" id="top" aria-labelledby="top-h"><div class="wrap row">
<div class="ref">Enterprise Onchain<br>State of Agents</div>
<div class="main">
<h1 class="title" id="top-h">State of Agents 2026</h1>
<p class="hero-fig">{fig(f"${NOV_RECON[-1][1] * 1000:,.0f}K")}</p>
<p class="hero-line">What AI agents spent buying things over x402 on Base in November. Dashboards said {fig(f"${NOV_RECON[0][1]:.2f}M")}.</p>
<ul class="take">
<li><b>$1 in $8</b> on the dashboards was commerce we can verify. The rest: testing, money cycling back, one anonymous merchant.</li>
<li><b>{min(UNDER10[8:]):.0f}%+</b> of payments are under 10 cents. Agents get errands, not big tickets.</li>
<li><b>$1B+ a year</b> already goes through agents on cards (Stripe). Onchain: about {fig(f"${ONCHAIN_ANNUAL_M:.0f}M")}.</li>
<li><b>{RET[-1]:.0f}%</b> of new sellers still earn after three months, up from {RET[0]}%. A market is forming.</li>
<li><b>Next:</b> bank back offices, inside a mandate. Not shopping.</li>
</ul>
<table class="recon big" style="margin-top:56px"><caption>How $1.99M becomes $0.25M. x402 on Base, November 2026, US$ millions</caption><tbody>{recon_rows(NOV_RECON)}</tbody></table>
<p class="meta">By <a href="https://jamessmith.ai">James Smith</a>, Enterprise Onchain. Published {PUBLISHED}. Data as of {AS_OF}.</p>
</div>
<aside class="notes">{note("<b>Why set one merchant aside?</b> It took $1.2M from 400+ payers, nearly 5× all other real sellers combined, and has no public listing. One unknown seller should not set the number for an industry.")}
{note("<b>How to read this page.</b> Green is what is left after the filter. Every chart has its numbers underneath.")}</aside>
</div></section>''')

    idx = [("experimentation", "Most of the money was experimentation. That share fell from 73% in May to under a fifth.", "17%"),
           ("headline", "About half of x402 volume has been commerce. Since May, a third or less.", "42%"),
           ("concentration", "Fewer than 1% of recipients take three quarters of the money, most of it one merchant.", "69"),
           ("purchases", "Agents buy compute, trading signals and token roasts, a cent at a time.", "$123K"),
           ("trust", "Onchain, payments are getting smaller. Nobody trusts an agent with real money there yet.", "95%+"),
           ("cards", "Off-chain, agents already shop at scale, on cards: Stripe reports a run rate above $1 billion.", ">$1B"),
           ("weekends", "Agents pay as often at weekends as on weekdays.", "99%"),
           ("gas", "Facilitators have paid the gas so buyers pay none.", "$246K"),
           ("chains", "Base is the market. Elsewhere, the counts are farmed.", "$122K"),
           ("mpp", "MPP on Tempo is a small, steady second rail.", "$11.3K"),
           ("retention", "Sellers are starting to stick.", "39%"),
           ("back-office", "The first serious money will move in the back office, inside a mandate.", "$4T")]
    rows = ''.join(f'<tr><th scope="row">{i + 1}</th><td><a href="#{a}">{e(s)}</a></td><td class="k">{fig(k)}</td></tr>' for i, (a, s, k) in enumerate(idx))
    S.append(f'''<section class="sec" id="findings" aria-labelledby="findings-h"><div class="wrap row"><div class="ref">Index</div>
<div class="main"><h2 id="findings-h">Twelve findings from a year of agent payments</h2>
<table class="index" style="margin-top:28px"><tbody>{rows}</tbody></table></div>
<aside class="notes">{note("Each finding has one chart and one number. The number in the right column is the one to remember.")}</aside></div></section>''')

    # 1
    other = [max(tt - o - c, 0) for tt, o, c in zip(TOTAL, ORGANIC, COMES_BACK)]
    org_ex = [o - m for o, m in zip(ORGANIC, MERCHANT)]
    ser = [(org_ex, C['ledger'], 'fill'), (MERCHANT, C['ledger'], 'outline'), (other, C['pencil'], 'fill'), (COMES_BACK, C['correction'], 'fill')]
    lab1 = 'Monthly x402 value on Base by what the money did, October 2025 to November 2026'
    t1 = dtable('x402 value on Base, US$ millions', ['Month', 'Total', 'Organic', 'Merchant', 'One-off', 'Comes back', 'Comes back %'],
                [[m, f'{a:.2f}', f'{b:.2f}', f'{c:.2f}', f'{d:.2f}', f'{f:.2f}', f'{f / a * 100:.0f}%'] for m, a, b, c, d, f in zip(MONTHS, TOTAL, org_ex, MERCHANT, other, COMES_BACK)])
    li = lambda col, g, txt: f'<span class="li"><span style="color:{col}">{g}</span> {txt}</span>'
    legend = ('<p class="small legend">' + li(C['ledger'], '■', 'Organic commerce') + li(C['ledger'], '□', 'One unlisted merchant')
              + li(C['pencil'], '■', 'One-off transfers') + li(C['correction'], '■', 'Money that comes back') + '</p>')
    S.append(section('experimentation', 1, 'Is it real?', 'Most agent payment volume has been experimentation, and that is fading',
        f'''<p class="figure-line">Money coming back to the payer was <strong>73%</strong> of x402 value on Base in May. In November it was <strong class="v">17%</strong>, leaving out one large merchant (7% with it).</p>
<p>A seller's revenue flows out and funds the buyers who paid it: testing, sponsored credit or incentive farming. Count one-off transfers as experimentation too and it is just over half of all value since October 2025. Since May's peak it has fallen to under a fifth. That drop is the first sign of a market.</p>
{chart('Most of the money came back to the payer, until this summer', 'Monthly x402 value on Base, US$ millions',
       columns(MONTHS, ser, 620, 260, lab1, 5, [0, 1, 2, 3, 4, 5], lambda v: f'${v}M', short=SHORT_M),
       columns(MONTHS, ser, 350, 200, lab1, 5, [0, 1, 2, 3, 4, 5], lambda v: f'{v}', xlab_every=2, short=SHORT_M),
       'Source: Enterprise Onchain analysis of Base USDC settled by the 129 x402scan registry facilitators, as of ' + AS_OF + '.', t1).replace('</div><svg', '</div>' + legend + '<svg', 1)}''',
        quote('ragsdale')))

    # 2
    eo_total = sum(TOTAL)
    eo_comm = sum(ORGANIC) - sum(MERCHANT)
    eo_share = round(100 * eo_comm / eo_total)
    assert eo_share == 42, 'update the index figure for finding 2'
    since_may = [(o - m) / t for o, m, t in zip(ORGANIC[7:], MERCHANT[7:], TOTAL[7:])]
    assert max(since_may) < 0.37, 'the "a third or less" line no longer holds'
    def mrow(label, sub, v, pre=''):
        return (f'<tr class="m"><td class="lbl">{e(label)}<small>{e(sub)}</small></td>'
                f'<td class="amt">{e(pre)}{fig(f"${v:,.0f}M" if v >= 100 else f"${v:,.1f}M")}</td></tr>')
    m_others = ''.join(mrow(*r) for r in MEASURES_OTHERS)
    m_eo = (mrow('Settled on Base by known facilitators', f'October 2025 to November 2026. The 129 facilitators in the x402scan registry.', eo_total)
            + mrow(f'Of which commerce ({eo_share}%)', 'Payments to sellers with three or more buyers, after removing money that came back to the payer and leaving out one unlisted merchant.', eo_comm))
    S.append(section('headline', 2, 'Is it real?', 'About half of x402 volume has been commerce. Since May, a third or less',
        f'''<p class="figure-line">Two independent filters land close together: TRM Labs keeps <strong>$25.6M</strong> of $52.7M as commerce. Ours keeps <strong class="v">{fig(f"${eo_comm:,.1f}M")}</strong> of {fig(f"${eo_total:,.1f}M")} on Base.</p>
<table class="measures" style="margin-top:28px"><caption>x402 by who is counting and what they count, US$ millions. These are separate measures with different windows and chains, not deductions from one another.</caption>
<tbody>{m_others}<tr class="grp"><th colspan="2" scope="rowgroup">Enterprise Onchain</th></tr>{m_eo}</tbody></table>
<p>The protocol’s creator puts total payment volume at about $250M, and nothing here disputes that: it is the right number for how much money x402 has moved. It is not a measure of demand. A seller paying its own buyers, or a script testing an endpoint, moves money without anyone buying anything. Filter for commerce and roughly half the value is left, by TRM’s method and by ours. Since May 2026 it has been a third or less in every month. Organic agent commerce on Base now runs at $200,000 to $260,000 a month.</p>
<details class="data"><summary>Show the numbers</summary><table class="d"><caption class="small" style="text-align:left;padding:6px 0">Enterprise Onchain, x402 on Base, US$ millions</caption><thead><tr><th scope="col">Month</th><th scope="col">Settled</th><th scope="col">Commerce</th><th scope="col">Share</th></tr></thead><tbody>{''.join(f'<tr><td>{mo}</td><td>{t:.2f}</td><td>{o - m:.2f}</td><td>{round(100 * (o - m) / t)}%</td></tr>' for mo, t, o, m in zip(MONTHS, TOTAL, ORGANIC, MERCHANT))}<tr><td><b>Total</b></td><td><b>{eo_total:.2f}</b></td><td><b>{eo_comm:.2f}</b></td><td><b>{eo_share}%</b></td></tr></tbody></table></details>''',
        note('In March, a16z’s Noah Levine showed a widely reported $24M month of x402 shrinking to $1.6M after a wash filter.') +
        note('In October, Coinbase’s CFO told investors payments are “not yet material” to its financials.') +
        note(f'Sources: <a href="{REPPEL_SRC}">Erik Reppel at Ai4</a>, October 30, 2026; <a href="{TRM_SRC}">TRM Labs</a>, September 9, 2026; <a href="https://a16zfrontier.com/posts/article/ai-agent-payments-honest-number/">a16z</a>, March 11, 2026; Enterprise Onchain analysis of Base, as of {AS_OF}.')))

    # 3
    conc = [(CONCENTRATION[0][0], CONCENTRATION[0][1], C['ledger']), (CONCENTRATION[1][0], CONCENTRATION[1][1], '#6E9A84'), (CONCENTRATION[2][0], CONCENTRATION[2][1], C['pencil'])]
    conc = [(CONCENTRATION[0][0], 61, C['ledger'], 'outline'), (CONCENTRATION[1][0], 15, C['ledger'], 'fill'), (CONCENTRATION[2][0], 24, C['pencil'], 'fill')]
    lab3 = 'Share of November x402 value on Base by recipient group'
    S.append(section('concentration', 3, 'Who gets paid', 'A few dozen sellers take most of the money',
        f'''<p class="figure-line"><strong>69 of 11,554</strong> recipients earned $100 from three or more buyers in November. They took 76% of the value, most of it one unlisted merchant. Without it, the other 68 took 39%.</p>
<p>Thousands of services have put a price on an endpoint. A few dozen have customers. The median recipient earned less than a dollar.</p>
{chart('One merchant and 68 sellers took three quarters of the value', 'Share of November x402 value on Base, by recipient group',
       stack100(conc, 620, lab3), stack100(conc, 350, lab3),
       'Source: Enterprise Onchain analysis of Base x402 settlements, November 2026.',
       dtable('November 2026', ['Group', 'Recipients', 'Share of value'], [['One unlisted merchant', '1', '61%'], ['Other sellers with $100+ from 3+ buyers', '68', '15%'], ['All other recipients', '11,485', '24%']]))}''',
        quote('hamas')))

    # 4
    cats = [(a, v, C['ledger']) for a, v in CATEGORIES]
    lab4 = 'Organic agent commerce on Base by category, September to November 2026'
    kf = lambda v: f'${v:,.0f}K' if v >= 10 else f'${v:.1f}K'
    S.append(section('purchases', 4, 'What agents buy', 'Agents buy compute, trading signals and token roasts',
        f'''<p class="figure-line"><strong>$123,000</strong> went to AI compute from September to November, most of it one inference gateway with 33 buyers.</p>
<p>Among trading services, Cluster Protocol took $59,000 from 712 payers. The most-used service is AX1's Token Verdict, which charges 2 cents for an AI grade of a crypto token, roast included. Since launch it has served 5.3 million requests to about 18,300 buyers. About 40% of the value went to sellers with no public listing. The commerce is real. Much of it is still anonymous.</p>
{chart('Compute leads; trading has the most buyers', 'Organic agent commerce on Base by category, September to November 2026, US$',
       hbars(cats, 620, lab4, kf, lw=210), hbars(cats, 350, lab4, kf),
       'Source: Enterprise Onchain analysis; categories from x402scan listings of the top 40 sellers, excluding the unlisted merchant.',
       dtable('September to November 2026', ['Category', 'Value'], [[a, kf(v)] for a, v in CATEGORIES]))}''',
        note('A machine paying to have a token roasted is a very 2026 sentence.')))

    # 5
    lab5 = 'Share of x402 payments on Base under 10 cents, by month'
    S.append(section('trust', 5, 'Trust', 'Onchain, payments are getting smaller, not bigger',
        f'''<p class="figure-line"><strong>95% or more</strong> of x402 payments have been under 10 cents in every month since June. In October 2025 it was 39%.</p>
<p>If owners trusted agents more, payments would get bigger. They got smaller. The median paying wallet spends 5 to 40 cents a month; about 2,000 wallets spend $10 or more. Visa and Artemis found about 4,000 wallets drive 90% of adjusted x402 spending. Only 23% of Americans trust AI to make payments for them.</p>
{chart('Agent payments shrank to cents', 'Share of x402 payments on Base under 10 cents, %',
       line(MONTHS, UNDER10, 620, 240, lab5, 100, [0, 25, 50, 75, 100], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=SHORT_M),
       line(MONTHS, UNDER10, 350, 190, lab5, 100, [0, 50, 100], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=SHORT_M, xlab_every=2),
       'Sources: Enterprise Onchain analysis of Base x402; <a href="https://investor.visa.com/news/news-details/2026/New-Visa-Research-Finds-Consumer-Trust-is-Accelerating-the-Path-to-Agentic-Commerce/default.aspx">Visa Trust Index</a>, September 9, 2026.',
       dtable('Share of payments under 10 cents', ['Month', 'Share'], [[m, f'{v}%'] for m, v in zip(MONTHS, UNDER10)]))}
{quote('neville')}''',
        note('Uber counted four agent-booked rides in a Halloween week of about 320 million trips.') +
        note('JPMorgan stopped AI agents from using customers’ Chase credit cards in November.') +
        note('Anchorage Digital’s agent wallet, with Pakt’s spending guardrails, buys a bitcoin price feed at 1 cent a call. Its trading runs elsewhere.')))


    # 6: off-chain, on cards
    cmp_rows = [('Stripe Link, purchases agents completed', LINK_RUN_RATE_M, C['graphite']), ('x402 on Base, organic agent commerce', ONCHAIN_ANNUAL_M, C['ledger'])]
    lab6c = 'Agent commerce, annualized, US$ millions: Stripe Link versus organic x402 on Base'
    bf = [(a, v, C['graphite'] if v > 100 else C['pencil']) for a, v in LINK_BFCM]
    lab6b = 'Daily Link agentic transaction volume, index, October average = 100'
    lab6r = 'Share of Link agent shoppers making at least one more agentic purchase, by purchases already made'
    facts = ''.join(f'<tr><td class="k num">{fig(k)}</td><td>{e(v)}</td></tr>' for k, v in LINK_FACTS)
    S.append(section('cards', 6, 'Off-chain', 'Off-chain, agents already shop at scale, on cards',
        f'''<p class="figure-line"><strong>More than $1 billion</strong> a year: Stripe’s run rate for purchases agents complete with Link, three months after launch. Organic onchain agent commerce runs at about <strong class="v">$3 million</strong>.</p>
<p>People are trusting agents with real money, just not on chains. Stripe’s Link wallet for agents, which pays for personal agents including {LINK_AGENTS}, lets a person approve a card purchase their agent makes. By the end of November it was carrying flights, hotels, furniture and electronics, and the people using it keep coming back. This is the walled garden I expected: card rails, an approved wallet, a merchant already on Stripe. The open onchain market is a rounding error beside it.</p>
{chart('The card rail is hundreds of times the onchain one', 'Agent commerce, annualized, US$ millions',
       hbars(cmp_rows, 620, lab6c, lambda v: f'>${v:,.0f}M' if v >= 1000 else f'${v:.0f}M', lw=270, bar=22), hbars(cmp_rows, 350, lab6c, lambda v: f'>${v:,.0f}M' if v >= 1000 else f'${v:.0f}M', bar=20),
       f'Sources: Stripe analysis, posted by <a href="{LINK_SRC}">Ernie Tedeschi</a>, Stripe’s head of economic insights and research, December 2, 2026; Enterprise Onchain analysis (Base, $200K to $260K a month, annualized).',
       dtable('Annualized agent commerce', ['Rail', 'US$ millions'], [['Stripe Link, agent-completed purchases', 'more than 1,000'], ['x402 on Base, organic commerce', 'about 3']]))}
<table class="facts"><tbody>{facts}</tbody></table>
{chart('The more people buy through an agent, the more they come back', 'Share making at least one more agentic purchase, by purchases already made, %. Axis starts at 50%',
       line([str(n) for n, _ in LINK_REPEAT], [v for _, v in LINK_REPEAT], 620, 200, lab6r, 80, [50, 60, 70, 80], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', ymin=50),
       line([str(n) for n, _ in LINK_REPEAT], [v for _, v in LINK_REPEAT], 350, 170, lab6r, 80, [50, 65, 80], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', ymin=50),
       f'Customers whose first agentic purchase was before October 15, data through November 15, 2026. Horizontal axis: agentic purchases already made. Source: Stripe data, posted by <a href="{LINK_NOV20_SRC}">Ernie Tedeschi</a>, November 20, 2026.',
       dtable('Repeat agentic purchases on Link', ['Purchases already made', 'Made at least one more'], [[n, f'{v}%'] for n, v in LINK_REPEAT]))}''',
        note('These are Stripe’s own figures. Stripe has not said what window the run rate is annualized from, and it counts only purchases agents complete, so it is not comparable line for line with onchain settlement.') +
        note('Link is Stripe’s consumer wallet, with more than 250 million users. Stripe launched Link wallets for agents at Sessions 2026.')))

    # 7
    wk = [(f'{a}', v, C['ledger'] if i == 0 else C['pencil']) for i, (a, n_, v) in enumerate(WEEKEND)]
    lab6 = 'Average weekend day as a share of average weekday, Base, November 2026'
    S.append(section('weekends', 7, 'Behavior', 'Agent payments don’t take weekends off',
        f'''<p class="figure-line">Small x402 payments ran at <strong class="v">99%</strong> of their weekday pace at weekends in November. Ordinary USDC transfers on Base fell to 76%.</p>
<p>Software does not keep office hours. For a 2-cent API call that is a curiosity. For a treasury it is the whole point: money that can move at 2 a.m. on a Sunday does not have to sit idle until Monday. The comparison group includes bots too, so the gap with human spending is, if anything, larger.</p>
{chart('Agents pay at weekends; people mostly don’t', 'Payments per weekend day as a share of payments per weekday, November 2026',
       hbars(wk, 620, lab6, lambda v: f'{v}%', maxv=100, lw=290, bar=22, ref=100), hbars(wk, 350, lab6, lambda v: f'{v}%', maxv=100, bar=20, ref=100),
       'Source: <a href="https://dune.com/queries/9233350">Dune query 9233350</a>, November 2026 (9 weekend days, 21 weekdays).',
       dtable('November 2026', ['Flow', 'Volume', 'Weekend vs weekday'], [[a, n_, f'{v}%'] for a, n_, v in WEEKEND]))}'''))

    # 7
    lab7 = 'Monthly gas paid by x402 facilitators on Base, US$ thousands'
    gm = [g[0] for g in GAS]
    gs = [g[0][0] for g in GAS]
    S.append(section('gas', 8, 'Economics', 'Someone else pays the gas',
        f'''<p class="figure-line">x402 facilitators have paid <strong>$246,000</strong> of gas on Base since October 2025 to settle 142 million payments. Buyers paid none of it.</p>
<p>Follow one 2-cent call. The agent signs, and a facilitator settles it onchain and pays about $0.0017 of gas, 8.5% of the payment, charging nobody. Facilitators eat it because whoever settles the payments owns the sellers, so the lead keeps changing hands among Coinbase, Virtuals, Meridian, PayAI and FluxA. A subsidy is fine for starting a network. Not for running one.</p>
{chart('A $102K month, then a steady subsidy', 'Gas paid by x402 facilitators on Base, US$ thousands per month',
       columns(gm, [([g[1] for g in GAS], C['graphite'], 'fill')], 620, 240, lab7, 110, [0, 25, 50, 75, 100], lambda v: f'${v}K', short=gs),
       columns(gm, [([g[1] for g in GAS], C['graphite'], 'fill')], 350, 190, lab7, 110, [0, 50, 100], lambda v: f'{v}', xlab_every=2, short=gs),
       'Source: Enterprise Onchain analysis of facilitator transactions on Base, as of ' + AS_OF + '.',
       dtable('Facilitator gas', ['Month', 'Gas, US$ thousands', 'Settlements, millions'], [[m, f'{g:.1f}', f'{s_:.1f}'] for m, g, s_ in GAS]))}'''))

    # 8
    cc = {'real': C['ledger'], 'farmed': C['correction'], 'other': C['pencil']}
    ch = [(('Polygon, one-cent bot pattern' if a == 'Polygon' else a), v / 1000, cc[k]) for a, v, k in CHAINS]
    lab8 = 'Value of agent payments under $1 by chain, November 2026, US$'
    kfmt = lambda v: f'${v * 1000:,.0f}' if v < 1 else (f'${v:,.1f}K' if v < 10 else f'${v:,.0f}K')
    S.append(section('chains', 9, 'Where', 'Base is the market. Elsewhere, the counts are farmed',
        f'''<p class="figure-line"><strong class="v">$122,000</strong> of x402-style payments under $1 settled on Base in November. Every other chain combined was about $63,000, almost all of it one bot pattern.</p>
<p>Polygon's $57,000 came from dozens of relayers each sending about 237,500 one-cent payments among 38 payers and 3 payees. Solana's sub-$1 value fell from $1.5 million in December 2025 to about $6,000. If a headline is built on counts, assume farming.</p>
{chart('Base carries the real agent micro-payments', 'Agent payments under $1 by chain, November 2026, US$',
       hbars(ch, 620, lab8, kfmt, lw=230), hbars(ch, 350, lab8, kfmt),
       'Source: Enterprise Onchain analysis; non-Base EVM chains via an EIP-3009 fingerprint on native USDC.',
       dtable('November 2026', ['Chain', 'Sub-$1 value, US$'], [[a, f'{v:,}'] for a, v, k in CHAINS]))}''',
        note('The ERC-8004 agent registry on Base logged 1.05 million registrations from 1.05 million owners in October. A study of registrations through May found only 15% point to a live service.')))

    # 9
    lab9 = 'Monthly MPP charge payments on Tempo, US$ thousands'
    ms = [m[0] for m in MPP_M]
    S.append(section('mpp', 10, 'Second rail', 'MPP on Tempo is small and steady',
        f'''<p class="figure-line"><strong>$11,300</strong> of Machine Payments Protocol charges settled on Tempo in November, excluding one self-funded program.</p>
<p>Stripe and Tempo launched MPP in March. One wallet funded 194,000 wallets with $335,000; they paid one seller about two cents at a time, and the seller sent $335,000 back. It ran April to August, then stopped. Without it, MPP has been steady at $7,000 to $16,000 a month. Card payments through Stripe never touch a chain, so only Stripe knows how big that part is.</p>
{chart('Strip out one program and MPP is flat', 'MPP charges on Tempo, US$ thousands per month',
       columns(MPP_M, [(MPP_REAL, C['ledger'], 'fill'), (MPP_LOOP, C['correction'], 'fill')], 620, 240, lab9, 140, [0, 35, 70, 105, 140], lambda v: f'${v}K', short=ms),
       columns(MPP_M, [(MPP_REAL, C['ledger'], 'fill'), (MPP_LOOP, C['correction'], 'fill')], 350, 190, lab9, 140, [0, 70, 140], lambda v: f'{v}', short=ms),
       f'<span style="color:{C["ledger"]}">■</span> Charges excluding the program &nbsp; <span style="color:{C["correction"]}">■</span> One self-funded program. Source: Enterprise Onchain analysis of TIP-20 transfers carrying MPP memos.',
       dtable('MPP on Tempo, US$ thousands', ['Month', 'Excluding program', 'Self-funded program'], [[m, f'{a:.1f}', f'{b:.1f}'] for m, a, b in zip(MPP_M, MPP_REAL, MPP_LOOP)]))}''',
        note('Apify read MPPscan on stage in late November at about $3,700 a week, which is consistent.')))

    # 10
    lab10 = 'Share of x402 sellers still earning three months later, by first month'
    rs = [m[0] for m in RET_M]
    S.append(section('retention', 11, 'Stickiness', 'The sellers are starting to stick',
        f'''<p class="figure-line"><strong class="v">39%</strong> of sellers from the August 2026 cohort were still earning three months later. For late-2025 cohorts it was 7.5%.</p>
<p>This is the finding that changed my mind. Half of sellers now survive their first month, and the survivors carry the money: 92% of the August cohort's revenue came from sellers still earning in November. Buyers are sticking too: Chainalysis found 89% of x402 wallets are topped up again within 30 days, and the median new wallet now pays 18 minutes after funding, down from 73 days.</p>
{chart('Three-month seller survival rose fivefold', 'Share of sellers still earning three months after their first month, %',
       line(RET_M, RET, 620, 240, lab10, 40, [0, 10, 20, 30, 40], lambda v: f'{v}%', C['ledger'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', short=rs),
       line(RET_M, RET, 350, 190, lab10, 40, [0, 20, 40], lambda v: f'{v}%', C['ledger'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', short=rs, xlab_every=2),
       'Sources: Enterprise Onchain analysis; <a href="https://www.chainalysis.com/blog/north-america-crypto-adoption-2026/">Chainalysis</a>, October 14, 2026.',
       dtable('Three-month seller survival', ['First month', 'Still earning'], [[m, f'{v}%'] for m, v in zip(RET_M, RET)]))}''',
        note('Off-chain buyers stick too: 56% of people who buy once through Stripe’s Link agent wallet buy again.') +
        note('Retention can rise for a bad reason: if tourists leave and nobody new arrives, survivors look stickier while the market shrinks. The test is whether each new cohort is at least as big as the last.')))

    # 11
    S.append(section('back-office', 12, 'Where money moves first', 'The first serious agent money moves in the back office, inside a mandate',
        f'''<p class="figure-line"><strong>$4 trillion</strong> sits in banks’ pre-funded nostro and vostro accounts to support cross-border payments, by Capgemini’s estimate. Treat it as a ceiling.</p>
<table class="facts"><tbody>
<tr><td class="k num">55%</td><td>of 1,110 large corporates report reconciliation delays<small>Capgemini World Payments Report 2027</small></td></tr>
<tr><td class="k num">57%</td><td>lack live visibility of payment status, cash positions or pricing<small>Capgemini, same survey</small></td></tr>
<tr><td class="k num">&lt;1 in 10</td><td>corporate treasuries ran AI in daily workflows<small>Coalition Greenwich, 2025 survey</small></td></tr>
<tr><td class="k num">90%</td><td>of 90,000 agent approval recommendations were accepted by people<small>Ramp’s own data, October 2025</small></td></tr>
</tbody></table>
<p>The pain is in reconciliation and liquidity, not shopping. In November a Hyundai Card agent on JPMorgan's Kinexys watched a euro balance, requested FX quotes and asked for a conversion, under a mandate only the company can approve. The bank's agent checked its authority and could escalate to a person. No real money moved. The Financial Stability Board has proposed human approval for agent transactions above set thresholds.</p>''',
        note('Capgemini does not publish its method for the $4 trillion.') +
        note('A BIS working paper finds stablecoin rails move trapped liquidity to issuers, exchanges and automated market makers as much as they release it.') +
        note('Kinexys’ own head of insights says agentic commerce “will not scale on autonomy alone.”')))

    # Predictions
    pr = [("By December 2027, more than 5,000 wallets spend $10 or more a month on onchain agent services, and more than 90% of payments are still under 10 cents.", "Medium", "Wallets spending $10+ a month. Around 2,000 today."),
          ("Through 2027, agents in banks and corporate finance mostly reconcile, position cash and prepare payments inside mandates a person approves, before they move meaningful money alone.", "High", "Announced bank deployments and whether they auto-execute."),
          ("The first bank to put meaningful money through an agent does it through a card network’s agent program or its own deposit-token rail, with stablecoins behind the scenes.", "Lower", "The rail named in the first bank announcement.")]
    prow = ''.join(f'<tr><td>{e(a)}</td><td class="c">{b}</td><td class="t">{e(c)}</td></tr>' for a, b, c in pr)
    S.append(section('predictions', '', 'Next', 'Three predictions for 2027',
        f'''<table class="pred"><thead><tr><th>Prediction</th><th>Confidence</th><th>How we will know</th></tr></thead><tbody>{prow}</tbody></table>
<p style="margin-top:24px">If wallets spending $10 or more a month are still around 2,000 by June 2027, the market has stalled at the experiment stage and I was early.</p>
{quote('reppel')}''',
        quote('taylor')))

    # Method
    S.append(section('method', '', 'Method', 'How this was measured',
        f'''<dl class="method">
<dt>x402 on Base</dt><dd>USDC transfers sent by the 129 facilitator addresses in Merit Systems’ open-source x402scan registry ({AS_OF}), excluding self-payments.</dd>
<dt>Solana</dt><dd>USDC transfers whose fee payer is one of the registry’s 27 Solana facilitator addresses.</dd>
<dt>Other EVM chains</dt><dd>Transactions to native USDC that emit an EIP-3009 authorization, sub-$1 value only.</dd>
<dt>MPP on Tempo</dt><dd>TIP-20 transfers carrying an MPP attribution memo; sessions are payouts from Tempo’s channel contracts.</dd>
<dt>Money that comes back</dt><dd>For each Base seller earning $500 or more in a month, follow its USDC outflows up to three hops (transfers of $1,000 or more, excluding exchange wallets and hubs with 2,000 or more counterparties) and flag any buyer that received $100 or more from that cluster.</dd>
<dt>Commerce</dt><dd>Unflagged payments to sellers with three or more unflagged buyers that month.</dd>
<dt>Weekends</dt><dd>All November 2026 x402 payments under $1 against all other Base USDC transfers of $10 to $10,000.</dd>
</dl>
<p class="meta">All queries run on Dune’s public tables. Cite as: Smith, J. (2026). State of Agents 2026. Enterprise Onchain. https://www.enterpriseonchain.com/state-of-agents</p>
<p style="margin-top:32px">If you run one of the anonymous sellers, or you are a bank testing agent spending, I would like to hear from you. <a href="https://www.enterpriseonchain.com/subscribe">Subscribe to Enterprise Onchain</a> or read the <a href="https://www.enterpriseonchain.com/p/state-of-agents-2026">full report</a>.</p>''',
        note('One question the chain cannot answer: who the anonymous sellers are.')))

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Report", "name": "State of Agents 2026", "url": "https://www.enterpriseonchain.com/state-of-agents",
         "datePublished": "2026-12-02", "inLanguage": "en-US",
         "author": {"@type": "Person", "name": "James Smith", "url": "https://jamessmith.ai"},
         "publisher": {"@type": "Organization", "name": "Enterprise Onchain", "url": "https://www.enterpriseonchain.com"},
         "about": ["AI agent payments", "x402", "Machine Payments Protocol", "stablecoins", "agentic commerce"],
         "abstract": "Of $1.99M of x402 payments on Base in November 2026, about $0.25M was organic agent commerce. " + " ".join(s for _, s, _ in idx)},
        {"@type": "Dataset", "name": "State of Agents 2026 data", "creator": {"@type": "Organization", "name": "Enterprise Onchain"},
         "temporalCoverage": "2025-10/2026-11", "isAccessibleForFree": True,
         "description": "Monthly x402 value on Base by flow type, payment size, seller retention, facilitator gas, chain split and MPP charges on Tempo.",
         "variableMeasured": ["x402 value by flow type", "share of payments under 10 cents", "three-month seller retention", "facilitator gas (USD)", "sub-$1 value by chain", "MPP charges on Tempo"]}]}
    body = '<div class="soa">' + ''.join(S) + '</div>'
    body = re.sub(r'>([^<]+)<', lambda m: '>' + re.sub(r"(\w)'(\w)", '\\1’\\2', m.group(1)) + '<', body)
    ldtag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + '</script>'
    css = open(os.path.join(HERE, 'soa.css')).read()
    return css, body, ldtag


if __name__ == '__main__':
    css, body, ldtag = build()
    os.makedirs(DIST, exist_ok=True)
    fonts = "@import url('https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@500;600&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400&display=swap');"
    mcss = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
    mcss = re.sub(r'\s*([{};,>])\s*', r'\1', mcss)
    mcss = re.sub(r'\s+', ' ', mcss).replace(';}', '}')
    mbody = re.sub(r'>\s+<', '><', body)
    # round SVG geometry to whole pixels inside <svg> elements only
    mbody = re.sub(r'<svg.*?</svg>', lambda m: re.sub(r'(?<=[="\s,])(-?\d+)\.(\d)(?=["\s,])', lambda n: str(round(float(n.group(1) + '.' + n.group(2)))), m.group(0)), mbody, flags=re.S)
    # Beehiiv renders a custom HTML block in an iframe (srcdoc) and resizes it via beehiiv_sendHeight. The block on the
    # page is a small loader (dist/loader.html) that fetches dist/embed.html from jsDelivr at a pinned commit, so an
    # update is: rebuild, commit, push, then point the loader at the new commit. JSON-LD inside the iframe would not
    # count for the page, so it is left out.
    resize = ("<script>(function(){function s(){try{beehiiv_sendHeight('soa')()}catch(e){}}"
              "if(document.fonts){document.fonts.ready.then(s)}window.addEventListener('load',s);document.addEventListener('toggle',s,true);setTimeout(s,800);setTimeout(s,2500);"
              # in-page links: the iframe never scrolls, so scroll the host page to the target instead
              "document.addEventListener('click',function(ev){var a=ev.target.closest&&ev.target.closest('a[href^=\"#\"]');if(!a)return;var t=document.getElementById(a.getAttribute('href').slice(1));if(!t)return;ev.preventDefault();"
              "try{var f=window.frameElement;var y=f.getBoundingClientRect().top+t.getBoundingClientRect().top+window.parent.scrollY-80;window.parent.scrollTo({top:y,behavior:'smooth'})}catch(e){t.scrollIntoView()}})"
              "})()</script>")
    emb = f'<style>{fonts}{mcss}</style>{mbody}{resize}'
    open(os.path.join(DIST, 'embed.html'), 'w').write(emb)
    fs = '/home/claude/fonts/node_modules/@fontsource'
    local = ''.join(
        f"@font-face{{font-family:'{fam}';font-style:{st};font-weight:{w};src:url('file://{fs}/{pkg}/files/{pkg}-latin-{w}-{st}.woff2') format('woff2')}}"
        for fam, pkg, w, st in [('Schibsted Grotesk', 'schibsted-grotesk', 500, 'normal'), ('Schibsted Grotesk', 'schibsted-grotesk', 600, 'normal'),
                                ('Source Serif 4', 'source-serif-4', 400, 'normal'), ('Source Serif 4', 'source-serif-4', 600, 'normal'),
                                ('Source Serif 4', 'source-serif-4', 400, 'italic')])
    open(os.path.join(DIST, 'preview.html'), 'w').write(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>State of Agents 2026 | Enterprise Onchain</title><style>{local}html,body{{margin:0;background:#F7F7F4}}{css}</style>{ldtag}</head><body>{body}</body></html>')
    open(os.path.join(DIST, 'share.html'), 'w').write(
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<title>State of Agents 2026 | Enterprise Onchain</title><style>{fonts}html,body{{margin:0;background:#F7F7F4}}{css}</style>{ldtag}</head><body>{body}</body></html>')
    print('built', len(body))
