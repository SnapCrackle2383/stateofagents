"""Every number on the State of Agents page. Edit here, then run build.py."""

AS_OF = "December 1, 2026"
PUBLISHED = "December 2, 2026"

# Opening reconciliation: x402 on Base, November 2026, $ millions. Exact arithmetic.
NOV_RECON = [
    ("Dashboard total, x402 on Base", 1.986, "claimed",
     "Every x402 payment on Base."),
    ("Money sent back to the buyer", -0.137, "less",
     "The seller pays its own buyers. Tests or chasing token rewards."),
    ("Test payments, nothing bought", -0.401, "less",
     "Wallets with fewer than three buyers all month."),
    ("One anonymous seller", -1.200, "set",
     "Real buyers, unknown seller. Counted separately."),
    ("Real buying", 0.248, "verified",
     "Sellers with three or more real customers. $1 in every $8."),
]

# Finding 1: monthly x402 value on Base, $M
MONTHS = ["Oct 2025", "Nov 2025", "Dec 2025", "Jan 2026", "Feb 2026", "Mar 2026", "Apr 2026",
          "May 2026", "Jun 2026", "Jul 2026", "Aug 2026", "Sep 2026", "Oct 2026", "Nov 2026"]
SHORT_M = ["O", "N", "D", "J", "F", "M", "A", "M", "J", "J", "A", "S", "O", "N"]
TOTAL = [3.634, 4.972, 3.250, 1.203, 2.067, 2.276, 1.938, 1.030, 0.789, 0.795, 1.318, 0.723, 1.227, 1.986]
ORGANIC = [2.409, 1.404, 1.431, 0.485, 0.926, 1.576, 1.409, 0.206, 0.194, 0.233, 0.419, 0.262, 0.205, 1.448]
COMES_BACK = [1.064, 3.286, 1.637, 0.673, 1.123, 0.418, 0.242, 0.754, 0.490, 0.518, 0.702, 0.263, 0.159, 0.137]
MERCHANT = [0] * 13 + [1.2]   # NOTE: ORGANIC for Nov 2026 includes this merchant; subtract MERCHANT before summing

# Finding 2: narrowing measures of lifetime x402 value, $M (not arithmetic deductions)
# Finding 2: different counts of x402, not deductions from one another. Values in US$ millions.
MEASURES_OTHERS = [
    ("All money moved by x402, his estimate", "Erik Reppel, creator of x402, October 30, 2026. All blockchains, since May 2025.", 250.0, "about "),
    ("Processed by known payment companies", "TRM Labs, September 9, 2026. Base, Solana and Polygon since May 2025.", 52.7, ""),
    ("Of which real buying, after TRM's filter", "Removes wallets paying themselves, flows run by one or two payers, and sellers with fewer than ten buyers.", 25.6, ""),
    ("Of which likely sent by AI agents", "TRM's upper limit: 7.5% of real buying.", 1.9, "up to "),
]
REPPEL_SRC = "https://www.youtube.com/watch?v=09JLVuCbXGM&t=303s"
TRM_SRC = "https://www.trmlabs.com/trm-tech-blog/whos-actually-paying-measuring-ai-agent-payments-onchain"

# Finding 3: November value split, % of x402 value on Base
CONCENTRATION = [("One anonymous seller", 60), ("68 other sellers with 3+ buyers", 15), ("11,485 other wallets", 25)]

# Finding 4: Sep to Nov 2026, $K
CATEGORIES = [("AI computing", 123), ("Crypto token ratings (AX1)", 70), ("Trading tools", 63),
              ("Games and predictions", 35), ("Wallet and payment tools", 10), ("Data lookups", 4.4),
              ("Agent tools", 4.1), ("Gift cards (Bitrefill)", 2.9)]

# Finding 5: share of x402 payments on Base under 10 cents, %
UNDER10 = [39.3, 47.6, 90.9, 81.4, 62.9, 72.8, 92.1, 89.2, 98.4, 98.1, 97.7, 95.0, 95.8, 98.7]

# Finding 6: weekend day as share of weekday, November 2026
WEEKEND = [("x402-style payments under $1", "8.2M payments", 99), ("Other Base USDC transfers, $10 to $10,000", "62.2M transfers", 76)]

# Finding 7: facilitator gas, $K and settlements, M
GAS = [("Oct 2025", 28.1, 4.3), ("Nov 2025", 102.4, 49.1), ("Dec 2025", 16.1, 27.7), ("Jan 2026", 11.5, 6.0),
       ("Feb 2026", 3.9, 1.3), ("Mar 2026", 3.1, 1.8), ("Apr 2026", 4.4, 2.3), ("May 2026", 5.5, 3.0),
       ("Jun 2026", 22.3, 12.5), ("Jul 2026", 16.4, 11.9), ("Aug 2026", 10.2, 9.2), ("Sep 2026", 4.2, 2.2),
       ("Oct 2026", 4.8, 2.7), ("Nov 2026", 12.9, 7.7)]

