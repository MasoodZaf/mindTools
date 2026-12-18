"""Plain-English text for the CalcHive calculator pages, used by build_calchive.py.

CONTENT[id] overrides that tool's definition, table, FAQs and so on, and adds "sections"
(heading, HTML). Every figure in a worked example is calculated here, with the same rules as
CalcHive/app.js, so the text can't drift away from the calculator.
Rates and rules: India FY 2026-27, Pakistan tax year 2027. Review both every year.
"""
import math


# ---------- HTML helpers ----------
def table(headers, rows):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="aeo-table-wrap"><table class="aeo-table"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def ul(*items):
    return '<ul class="aeo-steps">' + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def ol(*items):
    return '<ol class="aeo-steps">' + "".join(f"<li>{i}</li>" for i in items) + "</ol>"


def p(*paras):
    return "".join(f"<p>{x}</p>" for x in paras)


# ---------- Number formats ----------
def half_up(v):
    return math.floor(v + 0.5)


def inr(v):
    """Indian grouping: 1234567 -> ₹12,34,567"""
    s = str(half_up(v))
    head, tail = s[:-3], s[-3:]
    while len(head) > 2:
        head, tail = head[:-2], head[-2:] + "," + tail
    return "₹" + (head + "," + tail if head else tail)


def rs(v):
    return f"Rs {half_up(v):,}"


# ---------- Loans ----------
def emi(loan, rate, months):
    r = rate / 1200
    return loan / months if r == 0 else loan * r * (1 + r) ** months / ((1 + r) ** months - 1)


def run_loan(loan, rate, pay, extra=0, yearly=0):
    """Months, total interest and the yearly rows for a loan paid with pay + extra each month."""
    bal, total, n, rows, yi, yp = loan, 0, 0, [], 0, 0
    while bal > 0.005:
        n += 1
        i = bal * rate / 1200
        paid = min(bal + i, pay + extra + (yearly if n % 12 == 0 else 0))
        bal, total, yi, yp = bal + i - paid, total + i, yi + i, yp + paid - i
        if n % 12 == 0 or bal <= 0.005:
            rows.append((yp, yi, max(0, bal)))
            yi = yp = 0
    return n, total, rows


def reducing_rate(flat, years):
    """The ordinary yearly rate that gives the same payment as a flat rate."""
    n, pay = years * 12, (1 + flat / 100 * years) / (years * 12)
    lo, hi = 0.01, 100
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if emi(1, mid, n) < pay else (lo, mid)
    return lo


def months_text(n):
    y, m = divmod(n, 12)
    parts = ([f"{y} year{'s' if y != 1 else ''}"] if y else []) + ([f"{m} month{'s' if m != 1 else ''}"] if m else [])
    return " and ".join(parts)


# ---------- India income tax, FY 2026-27 ----------
def slab_tax(income, slabs):
    tax = 0
    for band, rate in slabs:
        part = min(income, band)
        tax += part * rate
        income -= part
        if income <= 0:
            break
    return tax


INF = float("inf")
NEW = [(400000, 0), (400000, .05), (400000, .10), (400000, .15), (400000, .20), (400000, .25), (INF, .30)]
OLD = [(250000, 0), (250000, .05), (500000, .20), (INF, .30)]


def _with_cess(tax, taxable):
    # Surcharge starts above ₹50 lakh of taxable income. No example here goes that far.
    assert taxable <= 5e6, taxable
    return half_up(tax * 1.04)


def new_tax(gross):
    t = max(0, gross - 75000)
    return _with_cess(0 if t <= 1200000 else min(slab_tax(t, NEW), t - 1200000), t)


def old_tax(gross, deductions):
    t = max(0, gross - 50000 - deductions)
    return _with_cess(0 if t <= 500000 else slab_tax(t, OLD), t)


def break_even(gross):
    """Smallest deduction (to the next ₹1,000) at which the old regime costs no more than the new one."""
    d = 0
    while old_tax(gross, d) > new_tax(gross):
        d += 1000
    return d


def in_hand(gross, epf=None):
    epf = gross * .06 if epf is None else epf
    return (gross - new_tax(gross) - epf) / 12


# ---------- Pakistan income tax, tax year 2027 ----------
PK = {"salary": [(600000, 1), (1200000, 11), (2200000, 20), (3200000, 25), (4100000, 29), (5600000, 32), (7000000, 35)],
      "business": [(600000, 15), (1200000, 20), (1600000, 30), (3200000, 40), (5600000, 45)]}


def pk_tax(income, kind="salary"):
    assert income <= 1e7, "surcharge not handled here"
    slabs, tax = PK[kind], 0
    for i, (start, rate) in enumerate(slabs):
        end = slabs[i + 1][0] if i + 1 < len(slabs) else INF
        tax += max(0, min(income, end) - start) * rate / 100
    return half_up(tax)


CONTENT = {}

# ====================================================================== EMI
L, R = 500000, 8.5
_e = emi(L, R, 60)
_n, _int, _rows = run_loan(L, R, _e)
_x_n, _x_int, _ = run_loan(L, R, _e, extra=2000)
_first_i = L * R / 1200
_flat_total = L * .10 * 5

CONTENT["emi"] = {
    "meta_desc": "Work out the monthly payment on a home, car or personal loan, see how much of it is interest, and find out what a longer loan or extra payments would do.",
    "sub": "Find the monthly payment on any loan, the total interest, and how much of what you pay goes to the bank.",
    "info": """<div class="cv-info-title">Before You Borrow</div>
<div class="info-block"><h4>Interest Comes First</h4><p>Each payment covers that month's interest first. Only the rest brings the loan down, so early payments clear less of it.</p></div>
<div class="info-block"><h4>A Common Limit</h4><p>Many lenders like all your loan payments together to stay under about 36% of your income before tax.</p></div>""",
    "definition": "EMI stands for equated monthly installment. It is the fixed amount you pay the lender each month until the loan is finished. Part of every payment is interest on what you still owe, and the rest pays back the money you borrowed. Home, car, education and personal loans usually work this way.",
    "example": f"P is the loan, r is the yearly rate ÷ 12 ÷ 100, and n is the number of months. For {inr(L)} at {R}% over 5 years, r is 0.0070833 and n is 60. The EMI is {inr(_e)}, you pay back {inr(_e * 60)} in total, and {inr(_int)} of that is interest.",
    "table_title": "Monthly EMI for every 1,00,000 you borrow",
    "table_headers": ["Interest rate", "3 years", "5 years", "10 years", "20 years"],
    "table_rows": [[f"{r}%"] + [f"{half_up(emi(100000, r, y * 12)):,}" for y in (3, 5, 10, 20)] for r in (7.5, 8.5, 10, 12, 15)],
    "sections": [
        ("How to use the calculator",
         ol("<strong>Loan amount:</strong> enter what you will borrow, not the full price. Take off your down payment first.",
            "<strong>Interest rate:</strong> use the yearly rate in your loan offer. Check that it isn't a flat rate, which is explained below.",
            "<strong>Loan length:</strong> enter years. Use 1.5 for 18 months.")
         + p("The table above helps with quick sums. If you want to borrow 7,00,000, multiply the figure for your rate and length by 7. The maths is the same in any currency.")),
        ("Where your money goes each year",
         p(f"Take the {inr(L)} loan at {R}%. In the first month the interest is {inr(_first_i)}, so only {inr(half_up(_e) - half_up(_first_i))} of your {inr(_e)} payment reduces the loan. As the balance falls, the interest falls too, and more of each payment goes towards the loan.")
         + table(["Year", "Loan paid back", "Interest paid", "Still owed"], [[i + 1, inr(a), inr(b), inr(c)] for i, (a, b, c) in enumerate(_rows)])
         + p(f"In year 1 you pay {inr(_rows[0][1])} in interest. In year 5 it is {inr(_rows[4][1])}. This is why extra payments save the most when you make them early.")),
        ("A longer loan has a smaller EMI but costs more",
         p(f"Here is the same {inr(L)} at {R}%, paid back over different lengths.")
         + table(["Loan length", "Monthly EMI", "Total interest"], [[f"{y} years", inr(emi(L, R, y * 12)), inr(emi(L, R, y * 12) * y * 12 - L)] for y in (3, 5, 7, 10)])
         + p(f"Going from 5 years to 10 cuts the EMI by {inr(_e - emi(L, R, 120))} a month, but you pay {inr(emi(L, R, 120) * 120 - L - _int)} more in interest. A good rule is to choose the shortest loan whose EMI you can still pay in a bad month.")),
        ("Watch out for flat rates",
         p("Some car, shop and personal loans are sold with a flat rate. A flat rate charges interest on the full amount for the whole loan, even after you have paid most of it back. It looks low, but it isn't.",
           f"Borrow {inr(L)} at a flat 10% for 5 years and the interest is {inr(_flat_total)}. With an ordinary 10% loan it is {inr(emi(L, 10, 60) * 60 - L)}.")
         + table(["Loan length", "A flat 10% is the same as an ordinary rate of"], [[f"{y} year{'s' if y > 1 else ''}", f"{reducing_rate(10, y):.1f}%"] for y in (1, 3, 5, 7)])
         + p("Before you compare two loans, ask each lender for the reducing-balance rate, or for the yearly cost with all fees included.")),
        ("What extra payments save",
         p(f"Add {inr(2000)} a month to the {inr(L)} loan above and it ends after {months_text(_x_n)} instead of 5 years. You save {inr(_int - _x_int)} in interest.",
           "After an extra payment, a lender can either shorten the loan or lower the EMI. Shortening it saves more. Ask which one they will do, and get it in writing.",
           "In India, the Reserve Bank's rules stop lenders from charging individuals a fee for paying early on a floating-rate loan that isn't for business, if the loan was approved or renewed on or after 1 January 2026. Fixed-rate loans can still have a fee, so check your agreement.")),
        ("Costs the EMI doesn't show",
         ul("A processing fee, often taken out of the loan before you receive it",
            "Insurance sold together with the loan",
            "Interest for the days between getting the money and your first full month",
            "Late payment charges")
         + p("Two loans with the same EMI can cost different amounts because of these. Ask for one figure that includes everything.")),
    ],
    "faqs": [
        ("How do I work out the monthly rate in the EMI formula?", "Divide the yearly rate by 12, then by 100. For 9% a year, that is 9 ÷ 12 ÷ 100 = 0.0075."),
        ("Why is most of my first EMI interest?", "Interest is charged on what you still owe, and you owe the most at the start. On long loans such as home loans, more than half of the early payments can be interest."),
        ("Can my EMI change during the loan?", "Yes, if the rate is floating. When the rate goes up, the lender may raise the EMI or keep it the same and make the loan longer. With a fixed rate it stays the same."),
        ("Is a no-cost EMI really free?", "Not always. The payments may have no interest, but you could lose a cash discount or pay a processing fee. Compare the total you pay with the cash price."),
        ("How big an EMI can I afford?", "A common guide is to keep all your loan payments under about 36% of your income before tax. With an income of 1,00,000 a month, that is 36,000 for every loan together. If your income changes from month to month, aim lower."),
    ],
    "source": "Standard reducing-balance loan formula. Early payment rule: Reserve Bank of India (Pre-payment Charges on Loans) Directions, 2025.",
}

# ====================================================================== MORTGAGE
PRICE, LOAN, MR = 5000000, 4000000, 8.5
_m = emi(LOAN, MR, 240)
_mn, _mint, _mrows = run_loan(LOAN, MR, _m)
_mx_n, _mx_int, _ = run_loan(LOAN, MR, _m, yearly=_m)
_half = next(i + 1 for i, r in enumerate(_mrows) if r[2] <= LOAN / 2)

CONTENT["mortgage"] = {
    "meta_desc": "Work out the monthly payment on a home loan after your down payment, the total interest, and what a bigger deposit, shorter loan or higher rate would change.",
    "sub": "Enter the price, your down payment, the rate and the years to see your monthly payment and the full cost of the loan.",
    "info": """<div class="cv-info-title">Home Buying Tips</div>
<div class="info-block"><h4>A 20% Down Payment</h4><p>Paying 20% yourself often gets you a better rate. In the US it also means you normally don't need private mortgage insurance.</p></div>
"""+f"""<div class="info-block"><h4>One Extra Payment a Year</h4><p>On a 20-year loan at 8.5%, one extra monthly payment each year ends the loan {months_text(240 - _mx_n)} early.</p></div>""",
    "definition": "A home loan, or mortgage, covers the part of the price you don't pay yourself. You pay it back in equal monthly payments over many years. Each payment covers that month's interest first, and the rest lowers what you owe. If you stop paying, the lender can take the home.",
    "example": f"A home costs 5,000,000 and you pay 1,000,000 yourself, so the loan is 4,000,000. At {MR}% over 20 years (240 payments), you pay {half_up(_m):,} a month. The total interest is {half_up(_mint):,}, which is more than the loan itself.",
    "table_title": "The same loan over 15, 20, 25 and 30 years (for every 1,000,000 borrowed at 8.5%)",
    "table_headers": ["Loan length", "Monthly payment", "Total interest", "Interest compared with the loan"],
    "table_rows": [[f"{y} years", f"{half_up(emi(1e6, MR, y * 12)):,}", f"{half_up(emi(1e6, MR, y * 12) * y * 12 - 1e6):,}", f"{(emi(1e6, MR, y * 12) * y * 12 / 1e6 - 1) * 100:.0f}%"] for y in (15, 20, 25, 30)],
    "sections": [
        ("How to use the calculator",
         ol("<strong>Price:</strong> the price of the home, without taxes and fees.",
            "<strong>Down payment:</strong> the part you pay yourself. Keep some savings back for moving, repairs and the costs listed below.",
            "<strong>Interest rate:</strong> the yearly rate. If it is fixed for only a few years, try a higher rate as well.",
            "<strong>Loan length:</strong> in years. Compare two or three lengths before you decide.")),
        ("How slowly a home loan goes down",
         p(f"This is the 4,000,000 loan at {MR}% over 20 years.")
         + table(["After", "Paid to the lender", "Of that, interest", "Still owed"],
                 [[f"{y} year" + ("s" if y > 1 else ""), f"{half_up(_m * 12 * y):,}", f"{half_up(sum(r[1] for r in _mrows[:y])):,}", f"{half_up(_mrows[y - 1][2]):,}"] for y in (1, 5, 10, 15, 20)])
         + p(f"After 10 years you are halfway through the loan, but you still owe {_mrows[9][2] / LOAN * 100:.0f}% of it. You only pay off half in year {_half}. Keep this in mind if you may sell after a few years: you will own less of the home than you might expect.")),
        ("What a bigger down payment does",
         table(["Down payment on 5,000,000", "Loan", "Monthly payment", "Total interest"],
               [[f"{d}%", f"{half_up(PRICE * (100 - d) / 100):,}", f"{half_up(emi(PRICE * (100 - d) / 100, MR, 240)):,}", f"{half_up(emi(PRICE * (100 - d) / 100, MR, 240) * 240 - PRICE * (100 - d) / 100):,}"] for d in (10, 20, 30, 40)])
         + p("These figures use the same rate in every row. In real life a bigger down payment may also get you a lower rate.")),
        ("What if the rate goes up?",
         p("Many home loans have a rate that can change. Before you sign, check that you could still pay if it rose by one or two points.")
         + table(["Rate", "Monthly payment", "Change"], [[f"{r}%", f"{half_up(emi(LOAN, r, 240)):,}", "—" if r == MR else f"{half_up(emi(LOAN, r, 240)) - half_up(_m):+,}".replace("-", "−")] for r in (7.5, 8.5, 9.5, 10.5)])
         + p("Some lenders keep your payment the same when the rate rises and make the loan longer instead. That feels easier, but you pay much more interest. Ask your lender what they do.")),
        ("Paying the loan off early",
         p(f"Make one extra monthly payment each year on this loan and it ends after {months_text(_mx_n)} instead of 20 years. You save {half_up(_mint - _mx_int):,} in interest.",
           "Check three things first: whether there is a fee for paying early, whether the extra money goes towards the loan and not future payments, and whether you have a more expensive debt, such as a credit card, to clear before this one.")),
        ("Costs to add to your budget",
         ul("Property tax and home insurance",
            "Repairs, and building or society charges",
            "Stamp duty or transfer tax, registration and legal fees, which are usually paid at the start",
            "Mortgage insurance, if your down payment is small")
         + p("This calculator covers only the loan and its interest. Add these costs to see what the home will really cost each month.")),
    ],
    "faqs": [
        ("Why is the interest more than the loan?", f"You borrow a large amount for a long time. At {MR}% over 20 years, the interest comes to about {_mint / LOAN * 100:.0f}% of the loan. Over 15 years it is about {(emi(1e6, MR, 180) * 180 / 1e6 - 1) * 100:.0f}%."),
        ("Is a 15-year or a 20-year loan better?", f"At {MR}%, the 15-year payment is about {(emi(1e6, MR, 180) / emi(1e6, MR, 240) - 1) * 100:.0f}% higher, but the total interest is about {(1 - (emi(1e6, MR, 180) * 180 - 1e6) / (emi(1e6, MR, 240) * 240 - 1e6)) * 100:.0f}% lower. If the higher payment feels tight, take the longer loan and pay extra when you can."),
        ("What is loan-to-value (LTV)?", "It is the loan as a share of the home's price. A 4,000,000 loan on a 5,000,000 home has an LTV of 80%. Lenders often give better rates when it is lower."),
        ("Is a fixed or a floating rate better?", "A fixed rate keeps your payment the same, which makes planning easier, but it often starts higher. A floating rate can go down or up. If a higher payment would cause you real trouble, the fixed rate is safer."),
        ("Can I use this calculator in any country?", "Yes, for an ordinary loan with equal monthly payments. Choose your currency at the top. Some countries work out interest differently, so your lender's figure may be a little different."),
    ],
    "source": "Standard reducing-balance loan formula, with monthly payments and a rate that stays the same.",
}

# ====================================================================== INDIA TAX
G = 1500000
_new15, _old15 = new_tax(G), old_tax(G, 400000)
_t16 = 1600000 - 75000
assert _new15 == 97500 and _old15 == 132600
_relief_gross = 1285000
_relief_slab = slab_tax(1210000, NEW)
BE = [(g, new_tax(g), break_even(g)) for g in (1300000, 1500000, 1800000, 2000000, 2475000, 3000000, 4000000)]
_hra_basic, _hra, _rent = 600000, 300000, 264000
_hra_free = min(_hra, _rent - _hra_basic * .1, _hra_basic * .5)

