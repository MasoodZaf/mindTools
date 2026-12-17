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