# Finding 8: sub-$1 value by chain, November 2026, $
CHAINS = [("Base", 122300, "real"), ("Polygon", 56800, "farmed"), ("Solana", 6000, "other"),
          ("Avalanche", 400, "other"), ("Arbitrum", 140, "other"), ("Ethereum", 80, "other"), ("Optimism", 20, "other")]

# Finding 9: MPP on Tempo, $K
MPP_M = ["Mar 2026", "Apr 2026", "May 2026", "Jun 2026", "Jul 2026", "Aug 2026", "Sep 2026", "Oct 2026", "Nov 2026"]
MPP_REAL = [9.3, 15.2, 13.3, 15.5, 7.7, 9.9, 9.4, 6.9, 11.3]
MPP_LOOP = [0, 21.6, 59.5, 35.4, 119.7, 115.3, 0.1, 0.0, 0.0]

# Finding 10: three-month seller survival by first month, %
RET_M = ["Oct 2025", "Nov 2025", "Dec 2025", "Jan 2026", "Feb 2026", "Mar 2026", "Apr 2026", "May 2026",
         "Jun 2026", "Jul 2026", "Aug 2026"]
RET = [7.5, 7.5, 14.7, 25.0, 33.7, 28.7, 23.4, 28.8, 30.7, 31.7, 39.2]

QUOTES = {
    "ragsdale": ("A lot of the early boom there was caused by speculation. People were launching memecoins onto x402scan.",
                 "Sam Ragsdale, CEO of Merit Systems (x402scan), on Stabledash", "https://www.youtube.com/watch?v=wKgBc34CBEQ&t=1257s"),
    "hamas": ("On our side on Apify we are seeing about maybe $200 weekly traffic, mostly via x402.",
              "Matej Hamaš, Apify, at Stripe Developers", "https://www.youtube.com/watch?v=5QTHkOwZcTk&t=1047s"),
    "neville": ("It's pretty easy actually to give an agent access to all of those things. The hard part is just to make it safe.",
                "Sean Neville, Circle co-founder and CEO of Catena Labs, on Money Machines", "https://www.youtube.com/watch?v=GBgltcRMxaA&t=401s"),
    "taylor": ("Commerce has already been too early once. It might be too early now.",
               "Simon Taylor, Tempo, on Stable Takes", "https://www.youtube.com/watch?v=p_i9V8q007c&t=284s"),
    "reppel": ("I think actually the biggest problem with agentic commerce isn't the commerce, it's the agents.",
               "Erik Reppel, creator of x402, at Ai4, October 2026", "https://www.youtube.com/watch?v=09JLVuCbXGM&t=1158s"),
}

# Off-chain comparison: Stripe Link wallets for agents (Stripe analysis, posted by Ernie Tedeschi,
# Stripe's head of economic insights and research, on X, December 2, 2026). Self-reported by Stripe.
LINK_SRC = "https://x.com/ernietedeschi/status/2127898876992462854"
LINK_RUN_RATE_M = 1000          # "more than a billion-dollar annual run rate"; window not stated
ONCHAIN_ANNUAL_M = 3.0          # organic x402 commerce on Base, $200K-$260K a month, annualized
LINK_BFCM = [("October daily average", 100), ("Black Friday", 450), ("Cyber Monday", 380)]  # index, Oct avg = 100
LINK_FACTS = [("115×", "agentic spend versus September 1 levels"),
              ("4.5×", "Black Friday volume versus the October daily average; Cyber Monday was 3.8×"),
              ("41%", "of agentic shoppers over Black Friday to Cyber Monday were new"),
              ("56%", "of people who made one agentic purchase made a second; after nine purchases, 78% made a tenth"),
              ("63%", "retail share of spend on Black Friday; airfare and travel was a third before November")]

# Stripe, Ernie Tedeschi on LinkedIn, November 20, 2026 ("The agentic story on the eve of the 2026 holiday season").
# Customers whose first agentic purchase was before October 15, data through November 15, 2026.
LINK_NOV20_SRC = "https://www.linkedin.com/in/ernie-tedeschi-74ba48b/"
LINK_REPEAT = [(1, 56), (2, 63), (3, 67), (4, 70), (5, 73), (6, 74), (7, 75), (8, 77), (9, 78)]  # % making at least one more
LINK_AGENTS = "Muse, Instinct and Grok"

# Chains: x402 value through registered x402scan facilitators, US$ millions (Base: TOTAL; Solana: fee-payer match). Nov 2025 to Nov 2026.
CH_M = MONTHS[1:]
CH_SHORT = SHORT_M[1:]
SOL_TOTAL = [1.09, 6.33, 0.763, 0.194, 0.170, 0.133, 0.134, 0.227, 0.087, 0.450, 0.427, 0.393, 0.279]
USDC_SHARE = 99.3   # Circle, Q2 2026 results, share of x402 payment volume settled in USDC
USDC_SRC = "https://crypto.news/usdc-powers-99-3-percent-of-x402-ai-agent-payments/"
FIREBLOCKS_OCT_K = 274   # Fireblocks, agent payments across 12 chains, October 2026, US$ thousands