CONTENT["tax"] = {
    "meta_desc": "Compare your income tax in India under the new and old regimes for FY 2026-27, and see how much you need in deductions before the old regime is cheaper.",
    "sub": "See your income tax under India's new and old regimes side by side, and which one costs you less.",
    "definition": "In India you can choose between two ways of working out income tax. The new regime has lower rates but allows few deductions, and you get it unless you ask for the other one. The old regime has higher rates but lets you take off things like house rent, insurance and some savings. This calculator works out both for a resident under 60 with a salary.",
    "example": f"Worked example (new regime): a salary of {inr(1600000)} less the {inr(75000)} standard deduction leaves {inr(_t16)}. The tax is nothing on the first ₹4 lakh, {inr(20000)} on the next ₹4 lakh, {inr(40000)} on the next, and 15% of the last {inr(_t16 - 1200000)}, which is {inr((_t16 - 1200000) * .15)}. That makes {inr(slab_tax(_t16, NEW))}. With the 4% cess, you pay {inr(new_tax(1600000))}.",
    "table_title": "Income tax slabs for FY 2026-27",
    "table_headers": ["Taxable income", "New regime", "Old regime (under 60)"],
    "table_rows": [
        ["Up to ₹2,50,000", "No tax", "No tax"],
        ["₹2,50,001 – ₹4,00,000", "No tax", "5%"],
        ["₹4,00,001 – ₹5,00,000", "5%", "5%"],
        ["₹5,00,001 – ₹8,00,000", "5%", "20%"],
        ["₹8,00,001 – ₹10,00,000", "10%", "20%"],
        ["₹10,00,001 – ₹12,00,000", "10%", "30%"],
        ["₹12,00,001 – ₹16,00,000", "15%", "30%"],
        ["₹16,00,001 – ₹20,00,000", "20%", "30%"],
        ["₹20,00,001 – ₹24,00,000", "25%", "30%"],
        ["Above ₹24,00,000", "30%", "30%"],
    ],
    "sections": [
        ("What the slabs mean for you",
         p("Each rate applies only to the part of your income inside that slab. Moving into a higher slab never makes your whole income taxed at the higher rate.",
           "A rebate then cancels the tax for lower incomes. In the new regime you pay nothing if your taxable income is ₹12 lakh or less. In the old regime the limit is ₹5 lakh. The 4% health and education cess is added to whatever tax is left, and people with taxable income above ₹50 lakh also pay a surcharge.")),
        ("How to fill in the calculator",
         ol("<strong>Income:</strong> your gross salary for the year. Don't take off the standard deduction, because the calculator does that for you.",
            "<strong>80C:</strong> your own EPF, PPF, life insurance, children's tuition fees, home loan principal and similar, up to ₹1.5 lakh in total.",
            "<strong>HRA or home loan interest:</strong> the part of your house rent allowance that is tax-free, not the whole allowance. An example is below.",
            "<strong>80D and NPS:</strong> health insurance premiums, and up to ₹50,000 of your own extra NPS payments.")
         + p("The last three only affect the old regime.")),
        ("How much in deductions makes the old regime cheaper?",
         p("This table shows the deductions you need before the old regime costs the same as the new one. They are on top of the standard deduction. With more than this, choose the old regime.")
         + table(["Gross salary", "New regime tax", "Deductions needed"], [[inr(g), inr(t), inr(d)] for g, t, d in BE])
         + p(f"From {inr(2475000)} upwards the figure stays at {inr(BE[4][2])}, because both regimes then charge 30% on the last part of your income. The table stops before the surcharge starts. Most people reach these amounts only with a high rent or a large home loan. With a gross salary up to {inr(1275000)}, the new regime already brings the tax to zero.")),
        ("An example with rent and savings",
         p(f"Asha earns {inr(G)} a year. She has {inr(150000)} under 80C, {inr(200000)} of tax-free HRA and {inr(50000)} of health insurance and NPS.")
         + table(["", "New regime", "Old regime"], [
             ["Gross salary", inr(G), inr(G)],
             ["Standard deduction", inr(75000), inr(50000)],
             ["Other deductions", "₹0", inr(400000)],
             ["Taxable income", inr(G - 75000), inr(G - 450000)],
             ["Tax with cess", inr(_new15), inr(_old15)]])
         + p(f"The new regime saves Asha {inr(_old15 - _new15)}, even though she has {inr(400000)} in deductions. The table above shows she would need {inr(break_even(G))}.")),
        ("How to work out tax-free HRA",
         p("In the old regime, the tax-free part of your house rent allowance is the smallest of these three amounts:")
         + ul("The HRA you actually received", "Your rent for the year minus 10% of your basic pay", "50% of your basic pay in the eight listed cities, or 40% anywhere else")
         + p("From 1 April 2026 the eight cities are Delhi, Mumbai, Kolkata, Chennai, Bengaluru, Hyderabad, Pune and Ahmedabad. Basic pay here includes dearness allowance if it counts towards your retirement benefits.",
             f"Example: basic pay is {inr(_hra_basic)}, HRA is {inr(_hra)} and rent is {inr(_rent)} a year, or {inr(_rent / 12)} a month, in Pune. The three amounts are {inr(_hra)}, {inr(_rent - _hra_basic * .1)} and {inr(_hra_basic * .5)}. The smallest, {inr(_hra_free)}, is tax-free. Enter that in the calculator.")),
        ("Just over the ₹12 lakh limit",
         p(f"Suppose your gross salary is {inr(_relief_gross)}, so your taxable income is {inr(1210000)}. The slabs alone give {inr(_relief_slab)} of tax, for going only {inr(10000)} over the limit. The law prevents this with marginal relief: the tax can't be more than the amount you went over. You pay {inr(10000)} plus cess, which is {inr(new_tax(_relief_gross))}. The calculator does this for you.")),
    ],
    "faqs": [
        ("Which regime is better for FY 2026-27?", f"For most people with few deductions, the new one. At {inr(G)} you need about {inr(break_even(G))} in deductions before the old regime costs less, and at {inr(2475000)} or more you need about {inr(BE[4][2])}."),
        ("Did the tax rates change for FY 2026-27?", "No. The slabs, rebate and surcharge are the same as in FY 2025-26. What changed is the law itself: the Income-tax Act 2025 replaced the 1961 Act on 1 April 2026, so many section numbers are new. We still say 80C and 80D because most people know those names."),
        ("Can I switch between the regimes every year?", "Yes, if you have a salary and no business income. You choose when you file your return, even if your employer used the other one during the year. People with business income can't switch back and forth freely."),
        ("What is the surcharge on income above ₹50 lakh?", "It is an extra charge on the tax itself: 10% when taxable income is above ₹50 lakh, 15% above ₹1 crore and 25% above ₹2 crore. In the old regime it rises to 37% above ₹5 crore. The calculator includes it, with marginal relief."),
        ("Does the rebate cover profit from shares?", "Not in the new regime. The rebate only cancels tax worked out with the normal slabs. Tax at special rates, such as on gains from shares, still has to be paid, and this calculator doesn't include it."),
        ("Can I claim my employer's NPS payments in the new regime?", "Yes. In the new regime you can deduct what your employer pays into NPS, up to 14% of your basic pay and dearness allowance. In the old regime the limit is 10% if you work for a private company. Your own NPS payments count only in the old regime. This calculator has no box for your employer's payments, so your real tax may be a little lower."),
        ("What about people aged 60 and over?", "In the old regime they have a higher tax-free limit, which this calculator doesn't include. The new regime is the same for every age."),
    ],
    "source": "Income-tax Act 2025, Finance Act 2026 and Income-tax Rules 2026 (India).",
}

# ====================================================================== INDIA SALARY
SG = (800000, 1200000, 1275000, 1600000, 2000000, 2400000, 3600000)
_s15, _s12 = in_hand(1500000), in_hand(1200000)
_CTC = 1500000
_basic = 600000
_emp_pf, _grat = _basic * .12, _basic * 15 / 26 / 12
_gross = _CTC - _emp_pf - _grat
_capped = in_hand(1600000, 36000)

CONTENT["salary"] = {
    "meta_desc": "Work out your monthly in-hand salary in India for FY 2026-27 after income tax and EPF, and see why it is lower than your CTC.",
    "sub": "Turn your yearly gross salary into monthly in-hand pay, after income tax and EPF, for India in FY 2026-27.",
    "info": """<div class="cv-info-title">Good to Know</div>
<div class="info-block"><h4>No Tax up to ₹12.75 Lakh</h4><p>In the new regime, a ₹75,000 standard deduction and a rebate mean you pay no income tax on a salary up to this amount.</p></div>
<div class="info-block"><h4>EPF</h4><p>Your share is normally 12% of basic pay. The calculator takes basic pay as half of your gross salary.</p></div>""",
    "definition": "In-hand salary, or take-home pay, is what reaches your bank account each month. It is your gross salary minus income tax and your own provident fund (EPF) share. It is always less than your CTC, because CTC also counts money your employer pays on your behalf.",
    "example": f"Worked example: with a gross salary of {inr(1200000)} in the new regime, taxable income is {inr(1125000)}, so there is no income tax. EPF at 12% of {inr(600000)} basic pay is {inr(72000)} a year. That leaves {inr(1128000)}, or {inr(_s12)} a month.",
    "table_title": "In-hand salary for FY 2026-27 (new regime, 12% EPF)",
    "table_headers": ["Gross salary per year", "Income tax", "Your EPF", "In hand per month"],
    "table_rows": [[inr(g), inr(new_tax(g)), inr(g * .06), inr(in_hand(g))] for g in SG],
    "sections": [
        ("CTC, gross and in-hand: what's the difference?",
         ul("<strong>CTC</strong> is everything you cost the company. It often includes the employer's EPF share, gratuity, insurance and the full yearly bonus.",
            "<strong>Gross salary</strong> is your pay before anything is taken off. This is what you enter here.",
            "<strong>In-hand salary</strong> is what is left after tax, EPF and other deductions.")
         + p(f"Say your offer is {inr(_CTC)} CTC with basic pay of {inr(_basic)}. If the CTC includes 12% employer EPF ({inr(_emp_pf)}) and gratuity ({inr(_grat)}), your gross salary is only {inr(_gross)}. Enter that figure, not the CTC. Otherwise the result will be too high.")),
        ("How to use the calculator",
         ol("<strong>Gross salary:</strong> for the full year. Take the employer's EPF and gratuity off your CTC first.",
            "<strong>Tax regime:</strong> choose New unless you have large deductions. Our <a href=\"/tax-calculator\">income tax calculator</a> compares the two.",
            "<strong>EPF rate:</strong> leave it at 12%, or change it so that the yearly EPF matches your payslip.")),
        ("If your EPF is based on the limit",
         p(f"Many employers take 12% of your full basic pay. Others take it only up to the legal pay limit, which went up from {inr(15000)} to {inr(25000)} a month on 17 September 2026. In that case your share is at most {inr(3000)} a month.",
           f"This changes your in-hand pay. At {inr(1600000)} gross, EPF on the full basic pay gives {inr(in_hand(1600000))} a month. With EPF at the limit it is {inr(_capped)}. The extra EPF isn't lost, because it goes into your own savings and earns interest.",
           f"To show the limit in the calculator, divide {inr(36000)} by half your gross salary. For {inr(1600000)}, that is 4.5%. Type 4.5 in the EPF box.")),
        ("What a raise is really worth",
         p(f"Going from {inr(1200000)} to {inr(1500000)} gross is a 25% raise, or {inr(25000)} more a month before deductions. In hand, you go from {inr(_s12)} to {inr(_s15)}, which is {inr(_s15 - _s12)} more, or {(_s15 / _s12 - 1) * 100:.0f}%. The difference goes to income tax, which starts above {inr(1275000)}, and to a higher EPF share.",
           "When you compare two offers, compare the monthly in-hand pay, and treat any bonus that isn't guaranteed separately.")),
        ("Why your payslip may be different",
         ul("<strong>Professional tax:</strong> some states take up to ₹2,500 a year.",
            "<strong>Bonus months:</strong> a bonus raises your yearly income, so more tax is taken.",
            "<strong>Starting mid-year:</strong> tax depends on what you earn from April to March. If you change jobs, tell the new employer what you earned before, or you may owe tax later.",
            "<strong>Other deductions:</strong> health insurance, meals, transport or a company loan.",
            "<strong>Basic pay:</strong> if yours isn't half of gross, your EPF will be different.")),
        ("How to check your own payslip",
         p(f"Take the {inr(1600000)} salary. Gross pay is {inr(1600000 / 12)} a month. Income tax is {inr(new_tax(1600000))} a year, so about {inr(new_tax(1600000) / 12)} a month. EPF is {inr(96000 / 12)} a month. What is left is {inr(in_hand(1600000))}. If your payslip is far from this, compare it line by line and ask your payroll team about the part you can't explain.")),
    ],
    "faqs": [
        ("Why do I pay no income tax up to ₹12.75 lakh?", "The ₹75,000 standard deduction brings ₹12,75,000 down to ₹12,00,000 of taxable income. At that level a rebate cancels the whole tax in the new regime."),
        ("What happens if I earn slightly more than ₹12.75 lakh?", f"You pay only a small amount. The tax can't be more than the income above the limit, plus 4% cess. For example, at {inr(_relief_gross)} the tax is {inr(new_tax(_relief_gross))} for the year."),
        ("Is the employer's EPF part of my in-hand salary?", "No. It goes straight into your EPF account. It is often counted in your CTC, which is one reason CTC looks much higher than your pay."),
        ("Is professional tax included?", "No. It depends on your state. Where it applies, it is usually about ₹200 a month and at most ₹2,500 a year."),
        ("Should I choose the old regime?", f"Only if your deductions are large. At {inr(1500000)} you need about {inr(break_even(1500000))} on top of the standard deduction before it costs less."),
    ],
    "source": "Income-tax Act 2025 and Finance Act 2026 (India), and the EPF pay limit in force from 17 September 2026.",
}

# ====================================================================== PAKISTAN SALARY (adds to the existing page)
_pb = 200000
_py, _pyb = pk_tax(_pb * 12), pk_tax(_pb * 13)
_pjoin = pk_tax(_pb * 6)
_praise = (180000, 200000)
_pr = [a - pk_tax(a * 12) / 12 for a in _praise]
_med_tax = pk_tax((_pb - 12000) * 12)

CONTENT["pakistan-salary"] = {
    "sections": [
        ("How to use the calculator",
         ol("<strong>Gross monthly salary:</strong> your pay before any deductions, with all taxable allowances added.",
            "<strong>Medical allowance:</strong> only the tax-free part, which is at most 10% of your basic pay. Put 0 if you aren't sure.",
            "<strong>EOBI:</strong> Rs 407 a month if it is taken from your pay, or 0 if not.",
            "<strong>Other deductions:</strong> your own provident fund share, a loan from your employer, and so on.")),
        ("What a raise is worth after tax",
         p(f"A higher slab never lowers your pay, because the higher rate applies only to the part above the limit. Suppose your salary goes from {rs(_praise[0])} to {rs(_praise[1])} a month. Your yearly pay then passes the Rs 2,200,000 limit, where the rate goes from 11% to 20%.",
           f"Your pay after tax goes from {rs(_pr[0])} to {rs(_pr[1])}. You keep {rs(_pr[1] - _pr[0])} of the {rs(_praise[1] - _praise[0])} raise.")),
        ("What a bonus does to your tax",
         p(f"A bonus counts as salary for the year. On {rs(_pb)} a month, your yearly tax is {rs(_py)}. Add a bonus of one month's pay and it is {rs(_pyb)}. The tax on the bonus is {rs(_pyb - _py)}, so {rs(_pb - (_pyb - _py))} of it is yours.",
           "Some employers take all of this tax in the month they pay the bonus. Others spread it over the rest of the year. The total for the year is the same.")),
        ("If you start work during the year",
         p(f"The tax year runs from July to June, and the tax depends on what you earn in that time. If you start in January on {rs(_pb)} a month, you earn {rs(_pb * 6)} by the end of June. The tax on that is {rs(_pjoin)}, or {rs(_pjoin / 6)} a month, not the {rs(_py / 12)} a month that this calculator shows for a full year.",
           "If you had another job earlier in the same tax year, give your new employer the details of that salary and tax. Otherwise too little may be taken, and you would have to pay the rest when you file.")),
        ("Medical allowance: an example",
         p(f"Your gross salary is {rs(_pb)}, with basic pay of Rs 120,000 and a medical allowance of Rs 12,000. The allowance is exactly 10% of basic pay, so all of it is tax-free if your job gives you no other medical cover. Your yearly tax falls from {rs(_py)} to {rs(_med_tax)}, which is {rs((_py - _med_tax) / 12)} less each month.")),
    ],
}

# ====================================================================== PAKISTAN TAX (adds to the existing page)
_T = 3000000
assert _T * .8 == 2400000
CONTENT["pakistan-income-tax"] = {
    "sections": [
        ("How slabs work, step by step",
         p("Here is the tax on a taxable salary of Rs 3,600,000, slab by slab.")
         + table(["Part of your income", "Rate", "Tax"], [
             ["First Rs 600,000", "0%", "Rs 0"],
             ["Next Rs 600,000", "1%", rs(6000)],
             ["Next Rs 1,000,000", "11%", rs(110000)],
             ["Next Rs 1,000,000", "20%", rs(200000)],
             ["Last Rs 400,000", "25%", rs(100000)],
             ["Total", "", rs(pk_tax(3600000))]])
         + p(f"The highest rate is 25%, but the tax is only {pk_tax(3600000) / 36000:.1f}% of the whole income. The fixed amounts in the FBR table, such as Rs 316,000, are simply the tax on all the lower slabs added up.")),
        ("The 75% rule can change your tax a lot",
         p(f"If you have a job and a business, the share that comes from salary decides which rates you pay. Take two people who each have a taxable income of {rs(_T)}.")
         + table(["", "Salary", "Other income", "Rates used", "Tax"], [
             ["Person A", "Rs 2,400,000 (80%)", "Rs 600,000", "Salaried", rs(pk_tax(_T))],
             ["Person B", "Rs 2,100,000 (70%)", "Rs 900,000", "Business", rs(pk_tax(_T, "business"))]])
         + p(f"They have the same income, but Person B pays {rs(pk_tax(_T, 'business') - pk_tax(_T))} more. If you are close to 75%, speak to a tax adviser before the tax year ends.")),
        ("What to enter as taxable income",
         ul("<strong>Salary:</strong> your yearly pay, without any tax-free part such as a qualifying medical allowance.",
            "<strong>Business:</strong> your profit, which is sales minus the costs the tax law allows. Don't enter your total sales.",
            "<strong>Leave out</strong> income taxed under its own rules, such as bank profit and dividends. Those need a separate calculation.")),
        ("Tax that has already been taken",
         p("The calculator shows your full tax for the year. You may have paid some of it already. Employers take tax from salaries each month, and tax is also collected on some phone bills, vehicle payments and other items.",
           "Keep the certificates or receipts. When you file your return, you may be able to set tax that counts as an advance payment against the total, and pay only the difference.")),
    ],
}

# ====================================================================== GPA
GP = [("A+ / A", "4.0", "93 – 100%"), ("A−", "3.7", "90 – 92%"), ("B+", "3.3", "87 – 89%"), ("B", "3.0", "83 – 86%"), ("B−", "2.7", "80 – 82%"),
      ("C+", "2.3", "77 – 79%"), ("C", "2.0", "73 – 76%"), ("C−", "1.7", "70 – 72%"), ("D+", "1.3", "67 – 69%"), ("D", "1.0", "60 – 66%"), ("F", "0.0", "Below 60%")]
_def = [("Mathematics", 3.8, 4), ("Computer Science", 4.0, 4), ("Economics", 3.5, 3), ("Writing Seminar", 3.7, 3)]
_qp, _cr = sum(g * c for _, g, c in _def), sum(c for _, _, c in _def)
assert f"{_qp / _cr:.2f}" == "3.77"


def needed(now, done, target, left):
    return (target * (done + left) - now * done) / left


