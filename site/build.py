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
    # Opening: the reconciliation is the hero.
    # ---------- Opening: the big takeaway ----------
    S.append(f'''<section class="sec open" id="top" aria-labelledby="top-h"><div class="wrap row">
<div class="ref">Enterprise Onchain<br>State of Agents</div>
<div class="main">
<h1 class="title" id="top-h">State of Agents 2026</h1>
<p class="hero-fig">{fig("<50%")}</p>
<p class="hero-line">of the money paid through x402, the main way AI agents pay on blockchains, is real buying. Two separate counts agree.</p>
<ul class="take">
<li><b>49%</b> by TRM Labs, a blockchain analytics firm: Base, Solana and Polygon, May 2025 to September 2026. <b>42%</b> by ours: Base, October 2025 to November 2026.</li>
<li><b>Up to $1.9M</b> of TRM’s real buying came from AI agents. The rest could be people’s apps and scripts.</li>
<li><b>$248K</b> of real buying on Base in November. Small, but real.</li>
<li><b>{RET[-1]:.0f}%</b> of sellers who started in August still made money three months later, the best so far. October 2025 starters: {RET[0]}%.</li>
<li><b>On cards,</b> Stripe says agent spending grew 115 times since September 1.</li>
</ul>
<p class="meta">By <a href="https://jamessmith.ai">James Smith</a>, Enterprise Onchain. Published {PUBLISHED}. Data as of {AS_OF}.</p>
</div>
<aside class="notes">{note("<b>Real buying</b> means payments to sellers with at least three buyers, after taking out money a seller sent back to its own buyers. TRM uses ten buyers.")}
{note("<b>Base</b>, <b>Solana</b> and <b>Polygon</b> are blockchains. <b>USDC</b> is a dollar stablecoin. Almost all x402 payments are in USDC.")}</aside>
</div></section>''')

    idx = [("cards", "On cards, agent shopping is taking off.", "115×"),
           ("headline", "Less than half of x402 money is real buying.", "<50%"),
           ("experimentation", "Less money goes in circles. Real buying has not grown.", "−82%"),
           ("concentration", "A handful of sellers get most of the money.", "69"),
           ("purchases", "Buyers pay for computing and data, a cent at a time.", "$123K"),
           ("trust", "Payments are getting smaller, not bigger.", "95%+"),
           ("chains", "Base carries most x402 money, paid in USDC.", "88%"),
           ("mpp", "MPP, a newer agent payment system, is small and steady.", "$11.3K"),
           ("gas", "Payment companies pay the network fees.", "$246K"),
           ("weekends", "Agent payments don’t take weekends off.", "99%"),
           ("retention", "The sellers are starting to stick.", "39%"),
           ("back-office", "Back offices are the likeliest next step.", "55%")]
    rows = ''.join(f'<tr><th scope="row">{i + 1}</th><td><a href="#{a}">{e(s)}</a></td><td class="k">{fig(k)}</td></tr>' for i, (a, s, k) in enumerate(idx))
    S.append(f'''<section class="sec" id="findings" aria-labelledby="findings-h"><div class="wrap row"><div class="ref">Index</div>
<div class="main"><h2 id="findings-h">Twelve findings</h2>
<table class="index" style="margin-top:28px"><tbody>{rows}</tbody></table></div>
<aside class="notes"></aside></div></section>''')

    def finding(sid, n, topic, title, key, label, pts, rest='', notes=''):
        lis = ''.join(f'<li>{p}</li>' for p in pts)
        main = (f'<p class="key"><span class="key-fig">{fig(key)}</span><span class="key-lab">{label}</span></p>'
                f'<ul class="pts">{lis}</ul>{rest}')
        return section(sid, n, topic, title, main, notes)

    # 1 Cards
    lab6r = 'Share of Link agent shoppers making at least one more agentic purchase, by purchases already made'
    S.append(finding('cards', 1, 'Cards', 'On cards, agent shopping is taking off', '115×',
        'growth in agent spending on Stripe’s Link wallet since September 1, by Stripe’s count.',
        ['<b>4.5×:</b> Black Friday against a normal October day.',
         '<b>41%</b> of Black Friday weekend shoppers were new.',
         '<b>56%</b> of people who buy once through an agent buy again.'],
        chart('The more people buy through an agent, the more they come back', 'Share who buy again, by purchases made so far, %. Axis starts at 50%',
              line([str(n_) for n_, _ in LINK_REPEAT], [v for _, v in LINK_REPEAT], 620, 200, lab6r, 80, [50, 60, 70, 80], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', ymin=50),
              line([str(n_) for n_, _ in LINK_REPEAT], [v for _, v in LINK_REPEAT], 350, 170, lab6r, 80, [50, 65, 80], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', ymin=50),
              f'People who first bought through an agent before October 15, data to November 15, 2026. Source: Stripe, posted by <a href="{LINK_NOV20_SRC}">Ernie Tedeschi</a>, November 20, 2026.',
              dtable('Repeat agent purchases on Link', ['Purchases made so far', 'Bought again'], [[n_, f'{v}%'] for n_, v in LINK_REPEAT])),
        note(f'Source for growth and Black Friday: Stripe, posted by <a href="{LINK_SRC}">Ernie Tedeschi</a>, December 2, 2026.') +
        note(f'Link is Stripe’s wallet, with 250 million+ users. People let agents such as {LINK_AGENTS} pay with it, within limits they set.') +
        note('Not every card issuer agrees: JPMorgan stopped AI agents from using Chase credit cards in November.')))

    # 2 Half is real
    eo_total = sum(TOTAL)
    eo_comm = sum(ORGANIC) - sum(MERCHANT)
    eo_share = round(100 * eo_comm / eo_total)
    assert eo_share == 42
    since_may = [(o - m) / t for o, m, t in zip(ORGANIC[7:], MERCHANT[7:], TOTAL[7:])]
    assert round(100 * max(since_may)) == 36
    def mrow(label, sub, v, pre=''):
        return (f'<tr class="m"><td class="lbl">{e(label)}<small>{e(sub)}</small></td>'
                f'<td class="amt">{e(pre)}{fig(f"${v:,.0f}M" if v >= 100 else f"${v:,.1f}M")}</td></tr>')
    m_others = ''.join(mrow(*r) for r in MEASURES_OTHERS)
    m_eo = (mrow('Processed on Base by known payment companies', 'October 2025 to November 2026.', eo_total)
            + mrow(f'Of which real buying ({eo_share}%)', 'Sellers with three or more buyers. Money sent back to buyers removed, one anonymous seller left out.', eo_comm))
    S.append(finding('headline', 2, 'Is it real?', 'Less than half of x402 money is real buying', '<50%',
        'of x402 money is real buying: 49% by TRM Labs’ count, 42% by ours.',
        ['<b>TRM Labs</b>, a blockchain analytics firm: $25.6M of $52.7M, May 2025 to September 2026, on Base, Solana and Polygon.',
         f'<b>Our count:</b> {fig(f"${eo_comm:,.1f}M")} of {fig(f"${eo_total:,.1f}M")} on Base since October 2025. No more than 36% in any month since May.',
         '<b>About $250 million</b> is all the money x402 has moved, says its creator. Moving money is not buying.'],
        f'''<table class="measures" style="margin-top:32px"><caption>Three counts of x402 money, US$ millions. Each measures something different.</caption>
<tbody>{m_others}<tr class="grp"><th colspan="2" scope="rowgroup">Enterprise Onchain</th></tr>{m_eo}</tbody></table>
<details class="data"><summary>Show the numbers</summary><table class="d"><caption class="small" style="text-align:left;padding:6px 0">Enterprise Onchain, x402 on Base, US$ millions</caption><thead><tr><th scope="col">Month</th><th scope="col">Processed</th><th scope="col">Real buying</th><th scope="col">Share</th></tr></thead><tbody>{''.join(f'<tr><td>{mo}</td><td>{t:.2f}</td><td>{o - m:.2f}</td><td>{round(100 * (o - m) / t)}%</td></tr>' for mo, t, o, m in zip(MONTHS, TOTAL, ORGANIC, MERCHANT))}<tr><td><b>Total</b></td><td><b>{eo_total:.2f}</b></td><td><b>{eo_comm:.2f}</b></td><td><b>{eo_share}%</b></td></tr></tbody></table></details>''',
        note('In March, a16z showed a widely reported $24M month of x402 shrinking to $1.6M once fake trading was filtered out.') +
        note('In October, Coinbase’s finance chief said payments are “not yet material” to its results.') +
        note(f'Sources: <a href="{REPPEL_SRC}">Erik Reppel at Ai4</a>, October 30, 2026; <a href="{TRM_SRC}">TRM Labs</a>, September 9, 2026; <a href="https://a16zfrontier.com/posts/article/ai-agent-payments-honest-number/">a16z</a>, March 11, 2026.')))

    # 3 Experiments fading (Base)
    other = [max(tt - o - c, 0) for tt, o, c in zip(TOTAL, ORGANIC, COMES_BACK)]
    org_ex = [o - m for o, m in zip(ORGANIC, MERCHANT)]
    ser = [(org_ex, C['ledger'], 'fill'), (MERCHANT, C['ledger'], 'outline'), (other, C['pencil'], 'fill'), (COMES_BACK, C['correction'], 'fill')]
    lab1 = 'x402 money on Base each month by what it did, October 2025 to November 2026'
    t1 = dtable('x402 value on Base, US$ millions', ['Month', 'Total', 'Real buying', 'Anonymous seller', 'Test payments', 'Sent back', 'Sent back %'],
                [[m, f'{a:.2f}', f'{b:.2f}', f'{c:.2f}', f'{d:.2f}', f'{f:.2f}', f'{f / a * 100:.0f}%'] for m, a, b, c, d, f in zip(MONTHS, TOTAL, org_ex, MERCHANT, other, COMES_BACK)])
    li = lambda col, g, txt: f'<span class="li"><span style="color:{col}">{g}</span> {txt}</span>'
    legend = ('<p class="small legend">' + li(C['ledger'], '■', 'Real buying') + li(C['ledger'], '□', 'One anonymous seller')
              + li(C['pencil'], '■', 'Test payments') + li(C['correction'], '■', 'Money sent back') + '</p>')
    cb_may, cb_nov = COMES_BACK[7], COMES_BACK[-1]
    fall = round(100 * (1 - cb_nov / cb_may))
    assert fall == 82
    S.append(finding('experimentation', 3, 'Is it real?', 'Less money goes in circles. Real buying has not grown', f'−{fall}%',
        f'fall in money sent back to buyers on Base, from {fig(f"${cb_may * 1000:,.0f}K")} in May to {fig(f"${cb_nov * 1000:,.0f}K")} in November.',
        ['<b>Money sent back:</b> a seller funds its own buyers, for tests, free credits or chasing token rewards.',
         '<b>Real buying</b> has stayed between $190K and $420K a month since May.',
         '<b>One anonymous seller</b> took $1.2M from 400+ buyers in November. We can’t tell who it is or what it sells, so we count it separately.'],
        chart('Money sent back to buyers has shrunk since May', 'x402 money on Base each month, US$ millions',
              columns(MONTHS, ser, 620, 260, lab1, 5, [0, 1, 2, 3, 4, 5], lambda v: f'${v}M', short=SHORT_M),
              columns(MONTHS, ser, 350, 200, lab1, 5, [0, 1, 2, 3, 4, 5], lambda v: f'{v}', xlab_every=2, short=SHORT_M),
              'Source: Enterprise Onchain analysis of USDC paid through the 129 known x402 payment companies on Base, as of ' + AS_OF + '.', t1).replace('</div><svg', '</div>' + legend + '<svg', 1) +
        f'<table class="recon big" style="margin-top:40px"><caption>November 2026 on Base, line by line, US$ millions</caption><tbody>{recon_rows(NOV_RECON)}</tbody></table>',
        quote('ragsdale')))

    # 4 Concentration
    conc = [(CONCENTRATION[0][0], CONCENTRATION[0][1], C['ledger'], 'outline'), (CONCENTRATION[1][0], CONCENTRATION[1][1], C['ledger'], 'fill'), (CONCENTRATION[2][0], CONCENTRATION[2][1], C['pencil'], 'fill')]
    lab3 = 'Share of November x402 money on Base, by who got paid'
    S.append(finding('concentration', 4, 'Who gets paid', 'A handful of sellers get most of the money', '69',
        'sellers had $100+ from three or more buyers in November, out of 11,554 wallets paid.',
        ['<b>60%</b> of November’s money went to one anonymous seller.',
         '<b>15%</b> went to the next 68 sellers.',
         '<b>Under $1</b> is what the typical paid wallet got in November.'],
        chart('One seller and 68 others got three quarters of the money', 'Share of November x402 money on Base, by who got paid',
              stack100(conc, 620, lab3), stack100(conc, 350, lab3),
              'Shares of all x402 money on Base, before tests and money sent back are taken out. Source: Enterprise Onchain analysis, November 2026.',
              dtable('November 2026', ['Group', 'Wallets', 'Share of money'], [['One anonymous seller', '1', '60%'], ['Other sellers with $100+ from 3+ buyers', '68', '15%'], ['All other wallets', '11,485', '25%']])),
        quote('hamas')))

    # 5 Purchases
    cats = [(a, v, C['ledger']) for a, v in CATEGORIES]
    lab4 = 'Real buying on Base, by what was bought, September to November 2026'
    kf = lambda v: f'${v:,.0f}K' if v >= 10 else f'${v:.1f}K'
    S.append(finding('purchases', 5, 'What agents buy', 'Buyers pay for computing and data, a cent at a time', '$123K',
        'went to AI computing from September to November, most of it to one provider.',
        ['<b>5.3M requests</b> since launch to the most-used service: 2 cents for an AI rating of a crypto token.',
         '<b>$59K</b> from 712 buyers to the top trading service.',
         '<b>~40%</b> of the money went to sellers who don’t say who they are.'],
        chart('Computing leads; trading has the most buyers', 'Real buying on Base, by what was bought, September to November 2026, US$',
              hbars(cats, 620, lab4, kf, lw=210), hbars(cats, 350, lab4, kf),
              'Source: Enterprise Onchain analysis; categories from public listings of the top 40 sellers, leaving out the anonymous seller.',
              dtable('September to November 2026', ['Category', 'Value'], [[a, kf(v)] for a, v in CATEGORIES]))))

    # 6 Payment size
    lab5 = 'Share of x402 payments on Base under 10 cents, by month'
    S.append(finding('trust', 6, 'Size', 'Payments are getting smaller, not bigger', '95%+',
        'of x402 payments on Base have been under 10 cents every month since June (by count, bots included). In October 2025: 39%.',
        ['<b>5 to 40 cents</b> a month is what a typical paying wallet spends.',
         '<b>About 2,000</b> wallets spend $10 or more a month.',
         '<b>So far</b>, agents are trusted with cents, not dollars.'],
        chart('Agent payments shrank to cents', 'Share of x402 payments on Base under 10 cents, %',
              line(MONTHS, UNDER10, 620, 240, lab5, 100, [0, 25, 50, 75, 100], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=SHORT_M),
              line(MONTHS, UNDER10, 350, 190, lab5, 100, [0, 50, 100], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=SHORT_M, xlab_every=2),
              'Source: Enterprise Onchain analysis of x402 on Base.',
              dtable('Share of payments under 10 cents', ['Month', 'Share'], [[m, f'{v}%'] for m, v in zip(MONTHS, UNDER10)])),
        quote('neville')))

    # 7 Base and USDC
    base_ch = TOTAL[1:]
    share = [round(100 * b / (b + s_)) for b, s_ in zip(base_ch, SOL_TOTAL)]
    assert share[-3:] == [63, 76, 88], share
    share_ex = round(100 * (base_ch[-1] - MERCHANT[-1]) / (base_ch[-1] - MERCHANT[-1] + SOL_TOTAL[-1]))
    assert share_ex == 74
    lab7c = 'x402 money each month through known payment companies, Base and Solana, November 2025 to November 2026'
    sers = [(base_ch, C['ledger'], 'fill'), (SOL_TOTAL, C['pencil'], 'fill')]
    leg7 = '<p class="small legend">' + li(C['ledger'], '■', 'Base') + li(C['pencil'], '■', 'Solana') + '</p>'
    S.append(finding('chains', 7, 'Where', 'Base carries most x402 money, paid in USDC', f'{share[-1]}%',
        f'of x402 money through known payment companies on Base and Solana went through Base in November ({share_ex}% leaving out the one anonymous seller). September: {share[-3]}%.',
        ['<b>Solana led in December 2025</b>, then dropped back.',
         f'<b>{USDC_SHARE}%</b> of x402 money is paid in USDC (Circle, Q2 2026). With USDC the payment company can pay the network fee, so agents need only dollars.',
         '<b>Bots inflate payment counts</b> on every chain, Base included. Compare money, not counts.'],
        chart('Base is back on top after Solana’s December peak', 'x402 money each month through known payment companies, US$ millions. Totals before tests and money sent back are taken out',
              columns(CH_M, sers, 620, 240, lab7c, 10, [0, 2, 4, 6, 8, 10], lambda v: f'${v}M', short=CH_SHORT),
              columns(CH_M, sers, 350, 190, lab7c, 10, [0, 5, 10], lambda v: f'{v}', xlab_every=2, short=CH_SHORT),
              f'Sources: Enterprise Onchain analysis of the public list of x402 payment companies (129 on Base, 27 on Solana); <a href="{USDC_SRC}">Circle</a>, Q2 2026 results.',
              dtable('x402 money through known payment companies, US$ millions', ['Month', 'Base', 'Solana', 'Base share'],
                     [[m, f'{b:.2f}', f'{s_:.2f}', f'{sh}%'] for m, b, s_, sh in zip(CH_M, base_ch, SOL_TOTAL, share)])).replace('</div><svg', '</div>' + leg7 + '<svg', 1) +
        f'''<details class="data"><summary>Payments under $1 on each blockchain, November 2026</summary>{''.join([])}<table class="d"><thead><tr><th scope="col">Blockchain</th><th scope="col">Value of payments under $1, US$</th></tr></thead><tbody>{''.join(f'<tr><td>{a}</td><td>{v:,}</td></tr>' for a, v, k in CHAINS)}</tbody></table></details>''',
        note('Only Base and Solana have public lists of x402 payment companies, so other blockchains are compared on payments under $1 only.') +
        note('Polygon’s $57K of payments under $1 in November came from bots sending one-cent payments among the same 38 wallets.')))

    # 8 MPP
    lab9 = 'MPP payments on Tempo each month, US$ thousands'
    ms = [m[0] for m in MPP_M]
    S.append(finding('mpp', 8, 'Other systems', 'MPP, a newer agent payment system, is small and steady', '$11.3K',
        'paid through MPP in November. MPP is Stripe and Tempo’s system for agent payments; Tempo is a blockchain.',
        ['<b>$7K to $16K</b> a month since April.',
         '<b>Left out:</b> one circular scheme, April to August. One wallet funded 194,000 wallets to pay one seller, who sent the money back.',
         '<b>MPP payments made by card</b> never touch a blockchain, so only Stripe can count them.'],
        chart('Leave out one circular payment scheme and MPP is flat', 'MPP payments on Tempo, US$ thousands a month',
              columns(MPP_M, [(MPP_REAL, C['ledger'], 'fill'), (MPP_LOOP, C['correction'], 'fill')], 620, 240, lab9, 140, [0, 35, 70, 105, 140], lambda v: f'${v}K', short=ms),
              columns(MPP_M, [(MPP_REAL, C['ledger'], 'fill'), (MPP_LOOP, C['correction'], 'fill')], 350, 190, lab9, 140, [0, 70, 140], lambda v: f'{v}', short=ms),
              f'<span style="color:{C["ledger"]}">■</span> Real payments &nbsp; <span style="color:{C["correction"]}">■</span> One circular scheme. Source: Enterprise Onchain analysis of Tempo payments tagged as MPP.',
              dtable('MPP on Tempo, US$ thousands', ['Month', 'Real payments', 'Circular scheme'], [[m, f'{a:.1f}', f'{b:.1f}'] for m, a, b in zip(MPP_M, MPP_REAL, MPP_LOOP)])),
        ))

    # 9 Gas
    lab7 = 'Network fees paid by x402 payment companies on Base each month, US$ thousands'
    gm = [g[0] for g in GAS]
    gs = [g[0][0] for g in GAS]
    S.append(finding('gas', 9, 'Fees', 'Payment companies pay the network fees', '$246K',
        'in network fees on Base since October 2025, for 142 million payments. Buyers paid nothing.',
        ['<b>8.5%:</b> the fee on a 2-cent payment, as a share of it. The payment company covers it.',
         '<b>The market runs on this subsidy.</b> Fine for starting a network, not for running one.',
         '<b>The company paying the most fees keeps changing:</b> Coinbase, Virtuals, Meridian, PayAI, FluxA.'],
        chart('A $102K month, then a steady subsidy', 'Network fees paid by x402 payment companies on Base, US$ thousands a month',
              columns(gm, [([g[1] for g in GAS], C['graphite'], 'fill')], 620, 240, lab7, 110, [0, 25, 50, 75, 100], lambda v: f'${v}K', short=gs),
              columns(gm, [([g[1] for g in GAS], C['graphite'], 'fill')], 350, 190, lab7, 110, [0, 50, 100], lambda v: f'{v}', xlab_every=2, short=gs),
              'Source: Enterprise Onchain analysis of payment-company transactions on Base, as of ' + AS_OF + '.',
              dtable('Network fees', ['Month', 'Fees, US$ thousands', 'Payments, millions'], [[m, f'{g:.1f}', f'{s_:.1f}'] for m, g, s_ in GAS])),
        ))

    # 10 Weekends
    wk = [(f'{a}', v, C['ledger'] if i == 0 else C['pencil']) for i, (a, n_, v) in enumerate(WEEKEND)]
    lab6 = 'An average weekend day as a share of an average weekday, Base, November 2026'
    S.append(finding('weekends', 10, 'Weekends', 'Agent payments don’t take weekends off', '99%',
        'of their weekday pace: small x402-style payments on Base at weekends in November (by count, bots included).',
        ['<b>76%</b> for ordinary USDC transfers on Base.',
         '<b>So what:</b> agents could move a company’s cash at weekends, when people don’t.',
         '<b>The 76% includes bots</b>, so people alone pay even less at weekends.'],
        chart('Agents pay at weekends; people mostly don’t', 'Payments per weekend day as a share of payments per weekday, November 2026',
              hbars(wk, 620, lab6, lambda v: f'{v}%', maxv=100, lw=290, bar=22, ref=100), hbars(wk, 350, lab6, lambda v: f'{v}%', maxv=100, bar=20, ref=100),
              'Source: <a href="https://dune.com/queries/9233350">Dune query 9233350</a>, November 2026 (9 weekend days, 21 weekdays).',
              dtable('November 2026', ['Flow', 'Volume', 'Weekend vs weekday'], [[a, n_, f'{v}%'] for a, n_, v in WEEKEND]))))

    # 11 Retention
    lab10 = 'Share of x402 sellers still making money three months later, by the month they started'
    rs = [m[0] for m in RET_M]
    S.append(finding('retention', 11, 'Sellers', 'The sellers are starting to stick', '39%',
        'of sellers who started in August 2026 were still making money three months later, the best month so far. October and November 2025 starters: 7.5%.',
        ['<b>Half</b> of new sellers now last past their first month.',
         '<b>92%</b> of the August starters’ sales came from those who stayed.',
         '<b>It moves around:</b> 23% to 34% for starters from February to July.'],
        chart('More sellers now last three months', 'Share of sellers still making money three months after they started, %',
              line(RET_M, RET, 620, 240, lab10, 40, [0, 10, 20, 30, 40], lambda v: f'{v}%', C['ledger'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', short=rs),
              line(RET_M, RET, 350, 190, lab10, 40, [0, 20, 40], lambda v: f'{v}%', C['ledger'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', short=rs, xlab_every=2),
              'Source: Enterprise Onchain analysis.',
              dtable('Sellers lasting three months', ['Started', 'Still making money'], [[m, f'{v}%'] for m, v in zip(RET_M, RET)])),
        note('This can rise for a bad reason: if newcomers stop coming, the ones left look stickier. The test is whether each new group is at least as big as the last.')))

    # 12 Back office
    S.append(finding('back-office', 12, 'Next', 'Back offices are the likeliest next step, within rules a person sets', '55%',
        'of 1,110 large companies say matching payments to their records runs late (Capgemini).',
        ['<b>90%</b> of 90,000 agent spending approvals were accepted by people (Ramp).',
         '<b>First test:</b> a Hyundai Card agent on JPMorgan’s Kinexys asked for currency quotes within limits the company set. No real money moved.',
         '<b>$4T</b> sits in banks’ foreign accounts for cross-border payments (Capgemini), the upper limit on what agents could manage here.'],
        '',
        note('Capgemini does not publish how it got to $4 trillion.') +
        note('Kinexys’ own head of insights says agent shopping “will not scale on autonomy alone.”')))

    # Predictions
    pr = [("By December 2027, more than 5,000 wallets spend $10 or more a month on agent services on blockchains, and more than 90% of payments are still under 10 cents.", "Medium", "Wallets spending $10+ a month. About 2,000 today."),
          ("Through 2027, agents in banks and finance teams mostly match payments, manage cash and prepare payments within rules a person approves, before they move real money on their own.", "High", "Bank announcements, and whether the agent pays without a person."),
          ("The first bank to move real money through an agent does it through a card network’s agent program or its own digital-dollar system, with stablecoins behind the scenes.", "Lower", "The payment system named in the first bank announcement.")]
    prow = ''.join(f'<tr><td>{e(a)}</td><td class="c">{b}</td><td class="t">{e(c)}</td></tr>' for a, b, c in pr)
    S.append(section('predictions', '', 'Next', 'Three predictions for 2027',
        f'''<table class="pred"><thead><tr><th>Prediction</th><th>Confidence</th><th>How we will know</th></tr></thead><tbody>{prow}</tbody></table>
<p style="margin-top:24px">If wallets spending $10 or more a month are still around 2,000 by June 2027, the market has stalled and I was early.</p>
{quote('reppel')}''',
        quote('taylor')))

    # Method
    S.append(section('method', '', 'Method', 'How this was measured',
        f'''<p class="figure-line" style="max-width:60ch">In short: we counted every payment made through known x402 payment companies, then took out money sent back to the buyer and payments to sellers with fewer than three buyers.</p>
<dl class="method">
<dt>x402 on Base</dt><dd>USDC payments sent by the 129 payment-company addresses in x402scan’s public list ({AS_OF}), leaving out wallets paying themselves.</dd>
<dt>Solana</dt><dd>USDC payments whose fee was paid by one of the list’s 27 Solana payment companies.</dd>
<dt>Other blockchains</dt><dd>Payments using USDC’s sign-to-pay feature (EIP-3009), under $1 only.</dd>
<dt>MPP on Tempo</dt><dd>Payments on Tempo tagged as MPP.</dd>
<dt>Money sent back to the buyer</dt><dd>For each Base seller earning $500 or more in a month, we follow its USDC up to three transfers on (each $1,000 or more, skipping exchanges and wallets with 2,000+ counterparties) and flag any buyer that got $100 or more back.</dd>
<dt>Real buying</dt><dd>Unflagged payments to sellers with three or more unflagged buyers that month. TRM Labs uses ten.</dd>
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
         "abstract": "Less than half of the money moved by x402, the main way AI agents pay on blockchains, is real buying. " + " ".join(s for _, s, _ in idx)},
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
