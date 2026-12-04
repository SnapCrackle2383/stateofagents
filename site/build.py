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
    return ''  # margin notes removed December 3, 2026: they cluttered the page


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
    # ---------- the recount: one rule on every network, January to November 2026 ----------
    nets = list(RC)
    col = lambda net, k: [r[k] for r in RC[net]]
    allm = lambda k: [sum(RC[n][i][k] for n in nets) for i in range(len(RC_M))]
    TOT, SB, RB, FEW = (allm(k) for k in range(4))
    tot, sb, rb, few, anon = sum(TOT), sum(SB), sum(RB), sum(FEW), sum(ANON)
    assert abs(tot - sb - rb - few) < 1, (tot, sb, rb, few)
    rb_pct, sb_pct, few_pct = round(100 * rb / tot), round(100 * sb / tot), round(100 * few / tot)
    rb_ex_pct = round(100 * (rb - anon) / (tot - anon))
    assert (rb_pct, sb_pct, few_pct, rb_ex_pct) == (26, 61, 13, 21), (rb_pct, sb_pct, few_pct, rb_ex_pct)
    net_pct = {n: round(100 * sum(col(n, 2)) / sum(col(n, 0))) for n in nets}
    assert net_pct == {"x402 on Base": 27, "x402 on Solana": 25, "MPP on Tempo": 9}, net_pct
    M = lambda k: f"${k / 1000:,.1f}M"
    nt = {n: sum(col(n, 0)) for n in nets}
    S.append(f'''<section class="sec open" id="top" aria-labelledby="top-h">
<div class="wrap cover"><h1 class="wordmark" id="top-h">State <i>of</i> Agents <span class="yr">2026</span></h1>
<p class="tagline">A quarter of it looks real</p>
<p class="cover-line"><span>Enterprise Onchain</span><span>AI agent payments onchain, January to November 2026</span></p></div>
<div class="wrap row">
<div class="main hero-main">
<div class="split">
<p class="split-total"><span>Paid through x402 and MPP, January to November 2026</span> <b>{fig(M(tot))}</b></p>
<p class="split-src">x402 on Base {M(nt["x402 on Base"])}, x402 on Solana {M(nt["x402 on Solana"])}, MPP on Tempo ${nt["MPP on Tempo"]:,.0f}K</p>
<div class="split-bar" aria-hidden="true"><span class="real" style="flex:{rb:.0f}"></span><span class="loop" style="flex:{sb:.0f}"></span><span class="few" style="flex:{few:.0f}"></span></div>
<dl class="split-key" style="grid-template-columns:{rb:.0f}fr {sb:.0f}fr {few:.0f}fr">
<div class="real"><dt>{fig(M(rb))}</dt><dd><span class="pct">{rb_pct}%</span> looks like real buying</dd></div>
<div class="loop"><dt>{fig(M(sb))}</dt><dd><span class="pct">{sb_pct}%</span> went round in a loop</dd></div>
<div class="few"><dt>{fig(M(few))}</dt><dd><span class="pct">{few_pct}%</span> too few buyers</dd></div>
</dl></div>
<ul class="take">
<li><b>{M(rb)} ({rb_pct}%)</b> looks like real buying: {net_pct["x402 on Base"]}% on Base, {net_pct["x402 on Solana"]}% on Solana and {net_pct["MPP on Tempo"]}% on Tempo.</li>
<li><b>{M(sb)} ({sb_pct}%)</b> went round in a loop.</li>
<li><b>{M(few)} ({few_pct}%)</b> went to sellers with fewer than three buyers that month.</li>
<li><b>One anonymous seller</b> took {M(anon)} of the real buying, almost all of it in November. Without that seller, {rb_ex_pct}% looks real.</li>
<li><b>On cards,</b> Stripe says agent spending grew 115 times since September 1.</li>
</ul>
<p class="meta">By James Smith, Enterprise Onchain. Data as of {AS_OF}.</p>
</div>
<aside class="notes">{note("<b>Looks like real buying:</b> payments from buyers the seller didn’t fund, to a seller with at least three such buyers that month. It’s a pattern, not proof of intent.")}
{note("<b>x402</b> (created at Coinbase, now run by the x402 Foundation) and <b>MPP</b> (Stripe and Tempo) let software pay per use in dollar stablecoins, mostly USDC.")}</aside>
</div></section>''')

    idx = [("cards", "On cards, agent shopping is taking off.", "115×"),
           ("headline", "About a quarter of agent payment money looks like real buying.", f"{rb_pct}%"),
           ("sent-back", "Most of the money went round in a loop.", f"{sb_pct}%"),
           ("concentration", "One seller took almost all of November’s real buying.", "88%"),
           ("purchases", "Buyers pay for computing and games, a cent at a time.", "$124K"),
           ("trust", "Payments are getting smaller, not bigger.", "95%+"),
           ("chains", "Base carries most of the money, paid in USDC.", "83%"),
           ("mpp", "MPP, the newer system, is still early.", "$8.1K"),
           ("gas", "Payment companies pay the network fees.", "$246K"),
           ("weekends", "Agent payments don’t take weekends off.", "99%"),
           ("retention", "Most new sellers don’t last.", "23%"),
           ("back-office", "Back offices are the likeliest next step.", "$4T")]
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
         '<b>56%</b> of people who buy once through an agent buy again.',
         '<b>Card networks are moving too.</b> Mastercard’s Agent Pay made its first transaction outside the US in Dubai in November 2025, when Majid Al Futtaim’s AI assistant bought two VOX Cinemas tickets (<a href="https://www.wam.ae/en/article/bmso8dx-mastercard-launches-agentic-payments-uae">WAM</a>, November 19, 2025). A senior Mastercard executive described the race to control agent payments as an arms race.'],
        chart('The more people buy through an agent, the more they come back', 'Share who buy again, by purchases made so far, %. Axis starts at 50%',
              line([str(n_) for n_, _ in LINK_REPEAT], [v for _, v in LINK_REPEAT], 620, 200, lab6r, 80, [50, 60, 70, 80], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', ymin=50),
              line([str(n_) for n_, _ in LINK_REPEAT], [v for _, v in LINK_REPEAT], 350, 170, lab6r, 80, [50, 65, 80], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v}%', ymin=50),
              f'People who first bought through an agent before October 15, data to November 15, 2026. Source: Stripe, posted by <a href="{LINK_NOV20_SRC}">Ernie Tedeschi</a>, November 20, 2026. Growth and Black Friday: Stripe, posted by <a href="{LINK_SRC}">Ernie Tedeschi</a>, December 2, 2026.',
              dtable('Repeat agent purchases on Link', ['Purchases made so far', 'Bought again'], [[n_, f'{v}%'] for n_, v in LINK_REPEAT])),
        note(f'Source for growth and Black Friday: Stripe, posted by <a href="{LINK_SRC}">Ernie Tedeschi</a>, December 2, 2026.') +
        note(f'Link is Stripe’s wallet, with 250 million+ users. People let agents such as {LINK_AGENTS} pay with it, within limits they set.') +
        note('Not every card issuer agrees: JPMorgan stopped AI agents from using Chase credit cards in November.')))

    # 2 Headline: the recount
    def mrow(label, sub, v, pre=''):
        return (f'<tr class="m"><td class="lbl">{e(label)}<small>{e(sub)}</small></td>'
                f'<td class="amt">{e(pre)}{fig(f"${v:,.0f}M" if v >= 100 else f"${v:,.1f}M")}</td></tr>')
    m_others = ''.join(mrow(*r) for r in MEASURES_OTHERS)
    m_eo = (mrow('Paid through x402 and MPP', 'Base and Solana (x402), Tempo (MPP). January to November 2026.', tot / 1000)
            + mrow(f'Of which looks like real buying ({rb_pct}%)', 'Sellers with three or more buyers the seller didn’t fund.', rb / 1000))
    nrows = [[n, f'{sum(col(n, 0)) / 1000:.2f}', f'{sum(col(n, 1)) / 1000:.2f}', f'{sum(col(n, 3)) / 1000:.2f}', f'{sum(col(n, 2)) / 1000:.2f}', f'{net_pct[n]}%'] for n in nets]
    nrows.append(['<b>All</b>', f'<b>{tot / 1000:.2f}</b>', f'<b>{sb / 1000:.2f}</b>', f'<b>{few / 1000:.2f}</b>', f'<b>{rb / 1000:.2f}</b>', f'<b>{rb_pct}%</b>'])
    S.append(finding('headline', 2, 'Is it real?', 'About a quarter of agent payment money looks like real buying', f'{rb_pct}%',
        f'of {fig(M(tot))} paid through x402 and MPP from January to November 2026 looks like real buying under our rule.',
        [f'<b>The rule:</b> count only buyers the seller didn’t fund, and only sellers with at least three of them that month.',
         '<b>It can’t prove intent.</b> A real customer the seller once paid counts against it; a well-hidden loop counts as real. So treat the number as an estimate.',
         '<b>TRM Labs</b>, a blockchain analytics firm, found 49% with a looser filter (May 2025 to September 2026). Ours is stricter: any money from the seller or a wallet it had paid rules a buyer out.'],
        f'''<table class="measures" style="margin-top:32px"><caption>Counts of agent payment money, US$ millions. Each measures something different.</caption>
<tbody>{m_others}<tr class="grp"><th colspan="2" scope="rowgroup">Enterprise Onchain</th></tr>{m_eo}</tbody></table>
<p class="source">Sources: <a href="{REPPEL_SRC}">Erik Reppel at Ai4</a>, October 30, 2026; <a href="{TRM_SRC}">TRM Labs</a>, September 9, 2026; <a href="https://a16zfrontier.com/posts/article/ai-agent-payments-honest-number/">a16z</a>, March 11, 2026.</p>''' +
        dtable('By network, January to November 2026, US$ millions', ['Network', 'Paid', 'In a loop', 'Too few buyers', 'Looks like real buying', 'Share'], nrows),
        note('In March, a16z showed a widely reported $24M month of x402 shrinking to $1.6M once fake trading was filtered out.') +
        note(f'Sources: <a href="{REPPEL_SRC}">Erik Reppel at Ai4</a>, October 30, 2026; <a href="{TRM_SRC}">TRM Labs</a>, September 9, 2026; <a href="https://a16zfrontier.com/posts/article/ai-agent-payments-honest-number/">a16z</a>, March 11, 2026.')))

    # 3 Sent back
    rb_ex = [r - a_ for r, a_ in zip(RB, ANON)]
    ser = [(rb_ex, C['ledger'], 'fill'), (ANON, C['ledger'], 'outline'), (FEW, C['pencil'], 'fill'), (SB, C['correction'], 'fill')]
    to_m = lambda xs: [x / 1000 for x in xs]
    ser = [(to_m(v), c, md) for v, c, md in ser]
    lab1 = 'Agent payment money each month by what it did, x402 on Base and Solana plus MPP on Tempo, January to November 2026'
    t1 = dtable('All three networks, US$ thousands', ['Month', 'Paid', 'Looks like real buying', 'Anonymous seller', 'Too few buyers', 'In a loop', 'Loop %'],
                [[m, f'{a_:,.0f}', f'{b_:,.0f}', f'{c_:,.0f}', f'{d_:,.0f}', f'{f_:,.0f}', f'{f_ / a_ * 100:.0f}%'] for m, a_, b_, c_, d_, f_ in zip(RC_M, TOT, rb_ex, ANON, FEW, SB)])
    li = lambda col_, g, txt: f'<span class="li"><span style="color:{col_}">{g}</span> {txt}</span>'
    legend = ('<p class="small legend">' + li(C['ledger'], '■', 'Looks like real buying') + li(C['ledger'], '□', 'One anonymous seller')
              + li(C['pencil'], '■', 'Too few buyers') + li(C['correction'], '■', 'In a loop') + '</p>')
    sb_h1 = round(100 * sum(SB[:8]) / sum(TOT[:8])); sb_q4 = round(100 * sum(SB[8:]) / sum(TOT[8:]))
    assert (sb_h1, sb_q4) == (71, 32), (sb_h1, sb_q4)
    # November, line by line, US$ thousands (largest-remainder rounding so the column adds up exactly)
    nov = [TOT[-1], SB[-1], FEW[-1], ANON[-1], TOT[-1] - SB[-1] - FEW[-1] - ANON[-1]]
    fl = [int(x) for x in nov[1:]]
    need = round(nov[0]) - sum(fl)
    for i in sorted(range(4), key=lambda i: nov[1:][i] - fl[i], reverse=True)[:need]:
        fl[i] += 1
    nv = [round(nov[0])] + fl
    assert nv[0] - nv[1] - nv[2] - nv[3] == nv[4], nv
    recon = [("Paid through x402 and MPP", nv[0], "claimed", "Base, Solana and Tempo, November 2026."),
             ("In a loop", -nv[1], "less", "The buyer’s money came from the seller, or a wallet it had paid."),
             ("Too few buyers", -nv[2], "less", "Sellers with fewer than three buyers all month."),
             ("One anonymous seller", -nv[3], "set", "Meets the rule. Unknown seller, so counted separately."),
             ("Looks like real buying", nv[4], "verified", f"Every other seller with three or more buyers.")]
    def krows(rows):
        out = []
        for lab, v, kind, why in rows:
            amt = fig(f"${v:,}K") if kind in ('claimed', 'verified') else fig(f"−{abs(v):,}")
            cls = {'claimed': 'claimed', 'less': 'less', 'set': 'less', 'verified': 'verified'}[kind]
            prefix = {'less': 'Less ', 'set': 'Set aside: '}.get(kind, '')
            labtxt = prefix + (lab[0].lower() + lab[1:] if prefix else lab)
            out.append(f'<tr class="{cls}"><td class="lbl">{e(labtxt)}<small class="why">{e(why)}</small></td><td class="amt">{amt}</td></tr>')
        return ''.join(out)
    S.append(finding('sent-back', 3, 'Is it real?', 'Most of the money went round in a loop', f'{sb_pct}%',
        f'of the money went round in a loop: the buyer’s money came from the seller, or from a wallet the seller had paid.',
        [f'<b>{sb_h1}%</b> from January to August. <b>{sb_q4}%</b> from September to November: the loops are shrinking.',
         '<b>Likely reasons:</b> tests, free credits, or chasing token rewards that pay for activity.',
         '<b>Real buying</b> outside the one anonymous seller ran at $110K to $540K a month, April aside, with no clear trend.'],
        chart('Loop money shrank after August', 'Agent payment money each month, US$ millions, all three networks',
              columns(RC_M, ser, 620, 260, lab1, 2.5, [0, 0.5, 1, 1.5, 2, 2.5], lambda v: '$0' if v == 0 else f'${v:g}M', short=RC_SHORT),
              columns(RC_M, ser, 350, 200, lab1, 2.5, [0, 1, 2], lambda v: f'{v:g}', short=RC_SHORT),
              'Source: Enterprise Onchain analysis of x402 on Base and Solana and MPP on Tempo, as of ' + AS_OF + '. In April, three sellers took $810K of the real buying.', t1).replace('</div><svg', '</div>' + legend + '<svg', 1) +
        f'<table class="recon big" style="margin-top:40px"><caption>November 2026, line by line, US$ thousands</caption><tbody>{krows(recon)}</tbody></table>',
        quote('ragsdale')))

    # 4 Concentration
    nov_rb = RB[-1]
    anon_share = round(100 * ANON[-1] / nov_rb)
    assert anon_share == 88, anon_share
    conc = [("One anonymous seller", anon_share, C['ledger'], 'outline'), (f"Every other seller with real buying", 100 - anon_share, C['ledger'], 'fill')]
    lab3 = 'Share of November real buying, x402 and MPP, by seller'
    S.append(finding('concentration', 4, 'Who gets paid', 'One seller took almost all of November’s real buying', f'{anon_share}%',
        f'of November’s real buying on all three networks went to one anonymous seller on Base: {fig(M(ANON[-1]))} from 400+ buyers.',
        [f'<b>{NOV_REAL_SELLERS:,}</b> of the {NOV_SELLERS:,} sellers paid through x402 on Base met the rule in November. <b>{NOV_REAL_SELLERS_100}</b> of them took in $100 or more.',
         f'<b>{NOV_MEDIAN_SELLER * 100:.0f} cents:</b> what the typical seller on Base took in all November.',
         '<b>We don’t know who the seller is</b> or what it sells. It first got paid on October 27.'],
        chart('One seller, then everyone else', 'Share of November real buying, x402 on Base and Solana plus MPP on Tempo',
              stack100(conc, 620, lab3), stack100(conc, 350, lab3),
              'Source: Enterprise Onchain analysis, November 2026.',
              dtable('November 2026, US$ thousands', ['Seller', 'Real buying', 'Share'], [['One anonymous seller', f'{ANON[-1]:,.0f}', f'{anon_share}%'], ['Every other seller that passed', f'{nov_rb - ANON[-1]:,.0f}', f'{100 - anon_share}%']])),
        quote('hamas')))

    # 5 Purchases
    cats = [(a_, v, C['ledger']) for a_, v in CATEGORIES]
    lab4 = 'Real buying on Base, by what was bought, September to November 2026'
    kf = lambda v: f'${v:,.0f}K' if v >= 10 else f'${v:.1f}K'
    S.append(finding('purchases', 5, 'What agents buy', 'Buyers pay for computing and games, a cent at a time', '$124K',
        f'went to AI computing from September to November, a third of all real buying on Base outside the anonymous seller ({fig(f"${CAT_TOTAL_EX:,.0f}K")}).',
        ['<b>One provider</b>, an AI computing gateway, took $109K of it from 30 buyers.',
         '<b>$33K</b> went to an onchain game’s API, from more than 800 buyers.',
         f'<b>{CAT_UNLISTED_PCT}%</b> of the money to the top 60 sellers went to sellers we could not identify.'],
        chart('Computing leads by far', 'Real buying on Base, by what was bought, September to November 2026, US$',
              hbars(cats, 620, lab4, kf, lw=210), hbars(cats, 350, lab4, kf),
              'Source: Enterprise Onchain analysis; categories from public listings of the top 60 sellers, leaving out the anonymous seller.',
              dtable('September to November 2026', ['Category', 'Value'], [[a_, kf(v)] for a_, v in CATEGORIES]))))

    # 6 Payment size
    lab5 = 'Share of x402 payments on Base under 10 cents, by month'
    S.append(finding('trust', 6, 'Size', 'Payments are getting smaller, not bigger', '95%+',
        'of x402 payments on Base have been under 10 cents every month since June (by count, bots included). In October 2025: 39%.',
        [f'<b>{NOV_MEDIAN_SPEND * 100:.0f} cents:</b> what the typical real buyer on Base spent in all November.',
         f'<b>About {round(NOV_BUYERS_10, -2):,}</b> buyers spent $10 or more in November, {round(NOV_BUYERS_10_EX, -2):,} of them outside the anonymous seller.',
         '<b>So far</b>, agents are trusted with cents, not dollars.'],
        chart('Agent payments shrank to cents', 'Share of x402 payments on Base under 10 cents, %',
              line(MONTHS, UNDER10, 620, 240, lab5, 100, [0, 25, 50, 75, 100], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=SHORT_M),
              line(MONTHS, UNDER10, 350, 190, lab5, 100, [0, 50, 100], lambda v: f'{v}%', C['graphite'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=SHORT_M, xlab_every=2),
              'Source: Enterprise Onchain analysis of x402 on Base.',
              dtable('Share of payments under 10 cents', ['Month', 'Share'], [[m, f'{v}%'] for m, v in zip(MONTHS, UNDER10)])),
        quote('neville')))

    # 7 Base and USDC
    base_ch = TOTAL[1:]
    share = [round(100 * b_ / (b_ + s_)) for b_, s_ in zip(base_ch, SOL_TOTAL)]
    rb_net = {n: sum(col(n, 2)) for n in nets}
    base_rb = round(100 * rb_net["x402 on Base"] / rb)
    base_rb_ex = round(100 * (rb_net["x402 on Base"] - anon) / (rb - anon))
    assert (base_rb, base_rb_ex) == (83, 77), (base_rb, base_rb_ex)
    lab7c = 'x402 money each month through known payment companies, Base and Solana, November 2025 to November 2026'
    sers = [(base_ch, C['ledger'], 'fill'), (SOL_TOTAL, C['pencil'], 'fill')]
    leg7 = '<p class="small legend">' + li(C['ledger'], '■', 'Base') + li(C['pencil'], '■', 'Solana') + '</p>'
    S.append(finding('chains', 7, 'Where', 'Base carries most of the money, paid in USDC', f'{base_rb}%',
        f'of the real buying from January to November went through Base ({base_rb_ex}% leaving out the anonymous seller). Solana had {fig(f"${rb_net["x402 on Solana"]:,.0f}K")}, Tempo {fig(f"${rb_net["MPP on Tempo"]:,.0f}K")}.',
        ['<b>Solana led in December 2025</b>, then dropped back. A quarter of its money looked like real buying this year, about the same as Base.',
         f'<b>{USDC_SHARE}%</b> of x402 money is paid in USDC (Circle, Q2 2026). With USDC the payment company can pay the network fee, so agents need only dollars.',
         '<b>Bots inflate payment counts</b> on every chain.'],
        chart('Base is back on top after Solana’s peak in December 2025', 'x402 money each month through known payment companies, US$ millions, before our rule is applied',
              columns(CH_M, sers, 620, 240, lab7c, 10, [0, 2, 4, 6, 8, 10], lambda v: f'${v}M', short=CH_SHORT),
              columns(CH_M, sers, 350, 190, lab7c, 10, [0, 5, 10], lambda v: f'{v}', xlab_every=2, short=CH_SHORT),
              f'Sources: Enterprise Onchain analysis of the public list of x402 payment companies (129 on Base, 27 on Solana); <a href="{USDC_SRC}">Circle</a>, Q2 2026 results.',
              dtable('x402 money through known payment companies, US$ millions', ['Month', 'Base', 'Solana', 'Base share'],
                     [[m, f'{b_:.2f}', f'{s_:.2f}', f'{sh}%'] for m, b_, s_, sh in zip(CH_M, base_ch, SOL_TOTAL, share)])).replace('</div><svg', '</div>' + leg7 + '<svg', 1) +
        f'''<details class="data"><summary>Payments under $1 on each blockchain, November 2026</summary><table class="d"><thead><tr><th scope="col">Blockchain</th><th scope="col">Value of payments under $1, US$</th></tr></thead><tbody>{''.join(f'<tr><td>{a_}</td><td>{v:,}</td></tr>' for a_, v, k in CHAINS)}</tbody></table></details>''',
        note('Only Base and Solana have public lists of x402 payment companies, so other blockchains are compared on payments under $1 only.') +
        note('Polygon’s $57K of payments under $1 in November came from bots sending one-cent payments among the same 38 wallets.')))

    # 8 MPP
    lab9 = 'MPP payments on Tempo each month by what they did, US$ thousands'
    mi = RC_M.index("Mar 2026")
    mppm = RC_M[mi:]
    mp = RC["MPP on Tempo"][mi:]
    mpp_ser = [([r[2] for r in mp], C['ledger'], 'fill'), ([r[3] for r in mp], C['pencil'], 'fill'), ([r[1] for r in mp], C['correction'], 'fill')]
    ms = [m[0] for m in mppm]
    mpp_sb = round(100 * sum(r[1] for r in mp) / sum(r[0] for r in mp))
    assert mpp_sb == 85, mpp_sb
    lo, hi = min(r[2] for r in mp), max(r[2] for r in mp)
    S.append(finding('mpp', 8, 'Other systems', 'MPP, the newer system, is still early', f'${mp[-1][2]:.1f}K',
        'of MPP payments on Tempo looked like real buying in November. MPP is Stripe and Tempo’s system for agent payments.',
        [f'<b>${lo:.0f}K to ${hi:.0f}K</b> a month of real buying since March.',
         f'<b>{mpp_sb}%</b> of MPP money went round in a loop, most of it from April to August, when one wallet funded 194,000 wallets that paid one seller, who sent the money back. New networks often see this from tests and launch incentives.',
         '<b>MPP payments made by card</b> never touch a blockchain, so only Stripe can count them.'],
        chart('Outside one large loop, MPP is a few thousand dollars a month', 'MPP payments on Tempo, US$ thousands a month',
              columns(mppm, mpp_ser, 620, 240, lab9, 140, [0, 35, 70, 105, 140], lambda v: '$0' if v == 0 else f'${v}K', short=ms),
              columns(mppm, mpp_ser, 350, 190, lab9, 140, [0, 70, 140], lambda v: f'{v}', short=ms),
              f'<span style="color:{C["ledger"]}">■</span> Looks like real buying &nbsp; <span style="color:{C["pencil"]}">■</span> Too few buyers &nbsp; <span style="color:{C["correction"]}">■</span> In a loop. Source: Enterprise Onchain analysis of Tempo payments tagged as MPP.',
              dtable('MPP on Tempo, US$ thousands', ['Month', 'Paid', 'Looks like real buying', 'Too few buyers', 'In a loop'], [[m, f'{r[0]:.1f}', f'{r[2]:.1f}', f'{r[3]:.1f}', f'{r[1]:.1f}'] for m, r in zip(mppm, mp)])),
        ))

    # 9 Gas
    lab7 = 'Network fees paid by x402 payment companies on Base each month, US$ thousands'
    gm = [g[0] for g in GAS]
    gs = [g[0][0] for g in GAS]
    S.append(finding('gas', 9, 'Fees', 'Payment companies pay the network fees', '$246K',
        'in network fees on Base since October 2025, for 142 million payments. Buyers paid nothing.',
        ['<b>8.5%:</b> the network fee on a 2-cent payment. The payment company pays it, not the buyer.',
         '<b>Normal for a new network.</b> Payment companies cover fees to win sellers; the question is whether buyers stay when that ends.',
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
        'is how busy small x402 payments on Base were at weekends in November, compared with weekdays (by count, bots included).',
        ['<b>76%</b> for ordinary USDC transfers on Base.',
         '<b>Why it matters:</b> agents could move a company’s cash at weekends, when people don’t.',
         '<b>The 76% includes bots</b>, so people alone pay even less at weekends.'],
        chart('Agents pay at weekends; people mostly don’t', 'Payments per weekend day as a share of payments per weekday, November 2026',
              hbars(wk, 620, lab6, lambda v: f'{v}%', maxv=100, lw=290, bar=22, ref=100), hbars(wk, 350, lab6, lambda v: f'{v}%', maxv=100, bar=20, ref=100),
              'Source: <a href="https://dune.com/queries/9233350">Dune query 9233350</a>, November 2026 (9 weekend days, 21 weekdays).',
              dtable('November 2026', ['Flow', 'Volume', 'Weekend vs weekday'], [[a, n_, f'{v}%'] for a, n_, v in WEEKEND]))))

    # 11 Retention (new sellers, same rule)
    lab10 = 'Share of new x402 sellers on Base still with real buyers three months later, by the month they started'
    rs = [m[0] for m in NS_M]
    m1_lo, m1_hi = min(NS_M1), max(NS_M1)
    S.append(finding('retention', 11, 'Sellers', 'Most new sellers don’t last', f'{NS_M3[-1]:.0f}%',
        f'of new sellers with real buyers in August 2026 still had them three months later. January starters: {NS_M3[0]:.0f}%.',
        [f'<b>{round(m1_lo)}% to {round(m1_hi)}%</b> make it past their first month.',
         f'<b>No improvement this year:</b> between {min(NS_M3):.0f}% and {max(NS_M3):.0f}% of each month’s starters were still there three months on.',
         f'<b>{sum(NS_N):,}</b> sellers had real buyers for the first time between January and August.'],
        chart('About one new seller in five lasts three months', 'Share of new sellers still with real buyers three months after they started, %',
              line(NS_M, NS_M3, 620, 240, lab10, 40, [0, 10, 20, 30, 40], lambda v: f'{v}%', C['ledger'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=rs),
              line(NS_M, NS_M3, 350, 190, lab10, 40, [0, 20, 40], lambda v: f'{v}%', C['ledger'], lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}%', short=rs, xlab_every=2),
              'Source: Enterprise Onchain analysis of x402 on Base. January starters include sellers that were already active in 2025.',
              dtable('New sellers on Base', ['Started', 'New sellers', 'Still there 1 month later', 'Still there 3 months later'], [[m, n_, f'{a_:.0f}%', f'{b_:.0f}%'] for m, n_, a_, b_ in zip(NS_M, NS_N, NS_M1, NS_M3)])),
        note('With a looser filter that counts every active seller, survival seems to climb from 7.5% in late 2025 to 39% in August. Counting only new sellers with the stricter rule, there is no rise.')))

    # 12 Back office
    S.append(finding('back-office', 12, 'Next', 'Back offices are the likeliest next step, within rules a person sets', '$4T',
        'sits in banks’ foreign accounts to fund cross-border payments, by Capgemini’s estimate (it does not publish its method). That is the most agents could manage here.',
        ['<b>55%</b> of 1,110 large companies say matching payments to their records runs late (Capgemini).',
         '<b>90%</b> of 90,000 agent spending recommendations at Ramp were accepted by a person (Ramp).',
         '<b>The first bank pilot</b> came from Hyundai Card and JPMorgan in November. Details below.'],
        '''<aside class="case" aria-labelledby="case-h">
<p class="case-k">Case study</p>
<h3 id="case-h">Hyundai Card and JPMorgan let an AI agent top up a euro account</h3>
<p class="case-lede">On November 18, 2026, Hyundai Card and Kinexys, JPMorgan’s blockchain business, finished the first phase of a test in which two AI agents ran a routine treasury task. It ran in a test environment: no real money moved.</p>
<ol class="case-steps">
<li><b>A person sets the rules.</b> Hyundai Card’s agent works under a digitally signed mandate: keep enough euros in its Kinexys deposit account in Frankfurt.</li>
<li><b>The agent spots a gap.</b> It watches the balance, sees a euro shortfall and decides to convert pounds into euros.</li>
<li><b>It shops for a rate.</b> It compares currency quotes from several banks and sends the order to Kinexys.</li>
<li><b>The bank’s agent checks it.</b> Kinexys’ own agent confirms who the Hyundai agent is, what it may do, and whether the order fits the mandate.</li>
<li><b>Execute, escalate or refuse.</b> Orders inside the limits go through; anything outside goes to a person or is refused. This one went through as a simulated trade, with every step logged for audit.</li>
</ol>
<p class="case-why"><b>Why it matters:</b> the first big-bank agent pilot is about moving a company’s cash, not shopping, and the limits set by people are the product. A second phase, with several agents negotiating, is planned for the first half of 2027.</p>
<blockquote cite="https://www.jpmorgan.com/payments/newsroom/hyundai-card-kinexys-agentic-payments"><p>Agentic commerce will not scale on autonomy alone.</p><footer>Wee Kee Toh, global head of Kinexys Insights, J.P. Morgan</footer></blockquote>
<p class="source">Sources: <a href="https://www.jpmorgan.com/payments/newsroom/hyundai-card-kinexys-agentic-payments">J.P. Morgan</a>, November 18, 2026; <a href="https://thepaypers.com/payments/news/hyundai-card-and-kinexys-test-ai-agents-for-fx-and-fund-transfers">The Paypers</a>; <a href="https://cryptobriefing.com/hyundai-card-ai-agent-kinexys-test/">Crypto Briefing</a> (2027 phase).</p>
</aside>''',
        note('Capgemini does not publish how it got to $4 trillion.') +
        note('Kinexys’ own head of insights says agent shopping “will not scale on autonomy alone.”')))

    # Predictions
    pr = [("By December 2027, more than 3,000 buyers a month spend $10 or more on agent services on blockchains in a way that counts as real buying under our rule, and more than 90% of payments are still under 10 cents.", "Medium", f"Buyers spending $10+ a month. About {round(NOV_BUYERS_10, -2):,} today."),
          ("Through 2027, agents in banks and finance teams mostly match payments, manage cash and prepare payments within rules a person approves, before they move real money on their own.", "High", "Bank announcements, and whether the agent pays without a person."),
          ("The first bank to move real money through an agent does it through a card network’s agent program or its own digital-dollar system, with stablecoins behind the scenes.", "Lower", "The payment system named in the first bank announcement.")]
    prow = ''.join(f'<tr><td>{e(a)}</td><td class="c">{b}</td><td class="t">{e(c)}</td></tr>' for a, b, c in pr)
    S.append(section('predictions', '', 'Next', 'Three predictions for 2027',
        f'''<table class="pred"><thead><tr><th>Prediction</th><th>Confidence</th><th>How we will know</th></tr></thead><tbody>{prow}</tbody></table>
<p style="margin-top:24px">If buyers spending $10 or more a month are still around {round(NOV_BUYERS_10, -2):,} by June 2027, the market has stalled and I was early.</p>
{quote('reppel')}''',
        quote('taylor')))

    # Method
    dl = ''.join(f'<li><a href="https://dune.com/queries/{q}">{e(n_)}</a> <span class="small">{q}</span></li>' for n_, q in DUNE)
    S.append(section('method', '', 'Method', 'How this was measured',
        f'''<p class="figure-line" style="max-width:60ch">In short: we took every payment through x402 on Base and Solana and through MPP on Tempo, January to November 2026, and applied one rule to all of them.</p>
<dl class="method">
<dt>x402 on Base</dt><dd>USDC payments sent by the 129 payment-company addresses in x402scan’s public list ({AS_OF}), leaving out wallets paying themselves.</dd>
<dt>x402 on Solana</dt><dd>USDC payments whose fee was paid by one of the list’s 27 Solana payment companies.</dd>
<dt>MPP on Tempo</dt><dd>Payments on Tempo tagged as MPP charges.</dd>
<dt>In a loop</dt><dd>For each seller earning $500 or more in a month, we map the wallets its money goes to, up to three steps (only links that moved $1,000 or more, counting transfers of $100+, and skipping exchanges, bridges and wallets with 2,000+ such links). A buyer that got any money (1 cent or more) from that group is flagged.</dd>
<dt>Looks like real buying</dt><dd>Unflagged payments to sellers with three or more unflagged buyers that month. TRM Labs uses ten.</dd>
<dt>What it can’t tell</dt><dd>Who the buyer is, or whether it is an AI agent. A real customer the seller once paid counts as a loop; a loop routed through more steps or an exchange is missed.</dd>
<dt>Other blockchains</dt><dd>Payments using USDC’s sign-to-pay feature (EIP-3009), under $1 only.</dd>
<dt>Weekends</dt><dd>All November 2026 x402 payments under $1 against all other Base USDC transfers of $10 to $10,000.</dd>
</dl>
<p class="meta">Cite as: Smith, J. (2026). State of Agents 2026. Enterprise Onchain. https://www.enterpriseonchain.com/state-of-agents</p>
<p style="margin-top:32px">If you run one of the anonymous sellers, or you are a bank piloting agent spending, I would like to hear from you. <a href="https://www.enterpriseonchain.com/subscribe">Subscribe to Enterprise Onchain</a> or read the <a href="https://www.enterpriseonchain.com/p/state-of-agents-2026">full report</a>.</p>''',
        note('One question the chain cannot answer: who the anonymous sellers are.')))

    S.append(section('dune', '', 'Data', 'Enterprise Onchain on Dune',
        f'''<p style="max-width:60ch">Every onchain number above comes from these public queries. Open one to read the code, rerun it or copy it.</p>
<ol class="dune">{dl}</ol>''',
        note('The pair and link tables are saved on Dune so the other queries can read them, and the count can be checked step by step.')))

    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "Report", "name": "State of Agents 2026", "url": "https://www.enterpriseonchain.com/state-of-agents",
         "inLanguage": "en-US",
         "author": {"@type": "Person", "name": "James Smith"},
         "publisher": {"@type": "Organization", "name": "Enterprise Onchain", "url": "https://www.enterpriseonchain.com"},
         "about": ["AI agent payments", "x402", "Machine Payments Protocol", "stablecoins", "agentic commerce"],
         "abstract": "About a quarter of the money paid through x402 and MPP, the payment systems built for AI agents, from January to November 2026 looks like real buying. " + " ".join(s for _, s, _ in idx)},
        {"@type": "Dataset", "name": "State of Agents 2026 data", "creator": {"@type": "Organization", "name": "Enterprise Onchain"},
         "temporalCoverage": "2026-01/2026-11", "isAccessibleForFree": True,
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