CONTENT["gpa"] = {
    "meta_desc": "Work out your GPA on the 4.0 or 10-point scale from your grades and credits, add earlier semesters, and see what you need next to reach your target.",
    "sub": "Enter each course's grade points and credits to get your GPA on the 4.0 or 10-point scale.",
    "definition": "GPA stands for grade point average. It turns all your grades into one number. Courses with more credits count for more, so a good grade in a 4-credit course helps you twice as much as the same grade in a 2-credit course.",
    "example": "Worked example: a 4.0 in a 4-credit course gives 16 points, and a 3.0 in a 2-credit course gives 6 points. That is 22 points for 6 credits, so the GPA is 22 ÷ 6 = 3.67. A simple average of the two grades would be 3.50, which is wrong here.",
    "formula": "GPA = total of (grade points × credits) ÷ total credits",
    "table_title": "Letter grades on the 4.0 scale",
    "table_headers": ["Letter", "Grade points", "Typical marks"],
    "table_rows": [list(r) for r in GP],
    "sections": [
        ("How to use the calculator",
         ol("Choose the 4.0 scale or the 10-point scale.",
            "For each course, enter the grade points and not the letter. The table above shows the points for each letter.",
            "Enter the credits, also called credit hours or units. They are on your timetable or transcript.",
            "Add a row for every course, then calculate.")
         + p("The marks in the table are common in the US, but each school sets its own. Some give 4.3 for an A+, and some don't use minus grades. If your school's handbook has different points, use those.")),
        ("A full semester, worked out",
         table(["Course", "Grade points", "Credits", "Points × credits"], [[n, f"{g:.1f}", c, f"{g * c:.1f}"] for n, g, c in _def] + [["Total", "", _cr, f"{_qp:.1f}"]])
         + p(f"{_qp:.1f} ÷ {_cr} = {_qp / _cr:.2f}. These are the courses already filled in when you open the calculator.")),
        ("Adding this semester to your earlier GPA",
         p("You don't need to enter every old course again. Add one row with your GPA so far as the grade points and all the credits you have finished as the credits. Then add this semester's courses below it.",
           f"For example, with a 3.20 GPA over 60 credits and a 3.77 this semester over 14 credits, the new GPA is (3.20 × 60 + 3.77 × 14) ÷ 74 = {(3.2 * 60 + 3.77 * 14) / 74:.2f}. It moves slowly, because the 60 older credits count for much more.")),
        ("What do I need to reach my target?",
         p("Multiply your target GPA by all the credits you will have at the end. Take away your GPA now multiplied by the credits you have. Then divide by the credits still to come.",
           f"Say you have a 3.20 after 60 credits and want a 3.40.")
         + table(["Credits still to take", "Average you need"], [[c, f"{needed(3.2, 60, 3.4, c):.2f}" + (" (not possible on a 4.0 scale)" if needed(3.2, 60, 3.4, c) > 4 else "")] for c in (15, 30, 45, 60)])
         + p("If the answer is above 4.0, the target can't be reached in that many credits. The earlier you start, the easier it is to raise your GPA.")),
        ("The 10-point scale in India",
         p("Many Indian universities use the letter grades in the University Grants Commission's 2015 guidelines: O is 10, A+ is 9, A is 8, B+ is 7, B is 6, C is 5 and P, a pass, is 4. The average for one semester is called the SGPA. The average for the whole course is the CGPA.",
           "The calculation is the same as on the 4.0 scale. To turn a CGPA into marks, use our <a href=\"/cgpa-calculator\">CGPA to percentage calculator</a>.")),
        ("Changing a 10-point GPA to a 4.0 GPA",
         p("There is no official formula. Dividing by 2.5 is common online, but it often gives a lower figure than a proper evaluation would. Universities abroad usually look at your transcript as it is, or ask an evaluation service to convert it course by course.",
           "If a form asks for your GPA, give it on your own scale and say what the scale is, such as 8.2 out of 10, unless the form tells you to convert it.")),
    ],
    "faqs": [
        ("What is a good GPA?", "It depends on what you need it for. In the US, 3.0 is a B average and a common minimum for master's courses. Many scholarships ask for 3.5 or more. Check the exact number for the place you are applying to."),
        ("What is the difference between a weighted and an unweighted GPA?", "In US high schools, an unweighted GPA stops at 4.0. A weighted one gives extra points for harder classes, often 0.5 for Honors and 1.0 for AP or IB. To get a weighted GPA here, you would need a scale above 4.0, which this calculator doesn't have."),
        ("Do pass/fail courses count?", "A pass usually gives you credits but doesn't change your GPA, so leave it out. A fail often counts as 0, but this depends on your school."),
        ("Does retaking a course replace the old grade?", "At some schools the new grade replaces the old one. At others both count. Check your school's rule, then enter one row or two."),
        ("Is GPA the same as CGPA?", "CGPA is the cumulative one, for all your semesters together. GPA can mean one semester or all of them, depending on the school."),
    ],
    "source": "Standard credit-weighted average. The 10-point grades are from the UGC's 2015 guidelines for the Choice Based Credit System.",
}

# ====================================================================== CGPA
def mum_eng(c):
    return math.ceil((7.1 if c < 7 else 7.4) * c + 12 - 1e-9)


CV = 8.4
_sg = [(8.2, 22), (8.6, 24)]
_cg = sum(a * b for a, b in _sg) / sum(b for _, b in _sg)

CONTENT["cgpa"] = {
    "title": "CGPA to Percentage Calculator — CBSE, VTU, DU | CalcHive",
    "meta_desc": "Convert CGPA to percentage with the right formula for CBSE, Delhi University, VTU, GTU, Anna University, MAKAUT and Mumbai University.",
    "sub": "Turn your CGPA into a percentage. Choose your own board or university, because each one has its own formula.",
    "info": """<div class="cv-info-title">Pick the Right Formula</div>
<div class="info-block"><h4>Delhi University</h4><p>× 10 if you started in 2022-23 or later. × 9.5 if you started before that.</p></div>
<div class="info-block"><h4>VTU</h4><p>× 10 for the 2021 and 2022 schemes. Take off 0.75 first for the 2015, 2017 and 2018 schemes.</p></div>
<div class="info-block"><h4>Not on the List?</h4><p>Look on the back of your transcript. Don't guess.</p></div>""",
    "definition": "A CGPA is an average of your grades on a scale, usually out of 10. Many job and college forms in India ask for a percentage instead. There is no single formula for the whole country. Each board or university sets its own, so the same CGPA can mean a different percentage depending on where you studied.",
    "formula": "CBSE: % = CGPA × 9.5   |   Most others: % = CGPA × 10, or (CGPA − a fixed number) × 10",
    "example": f"Worked example: a CGPA of {CV} is {CV * 9.5:.1f}% at CBSE, {CV * 10:.0f}% at Anna University, {(CV - .75) * 10:.1f}% under VTU's 2018 scheme and {(CV - .5) * 10:.0f}% at GTU.",
    "table_title": "The same CGPA under each formula",
    "table_headers": ["CGPA", "× 9.5", "× 10", "VTU 2015–2018, MAKAUT", "GTU", "Mumbai (before 2026)", "Mumbai engineering (before 2026)"],
    "table_rows": [[f"{c:.1f}", f"{c * 9.5:.2f}%", f"{c * 10:.0f}%", f"{(c - .75) * 10:.1f}%", f"{(c - .5) * 10:.0f}%", f"{7.1 * c + 11:.2f}%", f"{mum_eng(c)}%"] for c in (6, 6.5, 7, 7.5, 8, 8.5, 9, 9.5)],
    "sections": [
        ("Which formula is mine?",
         table(["Board or university", "Who it is for", "Formula"], [
             ["CBSE", "Class 10 results with a CGPA (2010 to 2017)", "CGPA × 9.5"],
             ["Delhi University", "Undergraduates who started in 2022-23 or later", "CGPA × 10"],
             ["Delhi University", "Undergraduates who started earlier under CBCS, and postgraduates", "CGPA × 9.5"],
             ["VTU", "2021 and 2022 schemes", "CGPA × 10"],
             ["VTU", "2015, 2017 and 2018 schemes", "(CGPA − 0.75) × 10"],
             ["MAKAUT", "Degree grade point average (DGPA)", "(DGPA − 0.75) × 10"],
             ["GTU", "CPI or CGPA", "(CGPA − 0.5) × 10"],
             ["Anna University", "Regulations 2021 and several earlier ones", "CGPA × 10"],
             ["Mumbai University", "Results before 1 January 2026", "7.1 × CGPA + 11"],
             ["Mumbai University engineering", "Results before 1 January 2026", "7.1 × CGPI + 12 below 7, or 7.4 × CGPI + 12 from 7, then up to the next whole number"]])
         + p("Universities change these rules. If your transcript shows a formula, use that one, even if it is different from this table.")),
        ("Mumbai University has stopped using a formula",
         p("Mumbai University is reported to have withdrawn its conversion formulas on 1 January 2026. Colleges now work out the percentage from the marks you actually got, and the university gives a certificate if you ask for one.",
           "We keep the old formulas here for people checking earlier results. For a job or college form, ask your college for the official percentage. We could not open the university's own circular, so please confirm the rule with them.")),
        ("Why CBSE uses 9.5",
         p("The usual explanation is that students in CBSE's top grade, A1, had between 91 and 100 marks, and their average was about 95. The top grade is worth 10 points, and 95 ÷ 10 is 9.5. This means even a perfect CGPA of 10 becomes 95%, not 100%.",
           "CBSE used CGPA for Class 10 from 2010 to 2017. Later results show marks, so they don't need this conversion.")),
        ("Working out your CGPA from your semesters",
         p("Your CGPA isn't always the simple average of your SGPAs. If your semesters have different credits, multiply each SGPA by its credits, add them up and divide by all the credits.",
           f"For example, an SGPA of {_sg[0][0]} over {_sg[0][1]} credits and {_sg[1][0]} over {_sg[1][1]} credits gives {_cg:.2f}. Our <a href=\"/gpa-calculator\">GPA calculator</a> does this if you enter each semester as a row on the 10-point scale.")),
        ("What to write on a form",
         ul("If the form has a place for CGPA, give the CGPA and the scale, such as 8.4 out of 10.",
            "If it asks for a percentage, use your university's formula and keep the proof, such as the back of your transcript.",
            "If the form gives its own formula, use that one.",
            "Don't round up to reach a cut-off. If the minimum is 60% and you have 59.8%, ask before you apply.",
            "If an employer wants an official figure, ask your university for a conversion certificate.")),
    ],
    "faqs": [
        ("Is there one CGPA formula for all of India?", "No. The × 9.5 formula is CBSE's, and it is wrong for many universities. Use the one from your own board or university."),
        ("What percentage is a CGPA of 8?", f"It is 76% with CBSE's formula, 80% with × 10, {(8 - .75) * 10:.1f}% under VTU's 2018 scheme and 75% at GTU."),
        ("What is First Class with Distinction?", "It depends on the university. VTU gives it from 70%. GTU gives it from a CGPA of 7.1, which is 66%. Many others use 75%, so the calculator says “usually” when we don't have a university's own rule."),
        ("How do I change a percentage back to a CGPA?", "Turn the formula around. With CBSE, divide the percentage by 9.5. With × 10, divide by 10. At GTU, divide by 10 and add 0.5."),
        ("Can I use this for a 5-point scale?", "Yes, choose the 5-point option, which multiplies by 20. It is a simple conversion and not an official rule, so check with your university."),
    ],
    "source": "Delhi University notification of 10 February 2023; VTU's published CGPA formula and its 2022 regulations (22OB 6.7); GTU Notification 1/2012; and a college copy of Mumbai University circular Exam/ENGG./720 of 2015. Formulas for Delhi's earlier students, VTU's 2021 scheme, Anna University, MAKAUT, CBSE and Mumbai's other faculties come from secondary sources.",
}


# ====================================================================== BATCH 2
def sip_fv(p, rate, years, step=0):
    """Monthly payment at the start of each month, monthly rate = yearly ÷ 12; step = yearly rise in %."""
    r, fv = rate / 1200, 0
    for m in range(int(years * 12)):
        fv = (fv + p * (1 + step / 100) ** (m // 12)) * (1 + r)
    return fv


def sip_paid(p, years, step=0):
    return sum(p * 12 * (1 + step / 100) ** y for y in range(years))


_s10 = sip_fv(10000, 12, 10)
assert half_up(_s10) == 2323391

CONTENT["sip"] = {
    "meta_desc": "See what a monthly SIP could grow to, how much of it is growth, and what starting earlier or raising the SIP each year would do.",
    "sub": "Enter a monthly amount, a yearly return and the number of years to see what a SIP could grow to.",
    "info": """<div class="cv-info-title">How a SIP Grows</div>
<div class="info-block"><h4>Each Payment Grows on Its Own</h4><p>Your first payment grows for the whole period, and your last one for only a month. That's why most of the growth comes in the later years.</p></div>
<div class="info-block"><h4>Not a Promise</h4><p>Funds that invest in shares go up and down. The return you enter is a guess, not a promise.</p></div>""",
    "definition": "A SIP, or systematic investment plan, puts the same amount into a mutual fund every month. Each payment buys units at that day's price. Over many years the growth on your money starts to earn growth of its own, which is why a SIP's value climbs faster towards the end.",
    "formula": "Value = P × [((1 + r)^n − 1) ÷ r] × (1 + r)",
    "example": f"P is the monthly amount, r is the yearly return ÷ 12 ÷ 100, and n is the number of months. With {inr(10000)} a month at 12% for 10 years, r is 0.01 and n is 120. You pay in {inr(1200000)} and end with about {inr(_s10)}. The growth is {inr(_s10 - 1200000)}.",
    "table_title": "What 10,000 a month could grow to",
    "table_headers": ["Years", "You pay in", "At 8% a year", "At 10% a year", "At 12% a year"],
    "table_rows": [[y, inr(120000 * y)] + [inr(sip_fv(10000, r, y)) for r in (8, 10, 12)] for y in (5, 10, 15, 20, 25)],
    "sections": [
        ("How to use the calculator",
         ol("<strong>Monthly SIP:</strong> what you will invest each month.",
            "<strong>Expected return:</strong> a yearly figure. Try a careful one, such as 8% or 10%, as well as a hopeful one.",
            "<strong>Years:</strong> how long you will keep paying in.")
         + p("The result assumes the same return every year. Real funds have good years and bad years, so your actual amount will be different. Treat the answer as a rough guide.")),
        ("Starting early makes the biggest difference",
         p(f"Two people invest {inr(10000)} a month and both stop at 60. The return is 10% a year.")
         + table(["Starts at", "Years", "Pays in", "Value at 60"], [[a, 60 - a, inr(120000 * (60 - a)), inr(sip_fv(10000, 10, 60 - a))] for a in (25, 35, 45)])
         + p(f"Starting at 25 instead of 35 means paying in {inr(1200000)} more, but the value at 60 is about {inr(sip_fv(10000, 10, 35) - sip_fv(10000, 10, 25))} higher. The extra ten years of growth matter far more than the extra money.")),
        ("Raising your SIP each year",
         p("Many funds let you raise the SIP by a fixed share every year, often called a step-up or top-up SIP. It is an easy way to invest more as your pay grows.")
         + table(["Over 15 years at 10%", "You pay in", "Value"], [
             ["Same 10,000 every month", inr(sip_paid(10000, 15)), inr(sip_fv(10000, 10, 15))],
             ["10,000, raised 5% each year", inr(sip_paid(10000, 15, 5)), inr(sip_fv(10000, 10, 15, 5))],
             ["10,000, raised 10% each year", inr(sip_paid(10000, 15, 10)), inr(sip_fv(10000, 10, 15, 10))]])
         + p("This calculator doesn't have a step-up box, so use these figures as a guide.")),
        ("What it is worth in today's money",
         p(f"Prices rise over time, so a large amount in 20 years will buy less than it would today. If prices rise 5% a year, {inr(sip_fv(10000, 12, 20))} in 20 years buys about what {inr(sip_fv(10000, 12, 20) / 1.05 ** 20)} buys now.",
           "A quick way to allow for this is to take the price rise off the return before you enter it. For 12% growth and 5% price rises, enter 7%. That shows the value in today's money.")),
        ("Tax on SIP gains in India",
         p("For equity mutual funds, each SIP payment counts as a separate purchase. Units held for more than 12 months are long-term. Long-term gains above ₹1.25 lakh in a financial year are taxed at 12.5%, and gains on units sold within 12 months are taxed at 20%. Debt funds are taxed differently, at your slab rate.",
           "The calculator shows the value before tax. If you sell after many years, tax on the gain may reduce what you receive.")),
        ("If you are in Pakistan",
         p("Mutual funds in Pakistan also offer monthly investment plans. The maths is the same. Choose Rs at the top of the page and use a return that fits the fund you are looking at. Tax on mutual fund gains depends on how long you hold the units and whether you are on the active taxpayers list, so check your fund's tax note.")),
    ],
    "faqs": [
        ("Is a SIP return guaranteed?", "No. Funds that invest in shares can fall in value, sometimes for years. The calculator only shows what would happen if the fund earned the same return every year."),
        ("Why does my fund's app show a different figure?", "Apps often use the actual price of each unit on each day, or a slightly different way of turning a yearly rate into a monthly one. Over many years, small differences add up."),
        ("Should I stop my SIP when the market falls?", "Many people do, but a SIP buys more units when prices are low. Stopping then means missing those cheaper units. If you can afford it, keeping the SIP going is usually better for long-term investors."),
        ("What is a reasonable return to enter?", "No one knows the future. For funds that invest in shares, many people try 10% to 12% for long periods and a lower figure, such as 8%, to be careful. For debt funds, try a figure close to current deposit rates."),
        ("Is SIP better than a lump sum?", "If you already have the money, investing it all at once has usually done slightly better over long periods, because it is invested for longer. A SIP suits money you earn month by month and makes timing less of a worry."),
    ],
    "source": "Standard future value of monthly payments made at the start of each month. India tax rules: Finance Act 2024, still in force for FY 2026-27.",
}

# ---------------------------------------------------------------- COMPOUND
def ci(p, rate, years, n):
    return p * (1 + rate / 100 / n) ** (n * years)


_c10 = ci(100000, 10, 10, 12)
assert half_up(_c10) == 270704
_fd = ci(100000, 7, 5, 4)

CONTENT["compound"] = {
    "meta_desc": "Work out how a one-off amount grows with compound interest, compare yearly, quarterly, monthly and daily compounding, and see how long it takes to double.",
    "sub": "See how a one-off amount grows when interest is added to it again and again.",
    "info": """<div class="cv-info-title">Quick Checks</div>
<div class="info-block"><h4>The Rule of 72</h4><p>Divide 72 by the yearly rate to see roughly how many years it takes to double. At 8%, about 9 years.</p></div>
<div class="info-block"><h4>More Often Earns a Little More</h4><p>10% added monthly works out to 10.47% over a year, because each month's interest starts earning interest too.</p></div>""",
    "definition": "Compound interest is interest that is added to your money and then earns interest itself. With simple interest you earn the same amount every year. With compound interest the amount grows each year, because it is worked out on a bigger total.",
    "formula": "A = P × (1 + r ÷ n)^(n × t)",
    "example": f"P is the starting amount, r is the yearly rate as a decimal, n is how many times a year interest is added, and t is the number of years. {inr(100000)} at 10% added monthly for 10 years becomes {inr(_c10)}. Over a whole year, that is the same as 10.47% added once.",
    "table_title": "10,000 at 10% for 10 years, with interest added at different times",
    "table_headers": ["Interest added", "Same as once a year at", "Value after 10 years", "Interest earned"],
    "table_rows": [["Never (simple interest)", "10.00%", "20,000", "10,000"]] + [[name, f"{((1 + .1 / n) ** n - 1) * 100:.2f}%", f"{half_up(ci(10000, 10, 10, n)):,}", f"{half_up(ci(10000, 10, 10, n)) - 10000:,}"] for name, n in (("Once a year", 1), ("Every 3 months", 4), ("Every month", 12), ("Every day", 365))],
    "sections": [
        ("How to use the calculator",
         ol("<strong>Starting amount:</strong> what you put in at the start. This calculator doesn't add regular payments. For those, use the <a href=\"/sip-calculator\">SIP calculator</a>.",
            "<strong>Yearly rate:</strong> the rate as the bank or fund quotes it.",
            "<strong>Years:</strong> how long you leave the money in.",
            "<strong>How often:</strong> how often interest is added. Many bank deposits add it every 3 months.")),
        ("Compound growth gets faster over time",
         p(f"Here is {inr(100000)} at 8% a year, compared with simple interest at the same rate.")
         + table(["After", "Simple interest", "Compound, once a year", "Difference"], [[f"{y} years", inr(100000 * (1 + .08 * y)), inr(ci(100000, 8, y, 1)), inr(ci(100000, 8, y, 1) - 100000 * (1 + .08 * y))] for y in (5, 10, 20, 30)])
         + p("In the first few years the two are close. After 30 years, compound interest has given more than three times as much interest. Time matters more than the rate.")),
        ("How long does it take to double?",
         table(["Yearly rate", "Rule of 72 says", "Exact answer"], [[f"{r}%", f"{72 / r:.1f} years", f"{math.log(2) / math.log(1 + r / 100):.1f} years"] for r in (4, 6, 8, 10, 12, 15)])
         + p("The rule of 72 is close enough for planning. It works best between about 6% and 10%.")),
        ("A bank deposit example",
         p(f"A 5-year bank deposit of {inr(100000)} at 7% a year, with interest added every 3 months, grows to {inr(_fd)}. That is {inr(_fd - 135000)} more than simple interest would give.",
           "In India, bank deposits usually add interest every 3 months when you choose to have it paid at the end. Interest on deposits is taxed at your normal income tax rate each year, even if you don't receive it until the end, so what you keep is a little less.")),
        ("Price rises shrink your real return",
         p(f"If your money earns 7% but prices rise 5%, your money buys only about {((1.07 / 1.05) - 1) * 100:.1f}% more each year. To see growth in today's money, enter a rate with the price rise taken off: 7% − 5% = 2% is close enough for a quick check.")),
    ],
    "faqs": [
        ("What is the difference between APR and APY?", "APR is the yearly rate before compounding. APY, sometimes called the effective rate, is what you actually earn in a year once compounding is included. 10% added monthly is an APY of 10.47%."),
        ("Does daily compounding make a big difference?", "Not much. At 10%, daily compounding gives 10.52% a year, compared with 10.47% for monthly. The rate and the number of years matter far more."),
        ("Can I use this for a loan?", "It shows how a debt grows if you make no payments, which is useful for seeing what an unpaid card balance becomes. For a loan you pay back monthly, use the <a href=\"/emi-calculator\">EMI calculator</a>."),
        ("Why is my bank's figure slightly different?", "Banks round at each step, may count days differently and may take tax off the interest. Small differences like this are normal."),
    ],
    "source": "Standard compound interest formula and effective yearly rate.",
}

# ---------------------------------------------------------------- ROI
def cagr(start, end, years):
    return ((end / start) ** (1 / years) - 1) * 100


_prop_cost = 5000000 + 350000 + 50000
_prop_sale = 8000000 - 160000
CONTENT["roi"] = {
    "meta_desc": "Work out the profit and percentage return on any investment, and the yearly return (CAGR) so you can compare investments held for different lengths of time.",
    "sub": "Enter what you paid and what you got back to see your total return and your return per year.",
    "info": """<div class="cv-info-title">Total Return or Yearly?</div>
<div class="info-block"><h4>Time Changes Everything</h4><p>A 45% gain in 1 year is excellent. Over 10 years it is only 3.79% a year.</p></div>
<div class="info-block"><h4>Count Every Cost</h4><p>Add fees, taxes and repair costs to what you paid, or the return will look better than it was.</p></div>""",
    "definition": "ROI, or return on investment, compares your profit with what you put in. It shows the total gain or loss as a percentage. CAGR, or compound annual growth rate, spreads that gain over the years you held the investment, so you can compare a 2-year investment fairly with a 10-year one.",
    "formula": "ROI = (Final value − Cost) ÷ Cost × 100   |   CAGR = (Final value ÷ Cost)^(1 ÷ Years) − 1",
    "example": f"Example: you buy for 100,000 and sell for 145,000 after 3 years. The profit is 45,000, so the ROI is 45%. The CAGR is 1.45^(1/3) − 1 = {cagr(100000, 145000, 3):.2f}% a year.",
    "table_title": "The same 50% total gain over different lengths of time",
    "table_headers": ["Held for", "Total return", "Yearly return (CAGR)"],
    "table_rows": [[f"{y} year" + ("s" if y > 1 else ""), "+50%", f"{cagr(1, 1.5, y):.2f}%"] for y in (1, 3, 5, 10, 20)],
    "sections": [
        ("How to use the calculator",
         ol("<strong>Cost:</strong> everything you paid, including fees, taxes and money spent improving the asset.",
            "<strong>Final value:</strong> what you received or could sell for now, after selling costs. Add any rent, dividends or interest you received along the way.",
            "<strong>Years:</strong> how long you held it. Use 1.5 for 18 months. Leave it empty if you only want the total return.")),
        ("A property example with all the costs",
         p(f"Someone buys a flat for {inr(5000000)}. Stamp duty and registration cost {inr(350000)}, and repairs {inr(50000)}. Eight years later they sell for {inr(8000000)} and pay {inr(160000)} to the agent.")
         + table(["", "Only the prices", "With all costs"], [
             ["Paid", inr(5000000), inr(_prop_cost)],
             ["Received", inr(8000000), inr(_prop_sale)],
             ["Profit", inr(3000000), inr(_prop_sale - _prop_cost)],
             ["Total return", "60.0%", f"{(_prop_sale / _prop_cost - 1) * 100:.1f}%"],
             ["Yearly return", f"{cagr(5000000, 8000000, 8):.2f}%", f"{cagr(_prop_cost, _prop_sale, 8):.2f}%"]])
         + p("Rent received would raise the return, and tax on the gain would lower it. Include both if you can.")),
        ("Compare the yearly return, not the total",
         p(f"Investment A turned 1,00,000 into 1,60,000 in 6 years: a total of 60%. Investment B turned 1,00,000 into 1,35,000 in 3 years: a total of 35%. A looks better, but its yearly return is {cagr(1, 1.6, 6):.2f}%, while B's is {cagr(1, 1.35, 3):.2f}%. Per year, B did better.")),
        ("When CAGR is the wrong tool",
         p("CAGR assumes you put money in once at the start and took it out once at the end. If you added money along the way, as with a SIP, or took some out, CAGR will be misleading. For those, use XIRR, which most spreadsheet programs have, or the return your fund's app shows.")),
        ("Percentage return and real return",
         p(f"If prices rise 5% a year while your investment grows {cagr(100000, 145000, 3):.2f}% a year, the gain in what your money can buy is only about {(1 + cagr(100000, 145000, 3) / 100) / 1.05 * 100 - 100:.1f}% a year. Keep this in mind when you compare an investment with a savings account.")),
    ],
    "faqs": [
        ("What is a good ROI?", "It depends on the risk and on how long the money was tied up. Compare the yearly return with a safe option, such as a bank deposit, at the same time. A risky investment should beat the safe one by a clear margin."),
        ("Can ROI be negative?", "Yes. If you get back less than you paid, the ROI is negative. If you lose everything, it is −100%."),
        ("What does 'Doubles in' mean in the results?", "It shows how many years the investment would take to double if it kept growing at the same yearly rate."),
        ("What is the difference between ROI and ROAS?", "In advertising, ROAS is sales divided by what the ads cost. ROI first takes off all the costs, including the product itself, and then compares the profit with the money spent."),
    ],
    "source": "Standard return on investment and compound annual growth rate formulas.",
}

# ---------------------------------------------------------------- DEBT
def debt_sim(debts, extra, key):
    ds = sorted([dict(d) for d in debts], key=key)
    budget = extra + sum(d["min"] for d in ds)
    tot, mo, first = 0, 0, None
    while any(d["bal"] > .01 for d in ds) and mo < 600:
        mo += 1
        pool = budget
        for d in ds:
            i = d["bal"] * d["rate"] / 1200
            tot += i
            d["bal"] += i
        for d in ds:
            pay = min(d["bal"], d["min"]); d["bal"] -= pay; pool -= pay
        for d in ds:
            pay = min(d["bal"], pool); d["bal"] -= pay; pool -= pay
        if first is None and any(d["bal"] <= .01 for d in ds):
            first = mo
    return mo, tot, first


DEBTS = [{"name": "Credit card", "bal": 35000, "rate": 24, "min": 1200}, {"name": "Personal loan", "bal": 120000, "rate": 13.5, "min": 3500}, {"name": "Car loan", "bal": 180000, "rate": 8.5, "min": 4200}]
AV = lambda d: -d["rate"]
SB = lambda d: d["bal"]
_av, _sb = debt_sim(DEBTS, 3000, AV), debt_sim(DEBTS, 3000, SB)
# Example where the two orders differ: the smallest debt is the cheapest
DEBTS2 = [{"name": "Store card", "bal": 20000, "rate": 12, "min": 1000}, {"name": "Credit card", "bal": 90000, "rate": 36, "min": 3000}, {"name": "Personal loan", "bal": 150000, "rate": 16, "min": 4000}]
_av2, _sb2 = debt_sim(DEBTS2, 4000, AV), debt_sim(DEBTS2, 4000, SB)
assert _sb2[1] > _av2[1]

CONTENT["debt"] = {
    "meta_desc": "Plan how to pay off several debts. Compare paying the highest rate first with paying the smallest balance first, and see when you'll be debt-free.",
    "sub": "List your debts, add what extra you can pay each month, and compare two ways to clear them.",
    "info": """<div class="cv-info-title">How the Plan Works</div>
<div class="info-block"><h4>Pay Minimums on Everything</h4><p>Every debt gets its minimum payment. All extra money goes to one debt at a time.</p></div>
<div class="info-block"><h4>Roll the Payment On</h4><p>When a debt is paid off, its payment moves to the next one, so you keep paying the same total each month.</p></div>""",
    "definition": "This planner compares two common ways to pay off several debts. In both, you pay the minimum on every debt and put all extra money towards one of them. The avalanche method targets the highest interest rate first and saves the most interest. The snowball method targets the smallest balance first, so you clear a debt sooner, which many people find motivating.",
    "formula": "Interest each month = Balance × Yearly rate ÷ 12 ÷ 100",
    "example": f"Example: the debts below, with {inr(3000)} extra a month, are cleared in {_av[0]} months by the avalanche method, with {inr(_av[1])} of interest. Here the snowball order is the same, so the result is the same.",
    "table_title": "Avalanche or snowball?",
    "table_headers": ["", "Avalanche", "Snowball"],
    "table_rows": [
        ["Pays off first", "The debt with the highest rate", "The debt with the smallest balance"],
        ["Total interest", "Lowest", "Same or higher"],
        ["First debt cleared", "Can take longer", "Usually sooner"],
        ["Suits", "People who want to pay the least", "People who need early wins to keep going"]],
    "sections": [
        ("How to use the planner",
         ol("Enter each debt with its balance, yearly interest rate and minimum monthly payment. Your statements show all three.",
            "Enter what extra you can pay every month on top of the minimums.",
            "Press Compare. The planner shows how long each method takes and how much interest it costs.")
         + p("It assumes the rates stay the same and you don't borrow more. If you use the credit card again, the plan won't work out.")),
        ("The example filled in for you",
         table(["Debt", "Balance", "Rate", "Minimum"], [[d["name"], inr(d["bal"]), f"{d['rate']}%", inr(d["min"])] for d in DEBTS])
         + p(f"With {inr(3000)} extra a month, you pay {inr(3000 + sum(d['min'] for d in DEBTS))} in total each month. Both methods clear the card first here, because it is both the smallest debt and the most expensive one. Everything is paid off in {months_text(_av[0])}.")
         + table(["Extra each month", "Debt-free in", "Total interest"], [[inr(x), months_text(debt_sim(DEBTS, x, AV)[0]), inr(debt_sim(DEBTS, x, AV)[1])] for x in (0, 3000, 6000, 10000)])),
        ("When the two methods give different answers",
         p(f"Now take a cheap store card of {inr(20000)} at 12%, a credit card of {inr(90000)} at 36% and a personal loan of {inr(150000)} at 16%, with {inr(4000)} extra a month.")
         + table(["", "Avalanche", "Snowball"], [
             ["Pays first", "Credit card (36%)", "Store card (smallest)"],
             ["First debt cleared after", months_text(_av2[2]), months_text(_sb2[2])],
             ["Debt-free in", months_text(_av2[0]), months_text(_sb2[0])],
             ["Total interest", inr(_av2[1]), inr(_sb2[1])]])
         + p(f"The avalanche saves {inr(_sb2[1] - _av2[1])}. The snowball clears its first debt sooner. Either is far better than paying only the minimums.")),
        ("Before you start",
         ul("Keep a small amount of savings for emergencies, so a surprise bill doesn't go back on a card.",
            "Stop adding to the debts you are paying off.",
            "Ask your lender whether there is a fee for paying early. In India, floating-rate loans to individuals that aren't for business have none if approved or renewed from 1 January 2026.",
            "If a minimum payment is less than that debt's monthly interest, the balance grows. Talk to the lender, or put your extra money there first.")),
    ],
    "faqs": [
        ("Which method should I choose?", "If you are sure you will stick to the plan, the avalanche costs less. If you have given up on plans before, the snowball's quick wins may help you keep going. The best method is the one you will follow."),
        ("Does the planner roll payments over?", "Yes. The total you pay stays the same every month. When a debt is cleared, its payment goes to the next debt."),
        ("Should I move my debts to one cheaper loan?", "A lower rate can help, but compare the fees, and close or stop using the old cards. Otherwise you may end up with the new loan and new card debt."),
        ("Why does it say more than 50 years?", "Your payments barely cover the interest. Raise the extra payment until the planner shows a finish date."),
    ],
    "source": "Month-by-month simulation with interest added monthly and payments rolled over when a debt is cleared.",
}

# ---------------------------------------------------------------- NET WORTH
_A = [("Cash and savings", 150000), ("Investments and retirement", 650000), ("Home or car", 2200000)]
_L = [("Home loan", 1400000), ("Car or student loan", 120000), ("Credit card", 15000)]
_sa, _sl = sum(v for _, v in _A), sum(v for _, v in _L)
assert _sa - _sl == 1465000

CONTENT["networth"] = {
    "meta_desc": "Add up what you own and what you owe to find your net worth, and see what share of your assets is borrowed. Everything stays on your device.",
    "sub": "List what you own and what you owe to see your net worth. Nothing you enter leaves your device.",
    "info": """<div class="cv-info-title">Tips</div>
<div class="info-block"><h4>Use Today's Value</h4><p>List your home, car and investments at what they would sell for now, not what you paid.</p></div>
<div class="info-block"><h4>Private</h4><p>The calculation runs on your device. Nothing you type is sent anywhere.</p></div>""",
    "definition": "Your net worth is what you own minus what you owe. It is one number that shows where you stand. If it is growing year after year, your money is going in the right direction, even if your income doesn't change.",
    "formula": "Net worth = Total assets − Total debts   |   Debt share = Total debts ÷ Total assets",
    "example": f"Example: savings, investments and a home worth {inr(_sa)} in total, and loans of {inr(_sl)}, give a net worth of {inr(_sa - _sl)}. The debts are {_sl / _sa * 100:.1f}% of the assets.",
    "table_title": "What to count",
    "table_headers": ["Assets", "Debts", "Leave out"],
    "table_rows": [
        ["Bank balances and deposits", "What is left on your home loan", "Furniture, phones and clothes"],
        ["Shares, mutual funds, EPF and pension funds", "Car, education and personal loans", "Share options you don't own yet"],
        ["Property, at what it would sell for", "Credit card balances", "Money people say they will give you"],
        ["Gold and other valuables", "Tax you owe", "Your car, if you want a strict figure"]],
    "sections": [
        ("How to use the calculator",
         ol("Under assets, list everything you own that could be sold, with today's value. Use the + button to add rows.",
            "Under liabilities, list every debt with the amount still owed, not the original loan.",
            "Press Calculate. Change the example names and amounts to your own.")),
        ("Reading the result",
         p("<strong>Net worth</strong> is the main figure. A negative number means you owe more than you own. That is common early in a career, or with a new home loan, and it can change quickly as you pay debts down.",
           "<strong>Debt-to-asset ratio</strong> shows what share of what you own was bought with borrowed money. The calculator calls under 35% low, 35% to 60% moderate and above 60% high. These are only rough bands, not official ones. A new home loan can put you in the high band for a few years.")),
        ("The example, step by step",
         table(["Assets", "Value", "Debts", "Owed"], [[a, inr(av), l, inr(lv)] for (a, av), (l, lv) in zip(_A, _L)] + [["Total", inr(_sa), "Total", inr(_sl)]])
         + p(f"{inr(_sa)} − {inr(_sl)} = {inr(_sa - _sl)}. Most of it comes from the home: without it, the net worth would be {inr(_sa - 2200000 - _sl + 1400000)}. That is why it helps to look at both figures.")),
        ("Money you could use quickly",
         p(f"A home can't pay an unexpected bill. Many people also track what they could get within a month or so: cash, deposits and investments they could sell, minus short-term debts like credit cards. In the example that is {inr(150000 + 650000 - 15000)}, though retirement savings may be hard to take out early.")),
        ("How often to check",
         p("Every three or six months is enough. Share prices move every day, and checking too often makes small ups and downs feel bigger than they are. Write each result down, then look at the trend over a year or two.")),
    ],
    "faqs": [
        ("Is a negative net worth normal?", "Yes, for many people early in their careers, especially with education loans. What matters is that it improves each year."),
        ("Should I include my home?", "Yes, at what it would sell for, with the home loan listed as a debt. Also look at your net worth without the home, since you can't easily spend it."),
        ("Should I include my car?", "You can, at what it would sell for today. Cars lose value fast, so some people leave them out to keep the figure on the safe side."),
        ("Is my data saved or sent anywhere?", "No. The calculation runs in your browser. Nothing is stored on our side."),
    ],
    "source": "Standard personal balance sheet: assets minus debts. The ratio bands are our own rough guide.",
}

# ---------------------------------------------------------------- PERCENT
CONTENT["percent"] = {
    "meta_desc": "Work out a percentage of a number, what percentage one number is of another, the percentage change between two numbers, or a number plus a percentage.",
    "sub": "Four everyday percentage sums in one place: a share of a number, one number as a share of another, change, and adding a percentage.",
    "info": """<div class="cv-info-title">A Handy Trick</div>
<div class="info-block"><h4>Swap the Numbers</h4><p>X% of Y is the same as Y% of X. 16% of 50 is hard, but 50% of 16 is easy: 8.</p></div>""",
    "definition": "A percentage is a number out of 100. 25% means 25 out of every 100, or a quarter. Most percentage sums are easy once you know which number you are comparing with. A common mistake is to measure a change against the new number instead of the starting one.",
    "formula": "X% of Y = X ÷ 100 × Y   |   Change = (New − Old) ÷ Old × 100",
    "example": "Example: a price goes from 120 to 156. It went up by 36. 36 ÷ 120 × 100 = 30, so that is a 30% rise.",
    "table_title": "The four sums the calculator does",
    "table_headers": ["Question", "How to work it out", "Example", "Answer"],
    "table_rows": [
        ["What is X% of Y?", "X ÷ 100 × Y", "18% of 250", "45"],
        ["X is what % of Y?", "X ÷ Y × 100", "45 out of 180", "25%"],
        ["Change from old to new", "(New − Old) ÷ Old × 100", "80 to 100", "+25%"],
        ["Y plus X%", "Y × (1 + X ÷ 100)", "500 plus 15%", "575"]],
    "sections": [
        ("How to use the calculator",
         ol("Choose the type of sum from the list.",
            "Enter the two numbers. The labels change to tell you which number goes where.",
            "Press Calculate. For a decrease, the change shows as a minus figure.")),
        ("Rises and falls aren't the same size",
         p("If something falls 20%, it needs to rise 25% to get back to where it was. 100 falls to 80, and 80 needs 20 more, which is 25% of 80.")
         + table(["Fall", "Rise needed to get back"], [[f"{f}%", f"{f / (100 - f) * 100:.1f}%"] for f in (10, 20, 25, 33.3, 50)])
         + p("This is why a share price that halves has to double to recover.")),
        ("Percentages and percentage points",
         p("If an interest rate goes from 8% to 10%, it rose by 2 percentage points. As a percentage of the old rate, it rose by 25%. News reports mix these up. When the starting figure is already a percentage, \"points\" is clearer.")),
        ("Removing tax from a price",
         p("To find the price before tax, divide by 1 plus the tax rate. A bill of 1,180 with 18% GST included was 1,180 ÷ 1.18 = 1,000 before tax. Taking 18% off 1,180 gives 967.60, which is wrong, because the tax was worked out on 1,000, not on 1,180.",
           "In Pakistan the general sales tax rate is 18% too, and the sum works the same way.")),
        ("Marks and percentages",
         p("To turn marks into a percentage, use the second option. 432 out of 500 is 432 ÷ 500 × 100 = 86.4%. To turn a CGPA into a percentage, use your university's own formula with the <a href=\"/cgpa-calculator\">CGPA calculator</a>.")),
        ("Two changes in a row",
         p("Multiply, don't add. A 10% rise followed by another 10% rise is 1.1 × 1.1 = 1.21, a total rise of 21%, not 20%. A 10% rise followed by a 10% fall leaves you at 0.99, which is 1% below where you started.")),
    ],
    "faqs": [
        ("Why doesn't a 20% fall and a 20% rise bring me back to the start?", "The rise is worked out on the smaller number. 100 falls 20% to 80, and 20% of 80 is only 16, so you end at 96."),
        ("How do I work out a percentage in my head?", "Find 10% by moving the decimal point one place to the left, then build from there. 10% of 340 is 34, so 5% is 17 and 15% is 51."),
        ("Is X% of Y always the same as Y% of X?", "Yes. Both equal X × Y ÷ 100, so you can swap them when one is easier."),
        ("What if the old number is 0?", "A change from 0 can't be shown as a percentage, because you would be dividing by 0. The calculator asks for another number."),
    ],
    "source": "Basic arithmetic of ratios and percentage change.",
}

# ---------------------------------------------------------------- TIP
CONTENT["tip"] = {
    "meta_desc": "Work out a tip and split the bill between friends, with the amount each person pays. Includes tipping customs in common countries.",
    "sub": "Choose a tip and the number of people to see what each person pays.",
    "info": """<div class="cv-info-title">Check the Bill First</div>
<div class="info-block"><p>Many restaurants already add a service charge. If yours has, you don't need to tip on top, unless you want to.</p></div>""",
    "definition": "A tip is extra money given for good service, usually a percentage of the bill. This calculator works out the tip, adds it to the bill and divides the total equally between everyone at the table.",
    "formula": "Tip = Bill × Tip% ÷ 100   |   Each person = (Bill + Tip) ÷ People",
    "example": "Example: on a bill of 85 with an 18% tip, the tip is 15.30 and the total is 100.30. Split between 2 people, each pays 50.15.",
    "table_title": "Tipping in common countries",
    "table_headers": ["Country", "At a restaurant", "Good to know"],
    "table_rows": [
        ["United States, Canada", "15% to 20%", "Staff often rely on tips. Groups may get a fixed charge added."],
        ["United Kingdom", "10% to 12.5%", "Many restaurants add a service charge to the bill."],
        ["India", "Optional, often about 10%", "A service charge can't be added automatically. You can ask for it to be removed."],
        ["Pakistan, Gulf countries", "Optional, often 5% to 10%", "Check whether service is already on the bill."],
        ["Japan, South Korea", "Not expected", "A tip may be politely refused."]],
    "sections": [
        ("How to use the calculator",
         ol("Enter the bill before tax. That is what tips are usually based on.",
            "Move the slider to choose the tip.",
            "Move the second slider to the number of people. The result updates as you go.")),
        ("Working out a tip in your head",
         p("Start with 10%: move the decimal point one place to the left. For a bill of 1,240, 10% is 124. Double it for 20% (248). Add half again for 15% (124 + 62 = 186).")
         + table(["Bill", "10%", "15%", "18%", "20%"], [[f"{b:,}", f"{b * .10:,.0f}", f"{b * .15:,.0f}", f"{b * .18:,.0f}", f"{b * .20:,.0f}"] for b in (500, 1240, 2500, 5000)])),
        ("Splitting a bill fairly",
         p("An equal split is simple but not always fair. If one person had only a drink while others had full meals, work out each person's share of the bill first, then add the same tip percentage to each share. With an 18% tip, someone whose food came to 300 pays 354.",
           "If the split leaves odd amounts, round each share up to a round number. The extra usually goes to the tip.")),
        ("Service charges in India",
         p("Consumer protection guidelines from 2022 say restaurants in India can't add a service charge to the bill automatically or make it a condition of service. If it is there and you didn't agree to it, you can ask for it to be removed. Tipping is then up to you.")),
    ],
    "faqs": [
        ("Should I tip on the price before or after tax?", "Usually before tax. On a large bill the difference is small, so either is acceptable."),
        ("What if the service was bad?", "In most countries a tip is a thank-you, so you can leave less or none. In the US, staff often depend on tips, so many people still leave something and speak to the manager."),
        ("Can I change the currency?", "Yes. Use the currency list at the top of the page."),
        ("Does it round the amounts?", "It shows two decimal places. Round each share up if you are paying in cash."),
    ],
    "source": "Basic percentage arithmetic. India service charge: Central Consumer Protection Authority guidelines of 4 July 2022.",
}

# ---------------------------------------------------------------- DISCOUNT
CONTENT["discount"] = {
    "meta_desc": "Work out the sale price and how much you save after a discount, and see what stacked discounts and buy-one-get-one offers are really worth.",
    "sub": "Enter the price and the discount to see what you pay and what you save.",
    "info": """<div class="cv-info-title">Offers Worth Checking</div>
<div class="info-block"><p><strong>Buy 1 get 1 free</strong> is 50% off only if both items cost the same. <strong>Buy 2 get 1 free</strong> is 33.3% off. <strong>40% plus an extra 20%</strong> is 52% off, not 60%.</p></div>""",
    "definition": "A discount takes a percentage off the original price. With 20% off, you pay the other 80%. When a shop takes a second discount off an already reduced price, the two don't simply add up, so offers can be worth less than they sound.",
    "formula": "Saving = Price × Discount% ÷ 100   |   Sale price = Price − Saving",
    "example": "Example: 20% off 2,500 saves 500, so you pay 2,000.",
    "table_title": "What common offers are really worth",
    "table_headers": ["Offer", "Real discount", "You pay"],
    "table_rows": [
        ["Buy 1, get the 2nd half price", "25% (two items at the same price)", "75%"],
        ["Buy 2, get 1 free", "33.3% (three items at the same price)", "66.7%"],
        ["Buy 1, get 1 free", "50% (two items at the same price)", "50%"],
        ["30% off, then an extra 20% off", "44%, not 50%", "0.70 × 0.80 = 56%"],
        ["50% off, then an extra 20% off", "60%, not 70%", "0.50 × 0.80 = 40%"]],
    "sections": [
        ("How to use the calculator",
         ol("Enter the original price.", "Enter the discount. For two discounts in a row, see below.", "Press Calculate to see the sale price and the saving.")),
        ("Two discounts in a row",
         p("Run the calculator twice. First enter the original price and the first discount. Then enter the sale price it gives you and the second discount.",
           "Or multiply what you pay after each discount. 30% off means you pay 0.70, and an extra 20% off means you pay 0.80 of that. 0.70 × 0.80 = 0.56, so you pay 56% and save 44%.")),
        ("Finding the original price",
         p("If you know the sale price and the discount, divide the sale price by what you paid as a share. An item for 1,800 after 25% off cost 1,800 ÷ 0.75 = 2,400 before.")),
        ("Buy one, get one free with different prices",
         p("The shop usually makes the cheaper item free. Buy a 4,000 jacket and a 1,600 shirt, and you pay 4,000 for 5,600 worth of clothes. That is 1,600 off, or 28.6%, not 50%.")),
        ("Check the starting price",
         p("A big discount means little if the original price was raised just before the sale. Compare with other shops or with the price a few weeks ago. In India, a shop can't charge more than the MRP printed on a packaged product, so check any \"discount\" against the MRP.")),
        ("Discounts and tax",
         p("For a normal shop discount, GST or sales tax is charged on the reduced price, so the tax goes down too. If prices are shown including tax, the saving shown here already includes the tax you no longer pay.")),
    ],
    "faqs": [
        ("Why isn't 50% off plus 20% off the same as 70% off?", "The extra 20% comes off the price that is already halved. 20% of the remaining 50% is 10%, so the total is 60%."),
        ("Is it better to get the discount before or after tax?", "If both are percentages, the final price is the same either way, because multiplying in a different order gives the same answer."),
        ("How do I compare a discount with cashback?", "Cashback usually comes later and may have conditions or a limit. A 10% discount is worth a little more than 10% cashback, because you keep the money now."),
    ],
    "source": "Basic percentage arithmetic.",
}

# ---------------------------------------------------------------- CURRENCY
FX = {"USD": 1, "EUR": 0.93362, "GBP": 0.78282, "INR": 92.301, "AED": 3.6725, "SAR": 3.75, "PKR": 276.3}
_eur_inr = FX["INR"] / FX["EUR"]
CONTENT["currency"] = {
    "meta_desc": "Convert between 30 currencies, including USD, EUR, GBP, INR, PKR and AED, at dated reference rates, and see what a bank's or card's markup costs you.",
    "sub": "Convert between 30 currencies at dated reference rates. Banks and card companies will charge a little more.",
    "info": """<div class="cv-info-title">Paying by Card Abroad</div>
<div class="info-block"><p>If a card machine offers to charge you in your own currency, say no and pay in the local currency. The machine's rate is often worse than your card's.</p></div>""",
    "definition": "A currency converter turns an amount in one currency into another using an exchange rate. The rates here are reference rates, close to the middle of what banks buy and sell at. When you actually change money, the bank or exchange shop adds its own margin, so you get a little less.",
    "formula": "Amount in B = Amount in A × (rate of B ÷ rate of A), with both rates against the US dollar",
    "example": f"Example: with 1 US dollar = {FX['EUR']} euros and 1 US dollar = {FX['INR']} rupees, 1 euro = {FX['INR']} ÷ {FX['EUR']} = {_eur_inr:.2f} rupees.",
    "table_title": "Currencies fixed to the US dollar",
    "table_headers": ["Currency", "1 US dollar =", "Note"],
    "table_rows": [
        ["UAE dirham (AED)", "3.6725", "Fixed since 1997"],
        ["Saudi riyal (SAR)", "3.75", "Fixed since 1986"],
        ["Qatari riyal (QAR)", "3.64", "Fixed"],
        ["Omani rial (OMR)", "0.3845", "Fixed"],
        ["Hong Kong dollar (HKD)", "7.75 to 7.85", "Kept within this range"]],
    "sections": [
        ("How to use the converter",
         ol("Enter the amount.", "Choose the currency you have and the one you want. The ⇄ button swaps them.", "The answer updates as you type, with a few other major currencies underneath.")
         + p(f"The rates are from {'17 December 2026'}. They are not live, and we update them by hand. Most come from the European Central Bank's daily reference rates. Rates for the Pakistani rupee, Bangladeshi taka and Taiwan dollar are rounded market rates.")),
        ("Why you get less than this",
         p("Banks, exchange shops and card companies make money in two ways: a rate worse than the reference rate, and a fee. Together these are the markup. Airport exchange desks are often the most expensive.")
         + table(["Markup", "1,000 US dollars in rupees", "You lose"], [[f"{m}%", inr(1000 * FX["INR"] * (1 - m / 100)), inr(1000 * FX["INR"] * m / 100)] for m in (0, 1, 3.5, 7)])
         + p("To see a provider's markup, compare its rate with this one. If this page says 92.30 and the bank offers 89.07, the markup is (92.30 − 89.07) ÷ 92.30 = 3.5%.")),
        ("Paying by card abroad",
         ul("Many Indian bank cards charge a fee on foreign spending, often between 2% and 3.5%, plus 18% GST on that fee. Check your card's terms.",
            "If a card machine or cash machine offers to charge you in your own currency, choose the local currency. The other option uses the machine's own rate, which is usually worse.",
            "Cards with no foreign transaction fee, and some travel cards, are often cheaper than cash.")),
        ("Sending money home",
         p(f"When comparing ways to send money, look at how much arrives, not at the fee alone. A service with no fee can still give a poor rate. For example, 1,000 dirhams at the reference rate is {rs(1000 * FX['PKR'] / FX['AED'])}. A service that offers 2% less delivers about {rs(1000 * FX['PKR'] / FX['AED'] * .98)}.")),
    ],
    "faqs": [
        ("Are these live rates?", "No. They are dated reference rates and we update them by hand. Use them for planning, and check the rate with your bank or exchange service before you change money."),
        ("Why do the Gulf currencies hardly move against the dollar?", "Their central banks keep them fixed to the US dollar. They still move against other currencies, such as the rupee, when the dollar moves."),
        ("What is the 'mid-market' rate?", "It is the halfway point between the price at which banks buy a currency and the price at which they sell it. You rarely get exactly this rate yourself."),
        ("Why does the app show the same rates when I'm offline?", "The rates are part of the app, so it works without internet. They are only as fresh as the date shown."),
    ],
    "source": "European Central Bank reference rates, 17 December 2026. Rates for PKR, BDT and TWD are rounded market rates.",
}


# ====================================================================== BATCH 3: HEALTH
import datetime as _dt

NOT_ADVICE = "This is general information, not medical advice. If you have a health condition, are pregnant or take regular medicine, ask your doctor what is right for you."


def bmi(kg, cm):
    return kg / (cm / 100) ** 2


CONTENT["bmi"] = {
    "meta_desc": "Work out your BMI in kg and cm or pounds and inches, see the WHO category, the lower South Asian cut-offs and the healthy weight range for your height.",
    "sub": "Enter your weight and height to see your BMI, its category and a healthy weight range for your height.",
    "info": """<div class="cv-info-title">Good to Know</div>
<div class="info-block"><h4>A Quick Check, Not a Diagnosis</h4><p>BMI can't tell muscle from fat, so it can mislead for very muscular people, older people and during pregnancy.</p></div>
<div class="info-block"><h4>Check Your Waist Too</h4><p>A waist measurement of less than half your height is a useful second check.</p></div>""",
    "definition": "BMI, or body mass index, compares your weight with your height. Doctors use it as a quick first check of whether someone's weight may affect their health. It doesn't measure body fat directly, so it is a starting point, not a diagnosis.",
    "formula": "BMI = weight in kg ÷ (height in metres)²   |   With pounds and inches: 703 × pounds ÷ inches²",
    "example": f"Example: 70 kg and 172 cm. 1.72 × 1.72 = 2.9584, and 70 ÷ 2.9584 = {bmi(70, 172):.1f}. That is in the WHO's normal range.",
    "table_title": "BMI categories for adults",
    "table_headers": ["BMI", "WHO category", "Often used for South Asians"],
    "table_rows": [
        ["Below 18.5", "Underweight", "Underweight"],
        ["18.5 to 22.9", "Normal", "Normal"],
        ["23 to 24.9", "Normal", "Overweight"],
        ["25 to 29.9", "Overweight", "Obese"],
        ["30 and above", "Obese", "Obese"]],
    "sections": [
        ("How to use the calculator",
         ol("Choose metric (kg and cm) or imperial (pounds and inches).",
            "Enter your weight and height. Weigh yourself in the morning, in light clothes, for the most consistent figure.",
            "Press Calculate. The result shows your BMI, the WHO category and the weight range that gives a BMI of 18.5 to 24.9 for your height.")),
        ("Why South Asians use lower cut-offs",
         p("People of South Asian background, including from India and Pakistan, tend to develop type 2 diabetes and heart disease at a lower BMI than people of European background. A World Health Organization expert group noted this in 2004, and Indian guidelines from 2009 treat a BMI of 23 as overweight and 25 as obese.",
           "The calculator shows the WHO categories. If you are South Asian and your BMI is 23 or above, it is worth paying attention to your weight, waist and blood sugar, even if the result says normal.")),
        ("Healthy weight range by height",
         table(["Height", "BMI 18.5 to 24.9", "BMI 18.5 to 22.9"], [[f"{h} cm", f"{18.5 * (h / 100) ** 2:.0f} – {24.9 * (h / 100) ** 2:.0f} kg", f"{18.5 * (h / 100) ** 2:.0f} – {22.9 * (h / 100) ** 2:.0f} kg"] for h in (150, 155, 160, 165, 170, 175, 180, 185)])),
        ("When BMI can mislead",
         ul("<strong>Muscular people</strong> can have a high BMI with little body fat.",
            "<strong>Older people</strong> lose muscle with age, so a normal BMI can hide extra fat.",
            "<strong>Children and teenagers</strong> need a chart for their age and sex. The adult categories don't apply.",
            "<strong>Pregnancy</strong> raises weight for reasons that have nothing to do with fat.")
         + p("Waist size is a helpful second check, because fat around the middle carries more risk. A common rule is to keep your waist under half your height: for 170 cm, under 85 cm.")),
        ("A note on health", p(NOT_ADVICE)),
    ],
    "faqs": [
        ("What is a healthy BMI?", "For most adults, the WHO's normal range is 18.5 to 24.9. Many doctors in South Asia aim for 18.5 to 22.9."),
        ("Can I use this for my child?", "No. For anyone under 18, BMI has to be compared with growth charts for their age and sex. Ask your child's doctor."),
        ("Why does my gym's scale give a different figure?", "Some scales estimate body fat as well, using a small electric current. That is a different measurement from BMI, and it changes with how much water you have drunk."),
        ("How is the healthy weight range worked out?", "It is the weight that gives a BMI of 18.5 at your height, up to the weight that gives 24.9."),
    ],
    "source": "World Health Organization BMI categories; WHO expert consultation on BMI in Asian populations (2004); Indian consensus guidelines on obesity (2009).",
}

# ---------------------------------------------------------------- CALORIE
def mifflin(sex, kg, cm, age):
    return 10 * kg + 6.25 * cm - 5 * age + (5 if sex == "m" else -161)


_b = mifflin("m", 72, 175, 28)
assert round(_b) == 1679 and round(_b * 1.55) == 2602
_bf = mifflin("f", 60, 160, 35)
ACT = [("Mostly sitting", 1.2), ("Light exercise 1 to 3 days a week", 1.375), ("Exercise 3 to 5 days a week", 1.55), ("Hard exercise 6 to 7 days a week", 1.725), ("Physical job or training twice a day", 1.9)]

CONTENT["calorie"] = {
    "meta_desc": "Estimate how many calories you burn in a day, and what to eat to lose, keep or gain weight, using the Mifflin-St Jeor equation.",
    "sub": "Estimate the calories you burn each day, and a sensible target to lose or gain weight.",
    "info": """<div class="cv-info-title">Two Numbers</div>
<div class="info-block"><h4>Resting Burn</h4><p>What your body uses just to stay alive, even lying still all day.</p></div>
<div class="info-block"><h4>Daily Burn</h4><p>Your resting burn plus everything you do. Eat this much to keep your weight the same.</p></div>""",
    "definition": "This calculator estimates two things. Your resting burn (BMR) is the energy your body uses just to keep running. Your daily burn (TDEE) adds the energy for moving, exercising and digesting food. Eating less than your daily burn leads to weight loss over time, and eating more leads to weight gain.",
    "formula": "Men: BMR = 10 × kg + 6.25 × cm − 5 × age + 5   |   Women: BMR = 10 × kg + 6.25 × cm − 5 × age − 161   |   Daily burn = BMR × activity",
    "example": f"Example: a 28-year-old man, 72 kg and 175 cm. 720 + 1,093.75 − 140 + 5 = {_b:,.0f} calories at rest. With exercise 3 to 5 days a week (× 1.55), the daily burn is {round(_b * 1.55):,} calories.",
    "table_title": "Activity levels",
    "table_headers": ["Your week", "Multiply resting burn by", f"Woman, 35, 60 kg, 160 cm"],
    "table_rows": [[n, f"{m}", f"{round(_bf * m):,} calories"] for n, m in ACT],
    "sections": [
        ("How to use the calculator",
         ol("Choose male or female. The two formulas differ slightly.",
            "Enter your age, weight and height.",
            "Pick the activity level that matches a normal week, not your best week. Most people overestimate this, so if in doubt choose the lower one.",
            "Press Calculate. You get your daily burn, your resting burn and targets for losing or gaining weight.")),
        ("What the targets mean",
         ul("<strong>Mild deficit:</strong> 500 calories a day below your daily burn. Many people lose roughly half a kilo a week at first.",
            "<strong>Faster loss:</strong> 1,000 calories below. This is harder to keep up and best done for short periods.",
            "<strong>Lean gain:</strong> 350 calories above, for people building muscle with strength training.")
         + p("The calculator won't suggest less than 1,500 calories a day for men or 1,200 for women. Going lower is best done with a doctor's help.")),
        ("Why weight loss slows down",
         p("A common rule says a kilo of body fat holds about 7,700 calories, so 500 calories less each day loses about half a kilo a week. In practice loss is faster at first, partly from water, and then slows. As you get lighter, your body burns less, so the same eating gives a smaller deficit.",
           "Work out your numbers again after every 4 or 5 kilos you lose, and judge progress over several weeks, not from day to day.")),
        ("How accurate is this?",
         p("The Mifflin-St Jeor equation is one of the most reliable ways to estimate resting burn without lab tests. A review by the American Dietetic Association in 2005 found it was within 10% of measured values for most people. Some people burn noticeably more or less, so treat the result as a starting point. If your weight doesn't change as expected over 3 or 4 weeks, adjust by 100 to 200 calories.")),
        ("A note on health", p(NOT_ADVICE + " This calculator is not suitable during pregnancy or breastfeeding, for under-18s, or for people with an eating disorder.")),
    ],
    "faqs": [
        ("What is the difference between BMR and TDEE?", "BMR is the energy you burn at complete rest. TDEE is your total for the day, including all movement, exercise and digestion."),
        ("Why does the calculator need my age?", "Resting burn falls slowly with age, mostly because people tend to lose muscle as they get older."),
        ("Do I need to count calories exactly?", "No. Many people do well by eating mostly whole foods and watching their weight trend. Counting helps if you want precision or aren't seeing results."),
        ("How do I split my calories into protein, carbs and fat?", "Use your daily burn in our <a href=\"/macro-calculator\">macro calculator</a>."),
    ],
    "source": "Mifflin MD, St Jeor ST et al., American Journal of Clinical Nutrition (1990); Frankenfield D et al., Journal of the American Dietetic Association (2005).",
}

# ---------------------------------------------------------------- PREGNANCY
_lmp = _dt.date(2026, 3, 1)
_due = _lmp + _dt.timedelta(280)
_d = lambda w: (_lmp + _dt.timedelta(7 * w)).strftime("%-d %B %Y")
assert _due == _dt.date(2026, 12, 6)

CONTENT["pregnancy"] = {
    "meta_desc": "Find your estimated due date from your last period or conception date, how many weeks pregnant you are, your trimester and when common scans and tests are due.",
    "sub": "Enter the first day of your last period, or the conception date, to see your due date and how far along you are.",
    "info": """<div class="cv-info-title">About Due Dates</div>
<div class="info-block"><h4>An Estimate</h4><p>Only about 1 in 25 babies arrives on the due date. Most come within two weeks either side.</p></div>
<div class="info-block"><h4>Your Scan Comes First</h4><p>If an early scan gives a different date, your doctor or midwife will usually go by the scan.</p></div>""",
    "definition": "The due date is when your baby is expected, 40 weeks after the first day of your last period. Pregnancy is counted from that day, about two weeks before you conceived, because most people know when their period started but not exactly when they ovulated. That is why you are already called 4 weeks pregnant around the time you miss a period.",
    "formula": "Due date = First day of last period + 280 days   |   or Conception date + 266 days",
    "example": f"Example: if your last period started on 1 March 2026, add 280 days. The due date is {_due.strftime('%-d %B %Y')}.",
    "table_title": "The three trimesters",
    "table_headers": ["Trimester", "Weeks", "What usually happens"],
    "table_rows": [
        ["First", "1 to 12", "Pregnancy test turns positive; first scan to check the dates"],
        ["Second", "13 to 27", "Detailed scan of the baby around 18 to 22 weeks; you start to feel movements"],
        ["Third", "28 to birth", "Regular check-ups; the baby gains most of its weight"]],
    "sections": [
        ("How to use the calculator",
         ol("Choose whether you know the first day of your last period or the conception date.",
            "Pick the date.",
            "Press Calculate. You see the due date, how many weeks pregnant you are today, your trimester, the days left and the coming milestones.")),
        ("A timeline, worked out",
         p("For a last period that started on 1 March 2026:")
         + table(["Week", "Date", "What usually happens"], [
             [4, _d(4), "Period is missed; a home test may turn positive"],
             [6, _d(6), "A heartbeat may show on an early scan"],
             ["11 to 14", f"{_d(11)} to {_d(14)}", "Dating scan, and screening tests if you choose them"],
             ["18 to 22", f"{_d(18)} to {_d(22)}", "Detailed scan of the baby"],
             ["24 to 28", f"{_d(24)} to {_d(28)}", "Blood sugar test for diabetes in pregnancy, in many countries"],
             [37, _d(37), "Early term: the baby is no longer premature"],
             [40, _d(40), "Due date"]])
         + p("Exact weeks for scans and tests differ between countries and hospitals. Follow your own care plan.")),
        ("If your cycle isn't 28 days",
         p("The calculator assumes a 28-day cycle, with ovulation around day 14. If your cycles are longer, you probably ovulated later, so your due date may be later too: add roughly one day for each day your cycle is longer than 28. An early scan, ideally before 14 weeks, gives the most reliable date.")),
        ("Full term and late",
         table(["Name", "Weeks"], [["Early term", "37 weeks to 38 weeks and 6 days"], ["Full term", "39 weeks to 40 weeks and 6 days"], ["Late term", "41 weeks to 41 weeks and 6 days"], ["Post-term", "42 weeks onwards"]])
         + p("These are the American College of Obstetricians and Gynecologists' names. Your doctor or midwife will talk to you about what happens if you go past your due date.")),
        ("After IVF",
         p("With IVF, the date is known exactly. Add 266 days to the egg collection date. After a transfer, add 261 days to a day-5 embryo transfer date or 263 days to a day-3 transfer. To use this calculator, choose \"Conception date\" and enter the egg collection date.")),
        ("A note on health", p("This calculator gives estimates only. Your doctor or midwife will confirm your dates. If you have bleeding, severe pain or are worried about anything, contact them straight away.")),
    ],
    "faqs": [
        ("Why am I 4 weeks pregnant when I only conceived 2 weeks ago?", "Pregnancy is counted from the first day of your last period, about two weeks before conception. Everyone uses this method, so dates are easy to compare."),
        ("How likely is it that my baby comes on the due date?", "Not very: about 1 in 25. Most babies are born between 37 and 42 weeks."),
        ("My scan gives a different date. Which is right?", "Usually the scan, especially an early one. Doctors normally change the due date if the early scan differs by more than about a week."),
        ("Does the calculator keep my dates?", "No. It works on your device and nothing is sent anywhere."),
    ],
    "source": "Naegele's rule (280 days from the last period); American College of Obstetricians and Gynecologists, Committee Opinions 700 (Methods for Estimating the Due Date) and 579 (Definition of Term Pregnancy).",
}

# ---------------------------------------------------------------- SLEEP
def _t(mins):
    mins %= 1440
    h, m = divmod(mins, 60)
    return f"{h % 12 or 12}:{m:02d} {'PM' if h >= 12 else 'AM'}"


CONTENT["sleep"] = {
    "meta_desc": "Find a bedtime or wake-up time that fits whole sleep cycles of about 90 minutes, so you are more likely to wake from light sleep.",
    "sub": "Choose when you need to wake up, or start now, to see times that fit whole sleep cycles.",
    "info": """<div class="cv-info-title">Sleep in Cycles</div>
<div class="info-block"><h4>About 90 Minutes Each</h4><p>Through the night you pass from light sleep to deep sleep to dreaming sleep and back, roughly every 90 minutes.</p></div>
<div class="info-block"><h4>Allow Time to Fall Asleep</h4><p>Most people take 10 to 20 minutes. The calculator adds this for you.</p></div>""",
    "definition": "During the night you go through several sleep cycles, each about 90 minutes long. Waking from deep sleep can leave you groggy, while waking near the end of a cycle, when sleep is lighter, often feels easier. This calculator counts back or forward in 90-minute steps and adds the time it takes you to fall asleep.",
    "formula": "Bedtime = Wake-up time − (90 minutes × cycles) − time to fall asleep",
    "example": f"Example: to wake at 6:30 AM after 5 cycles (7½ hours) and 14 minutes to fall asleep, go to bed at {_t(6 * 60 + 30 - 450 - 14)}.",
    "table_title": "Bedtimes for a 7:00 AM alarm (14 minutes to fall asleep)",
    "table_headers": ["Cycles", "Sleep", "Go to bed at"],
    "table_rows": [[c, f"{c * 1.5:g} hours", _t(7 * 60 - c * 90 - 14)] for c in (6, 5, 4)],
    "sections": [
        ("How to use the calculator",
         ol("Choose \"I need to wake up at\" and enter the time, or choose \"I'm going to sleep now\".",
            "Choose how long you usually take to fall asleep.",
            "Press the button. You get four times, for 6, 5, 4 and 3 cycles.")),
        ("How much sleep do you need?",
         table(["Age", "Hours each night"], [["Children 6 to 12", "9 to 12"], ["Teenagers 13 to 18", "8 to 10"], ["Adults 18 to 64", "7 to 9"], ["65 and over", "7 to 8"]])
         + p("These are the ranges recommended by the American Academy of Sleep Medicine and the US National Sleep Foundation. For most adults, 5 cycles (7½ hours) or 6 cycles (9 hours) fits. 4 cycles (6 hours) is too little for most people night after night.")),
        ("Treat the times as a guide",
         p("90 minutes is an average. Real cycles vary from about 70 to 120 minutes, and they change through the night, so no calculator can promise you'll wake from light sleep. Use the times as a starting point, and adjust by 15 minutes if you still wake up groggy.",
           "Getting enough sleep matters more than hitting the end of a cycle. Seven and a half hours that ends mid-cycle is still better than six hours that ends neatly.")),
        ("Habits that help",
         ul("Get up at the same time every day, including weekends.",
            "Get daylight in the morning and keep the evening dim.",
            "Avoid caffeine in the 8 hours before bed.",
            "Keep the bedroom cool, dark and quiet.",
            "If you can't sleep after about 20 minutes, get up and do something calm until you feel sleepy.")),
        ("A note on health", p("If you snore loudly, stop breathing in your sleep, or feel very sleepy during the day even after enough sleep, see a doctor. These can be signs of sleep apnoea or other problems that are worth treating.")),
    ],
    "faqs": [
        ("Is every sleep cycle exactly 90 minutes?", "No. 90 minutes is an average. Cycles vary between people and through the night."),
        ("Why do I feel tired after 8 hours?", "You may have woken from deep sleep, or the quality of your sleep may be poor. If it happens often, try going to bed 15 to 30 minutes earlier or later."),
        ("Does pressing snooze help?", "Usually not. Short bits of broken sleep rarely feel restful. It is better to set the alarm for the time you will really get up."),
        ("Are naps a good idea?", "A short nap of 20 minutes or so can help without leaving you groggy. Long naps late in the day can make it harder to sleep at night."),
    ],
    "source": "American Academy of Sleep Medicine consensus statements (2015 and 2016); National Sleep Foundation sleep duration recommendations (2015).",
}

# ---------------------------------------------------------------- IDEAL WEIGHT
def ibw(sex, cm):
    ex = max(0, cm / 2.54 - 60)
    f = {"m": [(52, 1.9), (56.2, 1.41), (50, 2.3), (48, 2.7)], "f": [(49, 1.7), (53.1, 1.36), (45.5, 2.3), (45.5, 2.2)]}[sex]
    return [a + b * ex for a, b in f]


assert f"{sum(ibw('m', 172)) / 4:.1f}" == "67.6"
CONTENT["ideal"] = {
    "meta_desc": "Compare four well-known ideal body weight formulas (Robinson, Miller, Devine and Hamwi) for your height, alongside the healthy BMI range.",
    "sub": "See what four well-known formulas give as an ideal weight for your height, side by side.",
    "info": """<div class="cv-info-title">About These Formulas</div>
<div class="info-block"><h4>Made for Doctors</h4><p>The Devine formula is still used to work out doses of some medicines. It was never meant as a personal goal.</p></div>
<div class="info-block"><h4>A Range Is Better</h4><p>For your own target, the healthy BMI range for your height is more useful than a single number.</p></div>""",
    "definition": "An ideal body weight formula gives one reference weight for a given height. Several were published between the 1960s and 1980s, mainly for use in hospitals, for example to work out medicine doses. They only use height and sex, so they can't account for your build, muscle or age.",
    "formula": "Devine, men: 50 kg + 2.3 kg for each inch over 5 feet   |   Devine, women: 45.5 kg + 2.3 kg for each inch over 5 feet",
    "example": f"Example: a man of 172 cm. 172 ÷ 2.54 = 67.7 inches, which is 7.7 inches over 5 feet. 50 + 2.3 × 7.7 = {ibw('m', 172)[2]:.1f} kg.",
    "table_title": "The four formulas",
    "table_headers": ["Formula", "Men at 5 feet", "Men, each extra inch", "Women at 5 feet", "Women, each extra inch"],
    "table_rows": [["Hamwi (1964)", "48.0 kg", "+2.7 kg", "45.5 kg", "+2.2 kg"], ["Devine (1974)", "50.0 kg", "+2.3 kg", "45.5 kg", "+2.3 kg"], ["Robinson (1983)", "52.0 kg", "+1.9 kg", "49.0 kg", "+1.7 kg"], ["Miller (1983)", "56.2 kg", "+1.41 kg", "53.1 kg", "+1.36 kg"]],
    "sections": [
        ("How to use the calculator",
         ol("Choose male or female.", "Enter your height in centimetres. 5 feet is 152.4 cm.", "Press Calculate to see all four results and their average.")),
        ("All four formulas by height",
         table(["Height", "Men (lowest – highest)", "Women (lowest – highest)", "Healthy BMI range"],
               [[f"{h} cm", f"{min(ibw('m', h)):.1f} – {max(ibw('m', h)):.1f} kg", f"{min(ibw('f', h)):.1f} – {max(ibw('f', h)):.1f} kg", f"{18.5 * (h / 100) ** 2:.0f} – {24.9 * (h / 100) ** 2:.0f} kg"] for h in (155, 160, 165, 170, 175, 180, 185, 190)])
         + p("The formulas disagree more as height increases, because they add different amounts per inch. All of them fall inside the healthy BMI range, which is much wider.")),
        ("Which result should I use?",
         p("None of them is the one right answer. If you want a target, the healthy BMI range for your height is a better guide. Your doctor may suggest a narrower goal based on your health, build and age.",
           "Some clinics allow about 10% either way around the Hamwi or Devine result for a small or large frame.")),
        ("Shorter than 5 feet",
         p("The formulas are built from 5 feet upwards. Below that, the calculator uses the 5-foot figure, which is too high for very short adults. Use the <a href=\"/bmi-calculator\">BMI calculator</a>'s healthy range instead.")),
        ("A note on health", p(NOT_ADVICE)),
    ],
    "faqs": [
        ("Why do the four formulas give different results?", "They were built from different groups of people and add different amounts per inch of height. Hamwi rises fastest, Miller slowest."),
        ("Should athletes aim for these weights?", "Not necessarily. Muscle is heavy, so a fit, muscular person may weigh well above every formula and be perfectly healthy."),
        ("Is the average of the four the best answer?", "It smooths out the differences, but it is still only a reference figure. A range is more useful than a single number."),
    ],
    "source": "Hamwi GJ (1964); Devine BJ (1974); Robinson JD et al. (1983); Miller DR et al. (1983).",
}

# ---------------------------------------------------------------- WATER
def water(kg, act=0, clim=0):
    return kg * .035 + (act + clim) * .5


assert f"{water(70, .5, .4):.2f}" == "2.90"
CONTENT["water"] = {
    "meta_desc": "Get a rough daily water target in litres and glasses from your weight, with extra for exercise and hot weather, plus official guidance and signs to watch.",
    "sub": "Get a rough daily water target from your weight, with extra for exercise and heat.",
    "info": """<div class="cv-info-title">Good to Know</div>
<div class="info-block"><h4>Food Counts Too</h4><p>About a fifth of the water you take in comes from food, such as fruit, vegetables, curries and soups.</p></div>
<div class="info-block"><h4>A Simple Check</h4><p>Pale yellow urine usually means you are drinking enough.</p></div>""",
    "definition": "This calculator gives a rough daily target for how much to drink. It starts from 35 ml for every kilo you weigh and adds more for exercise and hot weather. It is a rule of thumb, not an official figure. Your thirst, the colour of your urine and your doctor's advice matter more.",
    "formula": "Litres a day = kg × 0.035 + extra for exercise + extra for heat",
    "example": f"Example: at 70 kg, 70 × 0.035 = 2.45 litres. Moderate exercise adds 0.25 litres and warm weather 0.2 litres, so the target is {water(70, .5, .4):.2f} litres, about {math.ceil(water(70, .5, .4) / .25 - 1e-9)} glasses of 250 ml.",
    "table_title": "Starting amount by weight, before exercise and heat",
    "table_headers": ["Weight", "Litres a day", "250 ml glasses"],
    "table_rows": [[f"{w} kg", f"{water(w):.2f}", math.ceil(water(w) / .25 - 1e-9)] for w in (50, 60, 70, 80, 90, 100)],
    "sections": [
        ("How to use the calculator",
         ol("Enter your weight in kilos.",
            "Choose how much you exercise on a typical day. Moderate adds 0.25 litres, high 0.5 litres and endurance training 0.8 litres.",
            "Choose the weather. Warm adds 0.2 litres, hot and humid 0.45 litres and extreme heat 0.7 litres.")),
        ("What official guidance says",
         p("Health bodies give figures for total water, from food and drinks together:")
         + table(["Source", "Women", "Men"], [["European Food Safety Authority (2010)", "2.0 litres", "2.5 litres"], ["US National Academies (2004)", "2.7 litres", "3.7 litres"]])
         + p("Since about a fifth comes from food, that is roughly 1.6 to 2.2 litres of drinks a day for women and 2.0 to 3.0 litres for men in a mild climate. Our weight-based figure usually falls in the same area.")),
        ("Heat and fasting",
         p("In hot weather, such as summer in Pakistan, India or the Gulf, you can lose a litre or more of sweat an hour when working or exercising outside. Drink regularly, not just when you feel thirsty, and include some salt or an oral rehydration drink if you sweat heavily for hours.",
           "When fasting, for example during Ramadan, spread your drinks between sunset and dawn rather than drinking a lot at once, and choose water-rich foods at suhoor.")),
        ("Can you drink too much?",
         p("Yes, though it is rare. Drinking several litres in a short time, especially during long exercise without salt, can lower the salt level in your blood dangerously. Spread your drinks through the day.")),
        ("A note on health", p("People with kidney, heart or liver problems may be told to drink less. Always follow your doctor's advice over any calculator. " + NOT_ADVICE.split(". ", 1)[0] + ".")),
    ],
    "faqs": [
        ("Do I need 8 glasses a day?", "Eight glasses of 250 ml is 2 litres, a reasonable figure for many adults in mild weather. Larger, active people or people in hot places usually need more."),
        ("Do tea and coffee count?", "Yes. For people who drink them regularly, tea and coffee add to your daily water. So do milk, lassi and soups."),
        ("How do I know if I'm drinking enough?", "Pale yellow urine and rarely feeling thirsty are good signs. Dark urine, headaches and tiredness can mean you need more."),
        ("Where does the 35 ml per kilo come from?", "It is a common rule of thumb used by dietitians. It isn't an official standard, which is why we also show the official figures."),
    ],
    "source": "European Food Safety Authority, Scientific Opinion on Dietary Reference Values for Water (2010); US National Academies, Dietary Reference Intakes for Water (2004). The 35 ml per kg starting figure is a common rule of thumb.",
}

# ---------------------------------------------------------------- MACRO
def macros(goal, kg, tdee):
    cals = min(tdee, max(1200, tdee - 500)) if goal == "cut" else tdee + 300 if goal == "bulk" else tdee
    pg = kg * {"cut": 2.2, "maintain": 1.6, "bulk": 1.9}[goal]
    fg = cals * .27 / 9
    cg = max(30, (cals - pg * 4 - fg * 9) / 4)
    return cals, pg, cg, fg


_m = macros("maintain", 72, 2400)
assert [round(x) for x in _m[1:]] == [115, 323, 72]
CONTENT["macro"] = {
    "meta_desc": "Split your daily calories into grams of protein, carbohydrate and fat for losing fat, keeping your weight or gaining muscle.",
    "sub": "Turn your daily calories into grams of protein, carbs and fat for your goal.",
    "info": """<div class="cv-info-title">Calories per Gram</div>
<div class="info-block"><p>Protein: 4 calories per gram. Carbohydrate: 4 calories per gram. Fat: 9 calories per gram.</p></div>
<div class="info-block"><h4>More Protein When Cutting</h4><p>Extra protein helps keep muscle and keeps you fuller while eating less.</p></div>""",
    "definition": "Macros, short for macronutrients, are the three main parts of food that give you energy: protein, carbohydrate and fat. This calculator sets protein from your body weight, gives fat 27% of your calories, and fills the rest with carbohydrate.",
    "formula": "Calories = 4 × protein grams + 4 × carb grams + 9 × fat grams",
    "example": f"Example: 72 kg, keeping the same weight on 2,400 calories. Protein is 1.6 × 72 = {_m[1]:.0f} g. Fat is 27% of 2,400 = 648 calories, or {_m[3]:.0f} g. The rest, {2400 - _m[1] * 4 - 648:,.0f} calories, is {_m[2]:.0f} g of carbs.",
    "table_title": "How the calculator sets your targets",
    "table_headers": ["Goal", "Calories", "Protein", "Fat", "Carbohydrate"],
    "table_rows": [["Lose fat", "Daily burn − 500 (not below 1,200)", "2.2 g per kg", "27% of calories", "The rest"], ["Keep weight", "Daily burn", "1.6 g per kg", "27% of calories", "The rest"], ["Gain muscle", "Daily burn + 300", "1.9 g per kg", "27% of calories", "The rest"]],
    "sections": [
        ("How to use the calculator",
         ol("Choose your goal.", "Enter your weight in kilos.", "Enter your daily burn. If you don't know it, work it out first with the <a href=\"/calorie-calculator\">calorie calculator</a>.", "Press Calculate to see grams of each and how they split.")),
        ("The three goals for one person",
         p("For someone weighing 72 kg with a daily burn of 2,400 calories:")
         + table(["Goal", "Calories", "Protein", "Carbs", "Fat"], [[n, f"{round(c):,}", f"{round(pg)} g", f"{round(cg)} g", f"{round(fg)} g"] for n, (c, pg, cg, fg) in (("Lose fat", macros("cut", 72, 2400)), ("Keep weight", macros("maintain", 72, 2400)), ("Gain muscle", macros("bulk", 72, 2400)))])),
        ("What 115 g of protein looks like",
         table(["Food", "Protein, roughly"], [["100 g cooked chicken breast", "30 g"], ["2 eggs", "12 g"], ["1 bowl cooked dal (200 g)", "10 to 15 g"], ["100 g paneer", "18 g"], ["200 g plain yoghurt", "7 to 10 g"], ["1 cup cooked chickpeas (160 g)", "14 g"]])
         + p("Spreading protein over 3 or 4 meals is easier than eating a lot at once. If you are vegetarian, dal, chickpeas, paneer, yoghurt, milk and soya help you get there.")),
        ("Do you need to hit the numbers exactly?",
         p("No. Getting protein close to the target most days matters most. Carbs and fat can move around as long as total calories stay roughly on track. Weigh yourself a few times a week and adjust if the trend isn't going the way you want after 3 or 4 weeks.")),
        ("If you carry a lot of body fat",
         p("Protein is based on your whole weight, which overestimates it for people with a lot of body fat. In that case, use your goal weight in the weight box instead.")),
        ("A note on health", p(NOT_ADVICE + " People with kidney disease in particular should not raise their protein without medical advice.")),
    ],
    "faqs": [
        ("Why is protein based on body weight and not a percentage?", "Your body's need for protein depends mainly on your size, not on how much you eat in total. A fixed percentage gives too little when calories are low and more than you need when they are high."),
        ("Is 2.2 g of protein per kg safe?", "For healthy adults, studies have found no harm at these levels. The International Society of Sports Nutrition suggests 1.4 to 2.0 g per kg for people who exercise, and more while losing fat."),
        ("Can I eat less fat than this?", "Going much below about 20% of calories for a long time can make it harder to absorb some vitamins. The calculator uses 27%."),
        ("Does fibre count as carbs?", "Food labels differ: some include fibre in total carbohydrate and some list it separately. The difference is small, so don't worry about it."),
    ],
    "source": "International Society of Sports Nutrition position stands on protein and exercise (2017) and diets and body composition (2017). Protein values of foods are typical figures and vary by brand and cooking.",
}

# ---------------------------------------------------------------- PACE
RACES = [("5K", 5), ("10K", 10), ("Half marathon", 21.0975), ("Marathon", 42.195)]


def hms(s, hours=True):
    s = half_up(s)
    h, m, sec = s // 3600, s % 3600 // 60, s % 60
    return f"{h}:{m:02d}:{sec:02d}" if h or hours else f"{m}:{sec:02d}"


def per_km(s):
    s = half_up(s)
    return f"{s // 60}:{s % 60:02d}"


CONTENT["pace"] = {
    "meta_desc": "Work out your running pace per km and per mile, your speed in km/h and finish times for 5K, 10K, half marathon and marathon.",
    "sub": "Turn a finish time into pace and speed, or a target pace into a finish time.",
    "info": """<div class="cv-info-title">Race Distances</div>
<div class="info-block"><p>5K: 5 km (3.1 miles). 10K: 10 km (6.2 miles). Half marathon: 21.0975 km (13.1 miles). Marathon: 42.195 km (26.2 miles).</p></div>""",
    "definition": "Pace is how long it takes you to run one kilometre or one mile. Runners use it more than speed because it is easy to check on a watch and to plan a race with. This calculator converts between finish time, pace per kilometre, pace per mile and speed.",
    "formula": "Pace per km = Total time ÷ Distance in km   |   Pace per mile = Pace per km × 1.609",
    "example": "Example: 10 km in 50 minutes is 3,000 seconds ÷ 10 = 300 seconds a kilometre, which is 5:00 per km, 8:03 per mile and 12 km/h.",
    "table_title": "Finish times at an even pace",
    "table_headers": ["Pace per km", "Pace per mile", "5K", "10K", "Half marathon", "Marathon"],
    "table_rows": [[per_km(p), per_km(p * 1.609344)] + [hms(p * d, d > 15) for _, d in RACES] for p in (255, 300, 341, 360, 390, 420)],
    "sections": [
        ("How to use the calculator",
         ol("Choose the race distance, or Custom to enter any distance in km.",
            "Choose whether you know the finish time or the pace.",
            "Enter the time or pace and press Calculate. You get pace per km, pace per mile, speed and finish time.")),
        ("Pace for common goals",
         table(["Goal", "Pace per km", "Pace per mile"], [[g, per_km(s / d), per_km(s / d * 1.609344)] for g, s, d in (("5K in 25 minutes", 1500, 5), ("5K in 30 minutes", 1800, 5), ("10K in 1 hour", 3600, 10), ("Half marathon in 2 hours", 7200, 21.0975), ("Marathon in 4 hours", 14400, 42.195), ("Marathon in 5 hours", 18000, 42.195))])
         + p("Aim to run a few seconds per km faster than this, since you lose time at water stations, in crowds and on turns. GPS watches also often measure a little more than the real course.")),
        ("Predicting a longer race",
         p("You can't keep your 5K pace for a marathon. A common estimate is Riegel's formula: time for the new race = time for the known race × (new distance ÷ known distance)<sup>1.06</sup>. It means you slow by about 4% each time the distance doubles.")
         + table(["Known 5K", "Predicted 10K", "Predicted half", "Predicted marathon"], [[hms(t, False)] + [hms(t * (d / 5) ** 1.06, d > 15) for _, d in RACES[1:]] for t in (1500, 1800, 2100)])
         + p("These predictions assume you have trained for the longer distance. For the marathon especially, many runners finish slower than predicted.")),
        ("Even pace wins",
         p("Starting too fast is the most common mistake. Running the first half at or a little slower than your target pace, then speeding up if you feel good, usually gives a better time and a much nicer race.")),
        ("A note on health", p("Build up distance gradually. If you are new to running or have a heart or other health condition, check with a doctor before starting hard training.")),
    ],
    "faqs": [
        ("What pace do I need for a 4-hour marathon?", f"{per_km(14400 / 42.195)} per km, or {per_km(14400 / 42.195 * 1.609344)} per mile, held for the whole 42.195 km."),
        ("What pace do I need for a 2-hour half marathon?", f"{per_km(7200 / 21.0975)} per km, or {per_km(7200 / 21.0975 * 1.609344)} per mile."),
        ("Why does the calculator use 42.195 km, not 42.2?", "42.195 km is the official marathon distance set by World Athletics. Using 42.2 adds a couple of seconds at most, but it is better to be exact."),
        ("How do I convert km/h to pace?", "Divide 60 by the speed. 12 km/h is 60 ÷ 12 = 5 minutes per km."),
    ],
    "source": "World Athletics road race distances; Riegel PS, American Scientist (1981) for race time predictions.",
}


# ====================================================================== BATCH 4: EVERYDAY AND FUN
FUN_NOTE = "This is for fun. It has no scientific basis, so please don't make real decisions based on it."

# ---------------------------------------------------------------- NUMBER TO WORDS
CONTENT["num2words"] = {
    "meta_desc": "Write any number in English words, in lakh and crore or in million and billion, with a line ready for a cheque in rupees or dollars.",
    "sub": "Type a number to see it in words, in lakh and crore or in million and billion, ready for a cheque.",
    "info": """<div class="cv-info-title">Writing a Cheque</div>
<div class="info-block"><p>End the amount in words with "Only" and draw a line through any empty space, so nothing can be added later.</p></div>""",
    "definition": "This tool writes a number out in English words. In India and Pakistan, large numbers are grouped in lakhs (1,00,000) and crores (1,00,00,000). Most other countries group them in thousands, millions and billions. The same amount can sound very different in the two systems, so it helps to see both.",
    "formula": "1 lakh = 1,00,000   |   10 lakh = 1 million   |   1 crore = 10 million   |   100 crore = 1 billion",
    "example": "Example: 1,25,400 is \"One lakh twenty-five thousand four hundred\" in the Indian system and \"One hundred and twenty-five thousand four hundred\" internationally.",
    "table_title": "Indian and international names",
    "table_headers": ["Number", "Indian way of writing", "Indian name", "International way of writing", "International name"],
    "table_rows": [["100 thousand", "1,00,000", "1 lakh", "100,000", "100 thousand"], ["1 million", "10,00,000", "10 lakh", "1,000,000", "1 million"], ["10 million", "1,00,00,000", "1 crore", "10,000,000", "10 million"], ["100 million", "10,00,00,000", "10 crore", "100,000,000", "100 million"], ["1 billion", "1,00,00,00,000", "100 crore (1 arab)", "1,000,000,000", "1 billion"]],
    "sections": [
        ("How to use it",
         ol("Type the number. You can include up to two decimal places, such as 2500.75.", "Choose Indian or International.", "The words appear as you type, with a cheque line underneath. Use the copy button to paste them.")),
        ("Writing a cheque",
         p("In India and Pakistan, section 18 of the Negotiable Instruments Act says that if the amount in words and the amount in figures don't match, the amount in words counts. So write the words carefully.")
         + ul("Start the words right at the beginning of the line.", "End with \"Only\", for example \"Rupees Twelve Thousand Five Hundred Only\".", "Draw a line through any space left after the words and after the figures.", "Write paise as \"and Fifty Paise\", or leave them out if the amount is a whole number.")),
        ("Lakh, crore, arab",
         p("In Pakistan, and sometimes in India, people go one step further: 100 crore is 1 arab and 100 arab is 1 kharab. Newspapers in both countries often switch to million and billion for very large sums, such as budgets.",
           "To change between the two quickly: 1 lakh = 0.1 million, 1 crore = 10 million, and 100 crore = 1 billion. So 2.5 crore is 25 million, and 750 million is 75 crore.")),
        ("Commas in Indian numbers",
         p("Indian numbers put a comma after the first three digits from the right, then after every two: 12,34,56,789. International numbers put a comma after every three: 123,456,789. Both are the same number.")),
    ],
    "faqs": [
        ("How many lakh make a million?", "10 lakh make 1 million."),
        ("How many crore make a billion?", "100 crore make 1 billion."),
        ("Should I write \"and\" in the amount?", "Both are accepted. \"One hundred and twenty\" is common in British and South Asian English, and \"one hundred twenty\" in American English. Banks accept either."),
        ("Should numbers like 25 have a hyphen?", "Yes, in standard English: twenty-one to ninety-nine are written with a hyphen."),
        ("What is the largest number it can handle?", "Up to 999,999,999,999, which is just under one trillion, or about 1 lakh crore."),
    ],
    "source": "Negotiable Instruments Act 1881, section 18 (India and Pakistan). Standard English number names.",
}

# ---------------------------------------------------------------- LOVE
CONTENT["love"] = {
    "meta_desc": "A playful love calculator: enter two names for a fun compatibility score you can share. The same pair always gets the same score, whichever order you type them.",
    "sub": "Enter two names for a playful compatibility score. It is just for fun.",
    "info": """<div class="cv-info-title">Just for Fun</div>
<div class="info-block"><p>The same two names always get the same score, whichever order you type them in. Real relationships depend on trust, kindness and good communication, not on names.</p></div>""",
    "definition": "A love calculator is a party game. It turns two names into a percentage that you can share and laugh about. Ours always gives the same score for the same pair of names, so you can't get a better result by trying again.",
    "formula": "The two names are put in alphabetical order, turned into a number, and that number gives a score from 56% to 96%",
    "example": "Example: \"Maya\" and \"Liam\" give the same score as \"Liam\" and \"Maya\", because the names are sorted before the score is worked out.",
    "table_title": "What the scores say",
    "table_headers": ["Score", "Label"],
    "table_rows": [["90% to 96%", "Soulmates"], ["78% to 89%", "Great match"], ["66% to 77%", "Good match"], ["56% to 65%", "Spark potential"]],
    "sections": [
        ("How to play",
         ol("Type the first name.", "Type the second name.", "Press Calculate, then share the result with the copy buttons if you like.")
         + p("Capital letters don't matter, but spelling does: \"Sara\" and \"Sarah\" give different scores, and so do a nickname and a full name.")),
        ("Why the score is never low",
         p("Scores always fall between 56% and 96%. That's on purpose. It is a game, and nobody needs a computer telling them their relationship scores 3%.")),
        ("How it works",
         p("The calculator puts the two names in alphabetical order, joins them, and turns the letters into one large number. The score comes from that number. It has nothing to do with what the names mean, how they sound or anything about the two people.")),
        ("Want something more meaningful?",
         p("Try our <a href=\"/wyr-calculator\">couple quiz</a>. It compares five everyday habits, such as whether you are a morning or night person and how you handle disagreements. It won't predict your future either, but it can start a good conversation.")),
        ("A note", p(FUN_NOTE)),
    ],
    "faqs": [
        ("Does swapping the names change the score?", "No. The names are sorted first, so the order doesn't matter."),
        ("Are the names saved anywhere?", "No. The score is worked out on your device and nothing is sent to us."),
        ("Is there any science behind it?", "None. Research on relationships points to things like warmth, respect and how couples deal with disagreements, not names."),
        ("Why does my friend's app give a different score?", "Every love calculator uses its own made-up method, so they never agree."),
    ],
    "source": "Our own name-matching game. For entertainment only.",
}

# ---------------------------------------------------------------- LUCKY NUMBER
def digit_root(n, keep=(11, 22, 33)):
    while n > 9 and n not in keep:
        n = sum(int(c) for c in str(n))
    return n


_lp = digit_root(sum(int(c) for c in "19941118"))
assert _lp == 7
CONTENT["lucky"] = {
    "meta_desc": "Find your numerology life path number from your date of birth and a name number from your name, plus a lucky number and colour. Just for fun.",
    "sub": "Enter your name and date of birth to see your life path number, name number and a lucky number. Just for fun.",
    "info": """<div class="cv-info-title">How It Adds Up</div>
<div class="info-block"><p>Letters count from 1 to 9 and then start again: A is 1, I is 9, J is 1 again, Z is 8. Totals are added up until one digit is left, except 11, 22 and 33.</p></div>""",
    "definition": "Numerology is an old tradition that gives meanings to numbers. Its best-known figure, the life path number, comes from adding the digits of your date of birth until one digit is left. A name number does the same with the letters of your name. There is no evidence that these numbers say anything about a person, but many people enjoy them.",
    "formula": "Life path = add every digit of your date of birth, then add again until 1 to 9 is left (11, 22 and 33 are kept)",
    "example": "Example: born 18 November 1994. 1 + 9 + 9 + 4 + 1 + 1 + 1 + 8 = 34, and 3 + 4 = 7. The life path number is 7.",
    "table_title": "Letter values",
    "table_headers": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "table_rows": [["A", "B", "C", "D", "E", "F", "G", "H", "I"], ["J", "K", "L", "M", "N", "O", "P", "Q", "R"], ["S", "T", "U", "V", "W", "X", "Y", "Z", ""]],
    "sections": [
        ("How to use it",
         ol("Enter your name. Only the letters A to Z count, so spaces and other characters are ignored.", "Enter your date of birth.", "Press Calculate.")),
        ("What the results are",
         ul("<strong>Life path number:</strong> from your date of birth, as in the example above.",
            "<strong>Name number:</strong> the letter values of your name added up and reduced to one digit.",
            "<strong>Lucky number and colour:</strong> our own playful mix of the two numbers. They aren't part of traditional numerology.")),
        ("A name worked out",
         p("Take ALEX: A = 1, L = 3, E = 5, X = 6. 1 + 3 + 5 + 6 = 15, and 1 + 5 = 6. Add RIVERA the same way, then add the two totals together and reduce again.")),
        ("Why some numerologists get a different answer",
         p("Some add the day, month and year separately first and then combine them. Usually this gives the same final digit, but it can change whether you reach 11, 22 or 33. Some also use a different letter system, the Chaldean one. So other websites may give you a different number.")),
        ("Why adding digits works the way it does",
         p("Adding the digits of a number again and again gives the same result as dividing by 9 and keeping the remainder, with 9 instead of 0. That is simply how our base-10 counting works, which is why the result always lands between 1 and 9.")),
        ("A note", p(FUN_NOTE)),
    ],
    "faqs": [
        ("What are 11, 22 and 33?", "In numerology these are called master numbers and aren't reduced further. The calculator keeps them for the life path number."),
        ("Should I use my full name or the name I go by?", "Traditionally, the full name on your birth certificate. Try both if you like; it is only for fun."),
        ("Is numerology scientific?", "No. It is a tradition, not a science, and there is no evidence that it predicts anything."),
    ],
    "source": "Western (Pythagorean) numerology, a tradition. Lucky number and colour are our own addition. For entertainment only.",
}

# ---------------------------------------------------------------- ZODIAC
CONTENT["zodiac"] = {
    "meta_desc": "Find your Western sun sign, a rough moon sign, your Chinese zodiac animal and your element from your date of birth. Just for fun.",
    "sub": "Enter your date of birth to see your sun sign, Chinese zodiac animal and a rough moon sign. Just for fun.",
    "info": """<div class="cv-info-title">Two Zodiacs</div>
<div class="info-block"><p>Western astrology ties the signs to the seasons. Indian (Vedic) astrology ties them to the stars, so your sign there is often the one before.</p></div>""",
    "definition": "Western astrology divides the year into twelve signs, based on where the Sun appears against the sky on your birthday. The Chinese zodiac gives each year an animal, in a twelve-year cycle that starts at Lunar New Year. Astrology isn't a science, but the signs are a popular part of many cultures.",
    "formula": "Sun sign = the sign whose dates include your birthday   |   Chinese animal = your lunar year in a 12-year cycle",
    "example": "Example: born on 4 August 1996. 4 August falls between 23 July and 22 August, so the sun sign is Leo. 1996 was a Year of the Rat, which began at Lunar New Year on 19 February 1996.",
    "table_title": "Western sun signs",
    "table_headers": ["Sign", "Dates", "Element"],
    "table_rows": [["Aries", "21 Mar – 19 Apr", "Fire"], ["Taurus", "20 Apr – 20 May", "Earth"], ["Gemini", "21 May – 20 Jun", "Air"], ["Cancer", "21 Jun – 22 Jul", "Water"], ["Leo", "23 Jul – 22 Aug", "Fire"], ["Virgo", "23 Aug – 22 Sep", "Earth"], ["Libra", "23 Sep – 22 Oct", "Air"], ["Scorpio", "23 Oct – 21 Nov", "Water"], ["Sagittarius", "22 Nov – 21 Dec", "Fire"], ["Capricorn", "22 Dec – 19 Jan", "Earth"], ["Aquarius", "20 Jan – 18 Feb", "Air"], ["Pisces", "19 Feb – 20 Mar", "Water"]],
    "sections": [
        ("How to use it",
         ol("Enter your date of birth.", "If you know roughly when you were born, choose the closest time. This is only needed for the moon sign.", "Press the button to see your signs.")),
        ("Born on the edge of two signs?",
         p("The dates in the table are typical, but the exact moment the Sun moves into a new sign shifts by about a day from year to year. If your birthday is on the first or last day of a sign, you may belong to the other one. An astrologer would check your exact time and place of birth.")),
        ("Why the Indian zodiac gives a different sign",
         p("Vedic, or Indian, astrology measures the signs against the fixed stars. Western astrology measures them from the spring equinox. Over the centuries these two have drifted about 24 degrees apart, almost a whole sign. So someone who is a Leo in Western astrology is often a Cancer in Vedic astrology.")),
        ("The Chinese zodiac",
         p("The twelve animals are Rat, Ox, Tiger, Rabbit, Dragon, Snake, Horse, Goat, Monkey, Rooster, Dog and Pig. The year changes at Lunar New Year, between 21 January and 20 February, not on 1 January. If you were born in January or early February, your animal may be the one of the year before. The calculator checks this for you.")),
        ("About the moon sign",
         p("The Moon moves through a sign in about two and a half days, so the moon sign depends on the time of birth. The calculator uses a simple average of the Moon's movement and a few set times, so treat it as a rough guess. It can be one sign out.")),
        ("A note", p(FUN_NOTE)),
    ],
    "faqs": [
        ("Which planets rule the signs?", "Each sign is linked with a planet. Modern astrology gives Scorpio to Pluto, Aquarius to Uranus and Pisces to Neptune. Older astrology gave them to Mars, Saturn and Jupiter."),
        ("Why is the Life Path number shown here?", "Many people who enjoy star signs also like numerology. It is worked out from your date of birth, as on our <a href=\"/lucky-calculator\">numerology page</a>."),
        ("Is astrology scientific?", "No. Careful studies have found no link between star signs and personality. Enjoy it as a tradition and a talking point."),
        ("Is my date of birth saved?", "No. Everything is worked out on your device."),
    ],
    "source": "Common Western (tropical) zodiac dates; Chinese zodiac with Lunar New Year dates. For entertainment only.",
}

# ---------------------------------------------------------------- COUPLE QUIZ
CONTENT["wyr"] = {
    "meta_desc": "A five-question couple quiz: both partners answer about weekends, sleep, holidays, disagreements and money to see where your habits match and where to talk.",
    "sub": "Both partners answer five everyday questions. See where your habits match and where to talk.",
    "info": """<div class="cv-info-title">Why These Five?</div>
<div class="info-block"><p>Free time, sleep, holidays, disagreements and money are everyday things couples often see differently. Knowing where you differ makes it easier to agree on how to handle it.</p></div>""",
    "definition": "This quiz asks both partners the same five questions about everyday life. It counts how many answers match and shows the match as a percentage. It is a conversation starter, not a test: couples with different answers can be very happy, as long as they talk about the differences.",
    "formula": "Match = number of matching answers ÷ 5 × 100",
    "example": "Example: if you answer 4 of the 5 questions the same way, your match is 80%, and the one question where you differ is a good thing to talk about.",
    "table_title": "The five questions, and ideas when you differ",
    "table_headers": ["Question", "Ideas if you answer differently"],
    "table_rows": [["Ideal Friday evening: in or out?", "Take turns, or do both: dinner out, home early."], ["Early bird or night owl?", "Protect the hours you are both awake, such as dinner."], ["Planned or spontaneous holidays?", "Book the essentials, leave some days free."], ["Talk now or cool off first?", "Agree on a short break, then come back to it at a set time."], ["Save first or enjoy now?", "Save a fixed amount automatically, then spend the rest without guilt."]],
    "sections": [
        ("How to play",
         ol("Sit together, or pass the phone between you.", "Partner 1 picks an answer for each question in the left column. Partner 2 does the same on the right. Try not to look at each other's answers first.", "Press the button to see how many match.")),
        ("Reading your result",
         ul("<strong>5 of 5:</strong> your daily habits line up well. Enjoy it, and remember that people change over time.",
            "<strong>3 or 4 of 5:</strong> common for happy couples. Talk about the ones that differ.",
            "<strong>2 or fewer:</strong> you are different in many everyday ways. That can work very well. It just means agreeing on how to handle the differences matters more.")),
        ("Differences are normal",
         p("Relationship researcher John Gottman found that most disagreements between couples are about lasting differences in personality or habits that never fully go away. What mattered in his studies was not whether couples disagreed, but how kindly and calmly they handled it.")),
        ("Not just for couples",
         p("Friends, flatmates and people going on holiday together can play too. The same five questions cover a lot of what people live with day to day.")),
        ("A note", p("This quiz is a conversation starter. It can't measure love or predict whether a relationship will last.")),
    ],
    "faqs": [
        ("Do happy couples need the same answers?", "No. Many happy couples are very different. What matters is respect and how you sort out differences."),
        ("Which difference causes the most trouble?", "Often how you handle disagreements. If one of you wants to talk straight away and the other needs time, agree on a short break and a time to come back to it."),
        ("Are our answers saved?", "No. Everything stays on your device."),
    ],
    "source": "Our own five-question quiz, for conversation. Gottman JM, The Seven Principles for Making Marriage Work (1999).",
}

# ---------------------------------------------------------------- AGE
_ag = (_dt.date(2026, 12, 3) - _dt.date(1995, 6, 15)).days
assert _ag == 11494
CONTENT["age"] = {
    "meta_desc": "Work out your exact age in years, months and days on any date, with total days lived and days until your next birthday. Useful for exam and job age limits.",
    "sub": "Find your exact age in years, months and days on any date, and how long until your next birthday.",
    "info": """<div class="cv-info-title">Good to Know</div>
<div class="info-block"><h4>Age on a Set Date</h4><p>Exams and jobs often set an age limit on a fixed date. Change the second date to that one.</p></div>
<div class="info-block"><h4>Leap Years Included</h4><p>The calculator counts real month lengths and 29 February.</p></div>""",
    "definition": "This calculator counts how many full years, months and days have passed between your date of birth and another date. That is the age used on forms, for exams and for jobs, which count whole birthdays rather than a decimal figure.",
    "formula": "Age = full years since birth, then full months since the last birthday, then days since the last monthly date",
    "example": f"Example: born on 15 June 1995, on 3 December 2026 you are 31 years, 5 months and 18 days old. That is 377 full months, or {_ag:,} days.",
    "table_title": "How long each month is",
    "table_headers": ["Months", "Days", "Note"],
    "table_rows": [["January, March, May, July, August, October, December", "31", ""], ["April, June, September, November", "30", ""], ["February", "28 or 29", "29 in leap years: years divisible by 4, except 1900, 2100 and other century years not divisible by 400"]],
    "sections": [
        ("How to use the calculator",
         ol("Enter your date of birth.", "The second date starts as today. Change it to check your age on another date, such as an exam's age limit date.", "Press Calculate to see your age, total months and days, and your next birthday.")),
        ("Checking an age limit",
         p("Government exams and job adverts in India and Pakistan often say something like \"between 21 and 30 years as on 1 August 2027\". Enter that date as the second date. If the result is 30 years and some months, you are usually still within a limit of 30, since you haven't turned 31. Always read the advert's own rules: some count up to the day before a birthday, and many allow extra years for some groups.")),
        ("Why not just divide the days by 365?", p(f"Because years aren't all the same length. {_ag:,} days ÷ 365.25 gives 31.47 years, but forms ask for whole years, months and days. Counting real calendar dates gives the answer an official would get.")),
        ("Born on 29 February",
         p("In a year without 29 February, the calculator treats your birthday as 1 March. That is the rule in some places, such as Hong Kong. Elsewhere it can be 28 February. If the exact date matters legally, check the rule where you live.")),
        ("Counting months when days don't fit",
         p("If you were born on the 31st, some months don't have that day. The calculator then counts the days from the 1st of the next month. For example, from 31 January, one month later is counted as 1 March.")),
    ],
    "faqs": [
        ("Is the result the same as my age on official forms?", "Yes, it counts full years, months and days the same way. Some forms only want years, which is the first number."),
        ("Can I work out the age of someone on a future date?", "Yes. Put the future date as the second date."),
        ("Does it count the day of birth?", "No. On your birthday you are exactly a whole number of years, months and 0 days old."),
        ("Is my date of birth saved?", "No. Everything is worked out on your device."),
    ],
    "source": "Gregorian calendar date arithmetic.",
}

# ---------------------------------------------------------------- DATE
def weekdays(a, b):
    return sum(1 for i in range((b - a).days) if (a + _dt.timedelta(i)).weekday() < 5)


_a, _b = _dt.date(2027, 1, 1), _dt.date(2027, 3, 31)
CONTENT["date"] = {
    "meta_desc": "Count the days, weeks and weekdays between two dates, or add or subtract days from a date to find a deadline, notice period or due date.",
    "sub": "Count the days and weekdays between two dates, or add days to a date to find a deadline.",
    "info": """<div class="cv-info-title">Common Uses</div>
<div class="info-block"><p>Notice periods, invoice due dates, visa stays, project deadlines and counting down to an event.</p></div>""",
    "definition": "This calculator does two things. It counts the days between two dates, with the number of weekdays and weekend days in between. Or it adds or subtracts a number of days from a date, so you can find a deadline or look back to a start date.",
    "formula": "Days between = End date − Start date   |   New date = Start date + days",
    "example": "Example: 90 days after 1 March 2026 is 30 May 2026, because March has 31 days and April 30.",
    "table_title": "Common periods",
    "table_headers": ["Days", "Weeks", "Weekdays, roughly", "Often used for"],
    "table_rows": [["14", "2", "10", "Two weeks' notice"], ["30", "4.3", "21 to 22", "Invoices due in 30 days, one month's notice"], ["60", "8.6", "42 to 43", "Two months' notice"], ["90", "12.9", "64 to 65", "Three months' notice, short visas"], ["180", "25.7", "128 to 129", "Six months"]],
    "sections": [
        ("How to use the calculator",
         ol("Choose \"Days between dates\" or \"Add / subtract days\".", "Pick the dates, or a start date and the number of days. Use a minus sign to go backwards, such as −30.", "Press Calculate.")),
        ("Is the last day counted?",
         p(f"The count is the number of days from one date to the other, like counting nights in a hotel. 1 January to 2 January is 1 day. If you need to include both the first and last day, as some leave rules do, add 1. For example, 1 January to 31 March 2027 is {(_b - _a).days} days, or {(_b - _a).days + 1} if both ends count.")),
        ("Weekdays and holidays",
         p(f"Weekdays are Monday to Friday, counted from the start date up to the day before the end date. 1 January to 31 March 2027 has {weekdays(_a, _b)} of them. Public holidays aren't taken off, because they differ by country and region. Subtract any that fall on weekdays in your area.",
           "If your weekend isn't Saturday and Sunday, the weekday count won't fit. In that case, count from the total days instead.")),
        ("Notice periods and months",
         p("When a contract says \"one month's notice\", it usually means the same date next month, not 30 days. 15 March to 15 April is 31 days, while 15 February to 15 March is only 28 or 29. If your contract gives a number of days, use that number here.")),
        ("Visa stays",
         p("Some visa rules count days in a rolling period. For example, the Schengen area allows 90 days in any 180-day period, with both the arrival and departure days counted. Check the official rules for your visa, as this calculator doesn't track several trips.")),
    ],
    "faqs": [
        ("How do I subtract days?", "Choose \"Add / subtract days\" and type a minus number, such as −45."),
        ("Why does a month show as 30.4 days?", "An average year has 365.25 days. Divided by 12 months, that is 30.4375 days a month. The \"approx. months\" figure uses this average."),
        ("Does it handle leap years?", "Yes. It uses the real calendar, including 29 February."),
    ],
    "source": "Gregorian calendar date arithmetic.",
}

# ---------------------------------------------------------------- UNIT
CONTENT["unit"] = {
    "meta_desc": "Convert weight, length, temperature, volume, speed and area between metric and imperial units, all at once, with exact conversion figures.",
    "sub": "Type a value once to see it in every unit of that kind, metric and imperial.",
    "info": """<div class="cv-info-title">Exact by Definition</div>
<div class="info-block"><p>1 inch = 2.54 cm. 1 pound = 0.45359237 kg. 1 mile = 1.609344 km. These are exact, set by international agreement in 1959.</p></div>""",
    "definition": "A unit converter changes a measurement from one unit to another, for example kilos to pounds or Celsius to Fahrenheit. This one shows every unit in a group at once, so you can compare without converting again.",
    "formula": "°F = °C × 9 ÷ 5 + 32   |   °C = (°F − 32) × 5 ÷ 9   |   K = °C + 273.15",
    "example": "Example: 10 kg × 2.20462 = 22.05 pounds. 25 °C × 9 ÷ 5 + 32 = 77 °F.",
    "table_title": "Useful conversions",
    "table_headers": ["Kind", "Metric", "Imperial or US"],
    "table_rows": [["Weight", "1 kg = 2.20462 pounds", "1 pound = 453.59 g"], ["Length", "1 metre = 3.28084 feet", "1 inch = 2.54 cm; 1 mile = 1.609344 km"], ["Volume", "1 litre = 0.264172 US gallons", "1 US gallon = 3.78541 litres; 1 US cup = 236.6 ml"], ["Area", "1 hectare = 10,000 m² = 2.47105 acres", "1 acre = 43,560 ft² = 4,046.86 m²"], ["Temperature", "0 °C = 32 °F", "−40 °C = −40 °F"]],
    "sections": [
        ("How to use the converter",
         ol("Choose a kind of measurement: weight, length, temperature, volume, speed or area.", "Choose the unit you have.", "Type the value. Every other unit updates as you type.")),
        ("Temperature in your head",
         p("Double the Celsius figure and add 30 for a rough Fahrenheit figure. 20 °C becomes about 70 °F (exactly 68 °F). Going the other way, take 30 off and halve. The error grows at very high or low temperatures.")
         + table(["Celsius", "Fahrenheit", "What it feels like"], [["0", "32", "Water freezes"], ["20", "68", "Room temperature"], ["37", "98.6", "Normal body temperature"], ["40", "104", "A very hot day"], ["100", "212", "Water boils at sea level"]])),
        ("US and UK gallons and cups",
         p("A US gallon is 3.785 litres. A UK (imperial) gallon is 4.546 litres, about 20% larger. This converter uses US gallons, cups and fluid ounces. In recipes, a US cup is 236.6 ml, while many other countries use a metric cup of 250 ml.")),
        ("Land measures in India and Pakistan",
         p("Property is often measured in local units that this converter doesn't include:")
         + ul("1 square yard (gaj) = 9 square feet = 0.836 m².",
              "In Pakistan, 1 kanal = 20 marla. A marla is 225 square feet in many housing schemes and 272.25 square feet in older land records, so check which one a property uses.",
              "A bigha varies a great deal from state to state, so always check the local size.")
         + p("Convert to square feet or square metres first, then use the area converter.")),
        ("Speed",
         p("1 knot is exactly 1.852 km/h, the speed of one nautical mile an hour, used at sea and in the air. 100 km/h is about 62 mph.")),
    ],
    "faqs": [
        ("At what temperature are Celsius and Fahrenheit the same?", "At −40. −40 °C is exactly −40 °F."),
        ("How many square feet are in an acre?", "43,560. A hectare is 107,639 square feet, or about 2.47 acres."),
        ("Why are my kitchen scales' pounds different?", "They shouldn't be: 1 pound is exactly 453.59237 g everywhere. Small differences come from rounding on the display."),
        ("Does it work offline?", "Yes. The conversion figures are built into the page, so nothing needs to be downloaded."),
    ],
    "source": "International yard and pound agreement (1959); NIST Special Publication 811; BIPM SI Brochure.",
}
