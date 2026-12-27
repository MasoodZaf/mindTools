"""The CalcHive guides at /blog/<slug>, listed at /guides.

Figures are worked out here with the same rules as CalcHive/app.js, and the key ones are
asserted, so a changed rule stops the build instead of leaving an old number in the text.
The older EMI guide lives in CalcHive/blog/ as HTML and is read by load_blog_posts().
"""

import math

PUBLISHED = "2026-12-27"

# ── number formats ──────────────────────────────────────────────────────────
def lakh(v):
    """1234567 -> 12,34,567"""
    s = str(int(round(abs(v))))
    head, tail = s[:-3], s[-3:]
    parts = []
    while head:
        parts.insert(0, head[-2:])
        head = head[:-2]
    return ("−" if v < 0 else "") + ",".join(parts + [tail])

inr = lambda v: "₹" + lakh(v)
pkr = lambda v: f"Rs\u00a0{round(v):,}"

def table(headers, rows):
    head = "".join(f"<th>{h}</th>" for h in headers)
    body = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="seo-table"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'

# ── rules ───────────────────────────────────────────────────────────────────
def slab_tax(income, slabs):
    tax = 0
    for i, (start, rate) in enumerate(slabs):
        end = slabs[i + 1][0] if i + 1 < len(slabs) else float("inf")
        if income > start:
            tax += (min(income, end) - start) * rate / 100
    return tax

PK_SALARY = [(600000, 1), (1200000, 11), (2200000, 20), (3200000, 25), (4100000, 29), (5600000, 32), (7000000, 35)]
pk_tax = lambda income: round(slab_tax(income, PK_SALARY))

def india_new(gross, employer_nps=0):
    x = max(0, gross - 75000 - employer_nps)
    assert x <= 5000000, "surcharge is not handled here"
    slabs = [(400000, 5), (800000, 10), (1200000, 15), (1600000, 20), (2000000, 25), (2400000, 30)]
    return round((0 if x <= 1200000 else min(slab_tax(x, slabs), x - 1200000)) * 1.04)

def india_old(gross, deductions):
    x = max(0, gross - 50000 - deductions)
    assert x <= 5000000, "surcharge is not handled here"
    return round((0 if x <= 500000 else slab_tax(x, [(250000, 5), (500000, 20), (1000000, 30)])) * 1.04)

def india_break_even(gross):
    """Deductions (on top of the standard deduction) at which both regimes cost the same."""
    lo, hi = 0, gross
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if india_old(gross, mid) > india_new(gross) else (lo, mid)
    return math.ceil(round(hi, 2) / 1000) * 1000

def emi(loan, rate, months):
    r = rate / 1200
    return loan * r * (1 + r) ** months / ((1 + r) ** months - 1)

def repay(loan, rate, pay, lump_month=0, lump=0, extra=0, keep_months=0):
    """Returns (months, total interest, final EMI). keep_months: lower the EMI after the lump sum and keep the end date."""
    owed, month, interest, r = loan, 0, 0, rate / 1200
    while owed > 0.005:
        month += 1
        interest += owed * r
        owed = owed * (1 + r)
        owed -= min(owed, pay + extra)
        if month == lump_month:
            owed -= min(owed, lump)
            if keep_months:
                pay = emi(owed, rate, keep_months - month)
    return month, interest, pay

def sip(amount, monthly_rate, months):
    return amount * ((1 + monthly_rate) ** months - 1) / monthly_rate * (1 + monthly_rate)

def yearly_rate(amount, months, value):
    """The steady yearly return (XIRR for equal monthly payments) that gives this value."""
    lo, hi = 1e-9, 0.1
    for _ in range(100):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if sip(amount, mid, months) < value else (lo, mid)
    return ((1 + lo) ** 12 - 1) * 100

def sip_through(returns, amount):
    value = 0
    for y in returns:
        g = (1 + y / 100) ** (1 / 12)
        for _ in range(12):
            value = (value + amount) * g
    return value

def time_text(months):
    y, m = divmod(months, 12)
    return " and ".join(filter(None, [f"{y} years" if y > 1 else "1 year" if y else "", f"{m} months" if m > 1 else "1 month" if m else ""]))


# ── 1. Pakistan salary tax ──────────────────────────────────────────────────
def pakistan_salary():
    assert [pk_tax(m * 12) for m in (80000, 150000, 350000)] == [3600, 72000, 570000]
    raise_total = pk_tax(150000 * 6 + 200000 * 6)
    taken = pk_tax(1800000) / 2
    assert (raise_total, taken) == (105000, 36000)
    credit = pk_tax(3000000) / 3000000 * 300000
    assert round(credit) == 27600
    rows = [(f"{m:,}", f"{pk_tax(m * 12):,}", f"{pk_tax(m * 12) / 12:,.0f}", f"{pk_tax(m * 12) / (m * 12) * 100:.1f}%") for m in (50000, 80000, 150000, 250000, 350000, 600000)]
    return {
      "slug": "pakistan-salary-tax-2026-27-explained",
      "title": "Salary Tax in Pakistan 2026-27, Explained | CalcHive",
      "h1": "How Salary Tax Works in Pakistan in 2026-27",
      "desc": "How your employer works out income tax on your salary in Pakistan for 2026-27, with three full examples, what a mid-year raise does, and how to pay less.",
      "about": "Income tax on salary in Pakistan",
      "card": "Three salaries worked out step by step, what a mid-year raise does to your payslip, and why filing on time now matters more.",
      "body": f"""
<div class="seo-answer"><p><strong>In short:</strong> your employer adds up your taxable salary for the year (July to June), works out the tax with the FBR slabs, and takes it in monthly parts. On {pkr(150000)} a month the tax is {pkr(72000)} a year, or {pkr(6000)} a month. Salary up to {pkr(50000)} a month is tax-free.</p></div>
<p>Many people see “income tax” on their payslip and can't tell where the number came from. This guide shows the steps for tax year 2027, which runs from 1 July 2026 to 30 June 2027. For your own figure, use the <a href="/pakistan-salary-calculator">Pakistan salary calculator</a>.</p>

<h2>The slabs for salaried people</h2>
{table(["Taxable salary for the year", "Rate on this part"], [
  ["First Rs 600,000", "0%"], ["Rs 600,001 to 1,200,000", "1%"], ["Rs 1,200,001 to 2,200,000", "11%"], ["Rs 2,200,001 to 3,200,000", "20%"],
  ["Rs 3,200,001 to 4,100,000", "25%"], ["Rs 4,100,001 to 5,600,000", "29%"], ["Rs 5,600,001 to 7,000,000", "32%"], ["Above Rs 7,000,000", "35%"]])}
<p>Each rate applies only to the part of your salary inside that slab. If you cross a limit by {pkr(1000)}, only that {pkr(1000)} is taxed at the higher rate. A raise never leaves you with less money because of the slabs.</p>
<p>These rates are for people whose salary is more than 75% of their taxable income. If yours is less than that, you pay the higher business rates. Our <a href="/pakistan-income-tax-calculator">income tax calculator</a> covers both.</p>

<h2>Three salaries, step by step</h2>
<h3>Rs 80,000 a month</h3>
<ol>
<li>Salary for the year: 80,000 × 12 = {pkr(960000)}.</li>
<li>Part above {pkr(600000)}: {pkr(360000)}.</li>
<li>Tax: 1% of {pkr(360000)} = {pkr(3600)} a year, or <strong>{pkr(300)} a month</strong>.</li>
</ol>
<h3>Rs 150,000 a month</h3>
<ol>
<li>Salary for the year: {pkr(1800000)}.</li>
<li>1% on the part from {pkr(600000)} to {pkr(1200000)}: {pkr(6000)}.</li>
<li>11% on the {pkr(600000)} above {pkr(1200000)}: {pkr(66000)}.</li>
<li>Tax: {pkr(72000)} a year, or <strong>{pkr(6000)} a month</strong>.</li>
</ol>
<h3>Rs 350,000 a month</h3>
<ol>
<li>Salary for the year: {pkr(4200000)}.</li>
<li>Tax on the first {pkr(4100000)}: 6,000 + 110,000 + 200,000 + 225,000 = {pkr(541000)}.</li>
<li>29% on the last {pkr(100000)}: {pkr(29000)}.</li>
<li>Tax: {pkr(570000)} a year, or <strong>{pkr(47500)} a month</strong>.</li>
</ol>
<p>Here is the same sum for more salaries. The last column shows how small the tax is as a share of the whole salary, even when the top slab looks high.</p>
{table(["Monthly salary (Rs)", "Tax per year", "Tax per month", "Share of salary"], rows)}

<h2>Why your tax jumps after a raise</h2>
<p>Suppose you earn {pkr(150000)} a month from July to December, and {pkr(200000)} from January.</p>
<ol>
<li>From July to December your employer expects {pkr(1800000)} for the year and takes {pkr(6000)} a month. By the end of December that is {pkr(taken)}.</li>
<li>In January the expected salary for the year becomes 900,000 + 1,200,000 = {pkr(2100000)}. The tax on that is {pkr(raise_total)}.</li>
<li>{pkr(raise_total - taken)} is still to be paid over 6 months, which is <strong>{pkr((raise_total - taken) / 6)} a month</strong>.</li>
</ol>
<p>So the monthly tax goes from {pkr(6000)} to {pkr((raise_total - taken) / 6)}. That isn't a mistake. It covers the tax on the higher salary for the months that are left. From next July, on {pkr(200000)} all year, it will be {pkr(pk_tax(2400000) / 12)} a month.</p>
<p>The same thing happens with a bonus. Your payroll office may take the extra tax in the bonus month or spread it out, but the total for the year is the same.</p>

<h2>Legal ways to pay less</h2>
<ul>
<li><strong>Medical allowance.</strong> Up to 10% of your basic pay is tax-free if your job gives you no other medical cover. Check that your payslip shows it as a separate line.</li>
<li><strong>Voluntary pension fund.</strong> Money you put into an approved pension fund earns a tax credit at your average tax rate. On a taxable salary of {pkr(3000000)} the tax is {pkr(276000)}, which is 9.2%. Putting in {pkr(300000)} would cut the tax by about {pkr(credit)}. The limit is usually given as 20% of your taxable income, and the money is meant to stay until retirement.</li>
<li><strong>Donations to approved bodies.</strong> These earn a credit in the same way. The usual limit is 30% of your taxable income. Pay through a bank and keep the receipt.</li>
<li><strong>Tax you have already paid elsewhere.</strong> Tax collected on phone bills, vehicles and some other payments may count towards your total when you file. Keep the certificates.</li>
</ul>
<p>We found the pension and donation limits on tax advisers' websites, not in an FBR document, so confirm them before you invest or donate. You can give your employer proof during the year, or claim when you file your return.</p>

<h2>You still need to file a return</h2>
<p>Tax taken from your salary isn't the same as filing. The normal deadline for individuals is 30 September after the tax year ends, so for 2026-27 that is 30 September 2027. FBR sometimes extends it, as it did in 2026, but don't count on that.</p>
<p>Filing on time matters more now. If you file late, you must pay a surcharge to get onto the Active Taxpayers List. The Finance Act 2026 raised it for individuals from {pkr(1000)} to {pkr(25000)}. You can avoid it by giving FBR a written promise not to buy property for six months. People who aren't on the list pay double the normal tax on many payments.</p>

<h2>Common questions</h2>
<h3>Is tax worked out on basic pay or gross pay?</h3>
<p>On your taxable salary, which is nearly all of your gross pay: basic pay, house rent, utilities, bonus and most allowances. The tax-free part of a medical allowance is left out.</p>
<h3>I changed jobs in the middle of the year. What should I do?</h3>
<p>Give your new employer the salary and tax figures from the old one. If you don't, each employer treats you as if you had only that salary, too little tax is taken, and you owe the rest when you file.</p>
<h3>My employer took too much tax. Can I get it back?</h3>
<p>Yes. If the tax taken is more than the tax due for the year, claim the difference as a refund in your return. Ask your employer for the yearly salary and tax certificate first.</p>
""",
      "source": "Income Tax Ordinance 2001 as amended by the Finance Act 2026; KPMG Pakistan, “A Brief of Finance Act, 2026” (July 2026), for the salary rates and the late filers' surcharge. Pension and donation limits come from tax advisers' websites.",
    }


# ── 2. India: old and new regime ────────────────────────────────────────────
def india_regimes():
    sana = (india_new(1500000), india_old(1500000, 150000))
    vikram = (india_new(2400000), india_old(2400000, 825000))
    meera = (india_new(2000000), india_old(2000000, 375000))
    nps = india_new(2000000, 140000)
    assert (sana, vikram, meera, nps) == ((97500, 210600), (292500, 280800), (192400, 296400), 163280)
    be = {g: india_break_even(g) for g in (1400000, 1500000, 1600000, 1800000, 2000000, 2200000, 2400000)}
    assert be[1500000] == 544000 and be[1800000] == 642000 and be[2000000] == 709000   # same as the table on /tax-calculator
    return {
      "slug": "old-vs-new-tax-regime-india-2026-27",
      "title": "Old or New Tax Regime? India 2026-27 Guide | CalcHive",
      "h1": "Old or New Tax Regime: Which Costs You Less in 2026-27?",
      "desc": "A quick way to choose between India's old and new tax regimes for FY 2026-27, with three worked examples and the deductions you need at each salary.",
      "about": "Income tax regimes in India",
      "card": "A four-step test, three people with real numbers, and the deductions you need before the old regime is cheaper.",
      "body": f"""
<div class="seo-answer"><p><strong>In short:</strong> with a salary up to ₹12,75,000, choose the new regime, because the tax is zero. Above that, add up your old-regime deductions. At ₹15,00,000 the old regime costs less only if they come to more than about {inr(be[1500000])}. At ₹20,00,000 you need about {inr(be[2000000])}. Most people have less, so the new regime is cheaper for them.</p></div>
<p>India has two ways of working out income tax. The new regime has lower rates and few deductions. The old regime has higher rates and many deductions. You get the new one unless you ask for the old one. This guide is for salaried residents under 60 and covers income from 1 April 2026 to 31 March 2027.</p>

<h2>Choose in four steps</h2>
<ol>
<li><strong>Check your gross salary.</strong> If it is ₹12,75,000 or less, stop here. The new regime brings your tax to zero.</li>
<li><strong>Add up the deductions you will really use.</strong> Count your 80C savings, tax-free HRA, home loan interest, health insurance and your own NPS payments. Leave out the standard deduction.</li>
<li><strong>Compare the total with the table below.</strong> If yours is higher than the figure for your salary, the old regime is cheaper.</li>
<li><strong>Check the exact tax</strong> with the <a href="/tax-calculator">income tax calculator</a>, which shows both side by side.</li>
</ol>
{table(["Gross salary", "Tax in the new regime", "Deductions needed for the old regime"], [(inr(g), inr(india_new(g)), "More than about " + inr(d)) for g, d in be.items()])}
<p>From about ₹24,75,000 the figure stays at ₹8,00,000, until the surcharge starts on income above ₹50 lakh.</p>

<h2>What you keep and what you lose</h2>
{table(["Deduction", "New regime", "Old regime"], [
  ["Standard deduction", "₹75,000", "₹50,000"],
  ["80C: EPF, PPF, life insurance, home loan principal", "No", "Up to ₹1,50,000"],
  ["Health insurance (80D)", "No", "Yes, within limits"],
  ["House rent allowance (HRA)", "No", "Yes, part of it"],
  ["Interest on a home you live in", "No", "Up to ₹2,00,000"],
  ["Your own extra NPS payments", "No", "Up to ₹50,000"],
  ["Your employer's NPS payments", "Up to 14% of basic pay", "Up to 10% (private employers)"]])}
<p>Section numbers changed when the Income-tax Act 2025 replaced the old law on 1 April 2026. We use names like 80C because most people still know them.</p>

<h2>Three people, three answers</h2>
<h3>Sana: ₹15,00,000, with savings only</h3>
<p>Sana puts ₹1,50,000 into EPF and PPF and has no other deductions. Her tax is <strong>{inr(sana[0])}</strong> in the new regime and {inr(sana[1])} in the old one. The new regime saves her {inr(sana[1] - sana[0])}. She would need more than three times her deductions to change the answer.</p>
<h3>Meera: ₹20,00,000, with a home loan</h3>
<p>Meera claims ₹2,00,000 of home loan interest, ₹1,50,000 under 80C and ₹25,000 for health insurance: ₹3,75,000 in total. Many people with a home loan expect the old regime to win. It doesn't here. She pays <strong>{inr(meera[0])}</strong> in the new regime and {inr(meera[1])} in the old one, a difference of {inr(meera[1] - meera[0])}.</p>
<h3>Vikram: ₹24,00,000, with a high rent in Mumbai</h3>
<p>Vikram's basic pay is ₹12,00,000 a year. He gets ₹6,00,000 of HRA and pays ₹60,000 a month in rent. All of his HRA is tax-free: the rent of ₹7,20,000 minus 10% of basic pay is ₹6,00,000, and so is 50% of basic pay.</p>
{table(["Vikram", "New regime", "Old regime"], [
  ["Gross salary", inr(2400000), inr(2400000)], ["Standard deduction", inr(75000), inr(50000)], ["Tax-free HRA", "₹0", inr(600000)],
  ["80C savings", "₹0", inr(150000)], ["Health insurance", "₹0", inr(25000)], ["Own NPS", "₹0", inr(50000)],
  ["Taxable income", inr(2325000), inr(1525000)], ["Tax with 4% cess", inr(vikram[0]), inr(vikram[1])]])}
<p>The old regime saves Vikram {inr(vikram[0] - vikram[1])}. Even with ₹8,25,000 of deductions, the gap is small. If he moved to a cheaper flat, the new regime would win.</p>

<h2>Don't spend money just to save tax</h2>
<p>Buying a policy or locking money away for a deduction makes sense only if you want the product anyway. Someone who pays 30% tax plus cess saves ₹31,200 for every ₹1,00,000 deducted, but has still spent the ₹1,00,000. If you were going to choose the new regime, the deduction saves you nothing at all.</p>

<h2>One deduction worth asking for</h2>
<p>Your employer's payments into NPS count in the new regime, up to 14% of basic pay (including dearness allowance). Take Meera again, with basic pay of ₹10,00,000. If ₹1,40,000 of her ₹20,00,000 package went into NPS, her tax would fall from {inr(meera[0])} to {inr(nps)}. The catch is that most of that money is locked in until retirement.</p>

<h2>Telling your employer, and changing your mind</h2>
<ul>
<li>Your employer asks for your choice, usually in April, and takes monthly tax on that basis. If you say nothing, they use the new regime.</li>
<li>If you have a salary and no business income, you can choose again every year when you file your return, even if your employer used the other regime.</li>
<li>To use the old regime, file on time. Under the earlier law, a late return could only use the new regime, and tax advisers expect the same now. The due date for most salaried people is expected to be 31 July 2027.</li>
<li>If you have business or professional income, you can't switch back and forth freely. Ask an adviser before you choose the old regime.</li>
</ul>
<p>We couldn't open the Income Tax Department's own page about switching for 2026-27, so please check these points on the income tax portal before you file.</p>

<h2>Common questions</h2>
<h3>Does the ₹12 lakh limit mean everyone pays no tax up to ₹12 lakh?</h3>
<p>It covers income taxed at the normal rates, such as salary. Gains on shares have their own rates, and the rebate doesn't cancel that tax. For salaried people the ₹75,000 standard deduction lifts the limit to ₹12,75,000 of gross salary.</p>
<h3>Can a husband and wife choose different regimes?</h3>
<p>Yes. Each person files their own return and makes their own choice.</p>
<h3>Which regime is better if I am over 60?</h3>
<p>The old regime has a higher tax-free limit from age 60, which these figures don't include. The new regime is the same at every age, and with few deductions it is still usually cheaper.</p>
""",
      "source": "Income-tax Act 2025, Finance Act 2026 and Income-tax Rules 2026 (India) for rates, rebate and HRA. The points on switching and due dates come from tax advisers and news reports, not from the Income Tax Department.",
    }


# ── 3. CGPA to percentage ───────────────────────────────────────────────────
def cgpa():
    up = lambda v: f"{math.ceil(round(v * 100, 6)) / 100:.2f}"
    sem = [(7.2, 20), (7.8, 22), (8.1, 24), (8.6, 22)]
    points, credits = sum(g * c for g, c in sem), sum(c for _, c in sem)
    assert round(points, 1) == 699.2 and credits == 88 and f"{points / credits:.2f}" == "7.95"
    simple = sum(g for g, _ in sem) / 4
    rows = [(f"{p}%", up(p / 9.5), up(p / 10), up(p / 10 + 0.5), up(p / 10 + 0.75)) for p in (50, 55, 60, 65, 70, 75, 80)]
    assert rows[2] == ("60%", "6.32", "6.00", "6.50", "6.75")
    return {
      "slug": "how-to-convert-cgpa-to-percentage",
      "title": "How to Convert CGPA to Percentage in India | CalcHive",
      "h1": "How to Convert CGPA to Percentage, and the CGPA You Need for 60%",
      "desc": "Convert CGPA to percentage the right way for your university, work out CGPA from SGPA and credits, and see the CGPA you need for 60%, 70% or 75%.",
      "about": "CGPA to percentage conversion",
      "card": "Find your university's formula, get from SGPA to CGPA to percentage, and see the CGPA you need for each cut-off.",
      "body": f"""
<div class="seo-answer"><p><strong>In short:</strong> use the formula from your own board or university. CBSE uses CGPA × 9.5, so 8.0 is 76%. Many universities use × 10, so 8.0 is 80%. Some take off a fixed number first: at GTU 8.0 is 75%, and under VTU's 2015 to 2018 schemes it is 72.5%.</p></div>
<p>A job form asks for your percentage, but your marksheet shows a CGPA. The common advice is to multiply by 9.5. That is CBSE's rule for Class 10, and for many degrees it gives the wrong answer. This guide shows how to find the right formula and use it. To get the answer straight away, use the <a href="/cgpa-calculator">CGPA to percentage calculator</a>.</p>

<h2>Step 1: find your formula</h2>
<p>Look in these places, in this order:</p>
<ol>
<li>The back of your marksheet or transcript. Many universities print the rule there.</li>
<li>The academic regulations for the year you joined. The rule can be different for each batch.</li>
<li>Your college's exam office. Ask for the rule in writing, or for a conversion certificate.</li>
</ol>
<p>Some well-known rules are:</p>
{table(["Board or university", "Formula", "A CGPA of 8.0 is"], [
  ["CBSE Class 10 (2010 to 2017)", "CGPA × 9.5", "76%"], ["Delhi University, joined 2022-23 or later", "CGPA × 10", "80%"], ["Anna University", "CGPA × 10", "80%"],
  ["VTU, 2021 and 2022 schemes", "CGPA × 10", "80%"], ["GTU", "(CGPA − 0.5) × 10", "75%"], ["VTU, 2015 to 2018 schemes", "(CGPA − 0.75) × 10", "72.5%"], ["MAKAUT", "(DGPA − 0.75) × 10", "72.5%"]])}
<p>The gap between the highest and lowest answer is 7.5 points for the same grade. On a form with a 75% cut-off, that decides whether you qualify.</p>

<h2>Step 2: work out your CGPA from your semesters</h2>
<p>If your marksheets show only an SGPA for each semester, don't just take the average. Semesters with more credits count for more. Multiply each SGPA by its credits, add them up, and divide by the total credits.</p>
{table(["Semester", "SGPA", "Credits", "SGPA × credits"], [(i + 1, g, c, f"{g * c:.1f}") for i, (g, c) in enumerate(sem)] + [["Total", "", credits, f"{points:.1f}"]])}
<p>{points:.1f} ÷ {credits} = <strong>{points / credits:.2f}</strong>. A plain average of the four gives {simple:.3f}, which is a little lower. The gap grows when the credits are very different, for example in a final semester that is mostly a project. Our <a href="/gpa-calculator">GPA calculator</a> does this sum if you enter each semester as a row.</p>

<h2>Step 3: use the formula</h2>
<p>With a CGPA of 7.95:</p>
<ul>
<li><strong>× 10:</strong> 7.95 × 10 = 79.5%</li>
<li><strong>× 9.5:</strong> 7.95 × 9.5 = 75.53%</li>
<li><strong>GTU:</strong> (7.95 − 0.5) × 10 = 74.5%</li>
<li><strong>VTU 2015 to 2018, or MAKAUT:</strong> (7.95 − 0.75) × 10 = 72%</li>
</ul>
<p>Take the subtraction first, then multiply. Doing it the other way round (7.95 × 10 − 0.75) gives 78.75%, which is wrong.</p>

<h2>The CGPA you need for each cut-off</h2>
<p>Many employers ask for 60% throughout, and some courses ask for 70% or 75%. This table turns the formulas around. Each figure is the lowest CGPA, to two decimals, that reaches the percentage.</p>
{table(["You need", "× 9.5", "× 10", "GTU", "VTU 2015–2018, MAKAUT"], rows)}
<p>For 60%, a student under an old VTU scheme needs 6.75, while a student whose university uses × 10 needs 6.00.</p>

<h2>Mistakes that cause trouble later</h2>
<ul>
<li><strong>Using × 9.5 because a website said so.</strong> If an employer checks your degree and your university has another rule, your form is wrong.</li>
<li><strong>Rounding up to reach a cut-off.</strong> 59.8% isn't 60%. Ask the employer before you apply.</li>
<li><strong>Mixing up SGPA and CGPA.</strong> SGPA is for one semester. Forms nearly always want the CGPA.</li>
<li><strong>Converting when nobody asked.</strong> If the form accepts a CGPA, give it with the scale: “7.95 out of 10”.</li>
<li><strong>Using a current rule for an old result.</strong> Universities change their formulas. Mumbai University, for example, is reported to have stopped using one from 1 January 2026.</li>
</ul>

<h2>Applying abroad</h2>
<p>Don't change a 10-point CGPA to the American 4-point scale by dividing by 2.5. Universities and grade evaluation services use their own methods, often course by course. Send your official transcript and give your CGPA as it is, with the scale. If the university wants a 4-point figure, it will tell you how to get it.</p>

<h2>Common questions</h2>
<h3>Is 7.5 CGPA good?</h3>
<p>It is 71.25% with × 9.5 and 75% with × 10. Both are above the 60% that many employers ask for. Whether it is a distinction depends on your university.</p>
<h3>How do I turn a percentage into a CGPA?</h3>
<p>Do the steps backwards. For 72% with × 9.5, divide by 9.5 to get 7.58. At GTU, divide by 10 and add 0.5 to get 7.7.</p>
<h3>My university has no formula. What should I write?</h3>
<p>Ask the exam office for a letter. If they can't give one, write your CGPA with its scale and explain that your university doesn't publish a conversion. You can also work out the percentage from your actual marks, if your marksheets show them.</p>
""",
      "source": "Delhi University notification of 10 February 2023; VTU's published CGPA formula and 2022 regulations; GTU Notification 1/2012. The rules for CBSE, Anna University, MAKAUT, VTU's 2021 scheme and Mumbai come from secondary sources, so check them with your university.",
    }


# ── 4. SIP returns ──────────────────────────────────────────────────────────
def sip_returns():
    order = [28, 22, 18, -12, 9]
    a, b = sip_through(order, 10000), sip_through(order[::-1], 10000)
    growth = 1
    for y in order:
        growth *= 1 + y / 100
    cagr = (growth ** 0.2 - 1) * 100
    xa, xb = yearly_rate(10000, 60, a), yearly_rate(10000, 60, b)
    assert (round(a), round(b), round(cagr, 1), round(xa, 1), round(xb, 1)) == (715353, 924482, 12.1, 7.0, 17.3)
    plain12, true12 = sip(10000, 0.01, 120), sip(10000, 1.12 ** (1 / 12) - 1, 120)
    assert round(plain12) == 2323391
    v12, v11 = sip(10000, 0.01, 240), sip(10000, 11 / 1200, 240)
    fifty = [(yrs, inr(120000 * yrs), inr(180000 * yrs), f"{yearly_rate(10000, yrs * 12, 180000 * yrs):.1f}%") for yrs in (3, 5, 10, 15)]
    first, last = 10000 * 1.01 ** 120, 10000 * 1.01
    return {
      "slug": "how-sip-returns-work",
      "title": "How SIP Returns Work: XIRR, CAGR and Real Examples | CalcHive",
      "h1": "How SIP Returns Really Work",
      "desc": "Why a SIP at 12% doesn't double your money as fast as you expect, what XIRR means, and how good and bad years change your result. With worked examples.",
      "about": "Returns on a systematic investment plan (SIP)",
      "card": "What XIRR means, why a 50% gain can be good or poor, and how the order of good and bad years changes your result.",
      "body": f"""
<div class="seo-answer"><p><strong>In short:</strong> each SIP payment is invested for a different length of time, so you can't judge a SIP by its total gain. Use the XIRR, the yearly return that takes the date of each payment into account. {inr(10000)} a month at a steady 12% for 10 years turns {inr(1200000)} into about {inr(plain12)}. Real funds don't grow steadily, so your result will be different.</p></div>
<p>A SIP, or systematic investment plan, puts the same amount into a mutual fund every month. The idea is simple, but the numbers in fund apps confuse many people. This guide explains what they mean, with sums you can check. To try your own amounts, use the <a href="/sip-calculator">SIP calculator</a>.</p>

<h2>Why 12% for 10 years doesn't triple your money</h2>
<p>{inr(100000)} invested once at 12% a year grows to {inr(100000 * 1.12 ** 10)} in 10 years, more than three times the start. A SIP at the same 12% grows to only {plain12 / 1200000:.2f} times what you paid in. Nothing is wrong. Most of your money simply wasn't there for 10 years.</p>
<ul>
<li>Your first {inr(10000)} grows for 120 months and becomes {inr(first)}.</li>
<li>Your last {inr(10000)} grows for one month and becomes {inr(last)}.</li>
<li>On average, your money is invested for about 5 years, not 10.</li>
</ul>
<p>This is why SIPs look slow at first. In a 20-year SIP at 12%, the value after 10 years is {inr(plain12)}, and after 20 years it is {inr(v12)}. The second ten years add more than three times as much as the first.</p>

<h2>Total gain, CAGR and XIRR</h2>
<ul>
<li><strong>Total gain (absolute return)</strong> is the profit as a share of what you paid in. It ignores time, so it can't tell you if a SIP did well.</li>
<li><strong>CAGR</strong> is the steady yearly growth of one amount between two dates. It suits a lump sum, and it is what funds show for past performance. You can work it out with the <a href="/roi-calculator">ROI and CAGR calculator</a>.</li>
<li><strong>XIRR</strong> is the yearly return when money goes in on many dates. This is the right figure for a SIP.</li>
</ul>
<p>Look at how little a total gain tells you. All of these SIPs of {inr(10000)} a month have gained exactly 50%:</p>
{table(["Years", "Paid in", "Value", "Yearly return (XIRR)"], fifty)}
<p>After 3 years, a 50% gain is excellent. After 15 years, it is about what a bank deposit might have paid.</p>

<h2>The order of good and bad years matters</h2>
<p>Calculators assume the same return every year. Here are two made-up funds with the same five yearly returns in the opposite order.</p>
{table(["", "Fund A", "Fund B"], [
  ["Returns, year 1 to 5", "28%, 22%, 18%, −12%, 9%", "9%, −12%, 18%, 22%, 28%"],
  ["Lump sum of " + inr(100000), inr(100000 * growth), inr(100000 * growth)],
  ["Fund's CAGR", f"{cagr:.1f}%", f"{cagr:.1f}%"],
  ["SIP of " + inr(10000) + " a month, paid in", inr(600000), inr(600000)],
  ["SIP value after 5 years", inr(a), inr(b)],
  ["Your XIRR", f"{xa:.1f}%", f"{xb:.1f}%"]])}
<p>Someone who invested once gets the same amount from both. The SIP investor gets {inr(round(b) - round(a))} more from Fund B, because the bad year came early, when little money was invested, and the good years came when there was a lot.</p>
<p>Two lessons follow from this:</p>
<ul>
<li>Your own return can be far from the figure in the fund's advert, even if you never miss a payment.</li>
<li>A fall near the end hurts most. If you need the money on a fixed date, such as for school fees, start moving it into something safer a few years before.</li>
</ul>

<h2>Small costs add up</h2>
<p>A fund takes its yearly charge, the expense ratio, before it shows you a return. Suppose two funds hold the same shares and earn 12% before a 1% difference in charges. Over 20 years at {inr(10000)} a month, 12% gives {inr(v12)} and 11% gives {inr(v11)}. The extra 1% costs {inr(round(v12) - round(v11))}.</p>
<p>In India, “direct” plans have lower charges than “regular” plans of the same fund, because no commission is paid to a seller. The other side is that you choose and manage the fund yourself.</p>

<h2>Why two calculators give different answers</h2>
<p>There are two ways to turn 12% a year into a monthly rate:</p>
<ul>
<li><strong>Divide by 12</strong>, which gives 1% a month. This is the most common way, and the one our calculator uses. It gives {inr(plain12)} after 10 years.</li>
<li><strong>Use the exact monthly rate</strong> that adds up to 12% over a year, which is 0.949%. It gives {inr(true12)}.</li>
</ul>
<p>The first is {inr(plain12 - true12)} higher, because 1% a month is really 12.68% a year. Neither is a mistake, but use the same method when you compare plans. If you want the careful answer from our calculator, enter 11.4% instead of 12%.</p>

<h2>Find your own XIRR in a spreadsheet</h2>
<ol>
<li>In column A, put the date of each payment, and today's date in the last row.</li>
<li>In column B, put each payment as a minus number, such as −10000. In the last row, put today's value as a plus number.</li>
<li>If you have 24 payments and one value, type:</li>
</ol>
<pre><code>=XIRR(B1:B25, A1:A25)</code></pre>
<p>Show the answer as a percentage. This works in Excel and Google Sheets. For a SIP that is less than a year old, ignore the result, because a small change looks huge when it is turned into a yearly rate.</p>

<h2>Common questions</h2>
<h3>Is 12% a safe number to plan with?</h3>
<p>No. It is a guess that many adverts use. Plan with 8% or 10% as well, and check that you could live with the lower result.</p>
<h3>My SIP shows a loss after a year. Should I stop?</h3>
<p>A year is short for a fund that invests in shares, and losses over such a time are common. If you won't need the money for many years, the payments you make now buy more units at lower prices. If you will need it soon, a share fund was the wrong place for it.</p>
<h3>Does the day of the month matter?</h3>
<p>Very little over many years. Choose a day just after your salary arrives, so the payment never fails.</p>
""",
      "source": "Standard formulas for the future value of regular payments and the internal rate of return. Funds A and B are invented to show the effect. This guide explains the maths and isn't investment advice.",
    }


# ── 5. Paying a loan off early ──────────────────────────────────────────────
def prepay():
    P, rate, n, lump = 4000000, 8.5, 240, 500000
    pay = emi(P, rate, n)
    _, base, _ = repay(P, rate, pay)
    assert round(pay) == 34713 and round(base) == 4331103      # same as /mortgage-calculator
    when = []
    for y in (1, 3, 5, 10, 15):
        m, i, _ = repay(P, rate, pay, y * 12, lump)
        when.append((f"After {y} year" + ("s" if y > 1 else ""), lakh(base - i), time_text(n - m)))
    m5, i5, _ = repay(P, rate, pay, 60, lump)
    _, i5b, low = repay(P, rate, pay, 60, lump, keep_months=n)
    assert (round(base - i5), round(base - i5b), round(low)) == (1024793, 386266, 29789)
    nper = -math.log(1 - 3025087 * rate / 1200 / 34713) / math.log(1 + rate / 1200)
    assert math.ceil(nper) == m5 - 60 == 137
    extra = []
    for x in (2000, 5000, 10000):
        m, i, _ = repay(P, rate, pay, extra=x)
        extra.append((lakh(x), time_text(m), lakh(base - i)))
    def end_value(r, prepaid):
        """Value at month 240 of using the lump sum at month 60, everything saved or freed earning r% a year."""
        g = 1 + r / 1200
        if not prepaid:
            return lump * g ** 180
        owed, value = P, 0
        for k in range(1, n + 1):
            owed *= 1 + rate / 1200
            paid = min(owed, pay)
            owed -= paid
            value = value * g + (pay - paid)
            if k == 60:
                owed -= lump
        return value
    invest = [(f"{r}% a year", lakh(end_value(r, False)), lakh(end_value(r, True)), "Prepay" if r < rate else "About the same" if r == rate else "Invest") for r in (6, 8.5, 10)]
    assert abs(end_value(8.5, False) - end_value(8.5, True)) < 1
    return {
      "slug": "prepay-loan-how-much-you-save",
      "title": "Paying a Loan Off Early: How Much You Save | CalcHive",
      "h1": "Paying a Loan Off Early: How Much Do You Really Save?",
      "desc": "What a lump sum or a little extra each month saves on a home loan, whether to cut the EMI or the years, and when investing the money is better.",
      "about": "Loan prepayment",
      "card": "What a lump sum saves in year 1 or year 15, why cutting the years beats cutting the EMI, and when to invest instead.",
      "body": f"""
<div class="seo-answer"><p><strong>In short:</strong> paying extra saves the most when you do it early and ask the lender to shorten the loan. On a loan of {lakh(P)} at 8.5% for 20 years, paying {lakh(lump)} extra after 5 years saves {lakh(base - i5)} of interest and ends the loan {time_text(n - m5)} sooner. If you lower the EMI instead, you save only {lakh(base - i5b)}.</p></div>
<p>All the examples here use one home loan: {lakh(P)} at 8.5% a year for 20 years. The EMI is {lakh(pay)}, and the total interest is {lakh(base)}, which is more than the loan itself. The figures work in rupees or any other currency. They assume the rate stays the same and the lender charges no fee for paying early.</p>

<h2>The earlier, the better</h2>
<p>Here is what one extra payment of {lakh(lump)} does, depending on when you make it. The EMI stays the same.</p>
{table(["When you pay it", "Interest saved", "Loan ends sooner by"], when)}
<p>The same money saves about seven times as much after 1 year as after 15. Each amount you pay early stops costing you interest for all the years that are left. If you are waiting to “save up a bigger amount first”, it is usually better to pay what you can now.</p>

<h2>Shorten the loan or lower the EMI?</h2>
<p>After an extra payment, the lender can do one of two things. This is the {lakh(lump)} paid after 5 years:</p>
{table(["", "Shorten the loan", "Lower the EMI"], [["New EMI", lakh(pay) + " (no change)", lakh(low)], ["Time left after the payment", time_text(m5 - 60), "15 years (no change)"], ["Interest saved", lakh(base - i5), lakh(base - i5b)]])}
<p>Shortening saves {lakh(round(base - i5) - round(base - i5b))} more. A lower EMI is still the right choice if money is tight, or if your income may fall. Tell the lender which one you want, in writing, because some choose for you.</p>
<p>There is a middle way. Ask for the lower EMI, but keep paying the old amount if the lender allows it. You get the savings of the shorter loan, and you can go back to the smaller payment in a bad month.</p>

<h2>Small amounts every month work too</h2>
<p>You don't need a lump sum. This is the same loan with a little extra each month from the start:</p>
{table(["Extra per month", "Loan ends after", "Interest saved"], extra)}
<p>An extra 5,000 is about 14% on top of the EMI, and it removes more than five years. A simple habit is to raise your payment each time your salary goes up.</p>

<h2>Should you invest the money instead?</h2>
<p>Paying off a loan at 8.5% is like earning 8.5% with no risk. So the question is whether you can earn more than your loan rate, after tax. Suppose you have {lakh(lump)} after 5 years. You can prepay, and then invest the EMIs you no longer owe. Or you can invest the {lakh(lump)} now and keep the loan. This is what you would have at the end of year 20:</p>
{table(["Your investments earn, after tax", "If you invest", "If you prepay", "Better choice"], invest)}
<p>If you expect to earn less than the loan rate, prepay. If you expect more, investing may win, but only if the return really arrives. A loan's interest is certain, and a fund's return is not. Our guide to <a href="/blog/how-sip-returns-work">how SIP returns work</a> shows how much results can vary.</p>

<h2>Before you pay extra</h2>
<ol>
<li><strong>Clear costlier debt first.</strong> A credit card at 36% a year costs far more than a home loan at 8.5%. The <a href="/debt-calculator">debt payoff planner</a> shows the best order.</li>
<li><strong>Keep an emergency fund.</strong> Three to six months of expenses is a common guide. Money paid into a loan is hard to get back.</li>
<li><strong>Ask about fees.</strong> In India, lenders can't charge individuals for paying early on a floating-rate loan that isn't for business, if the loan was approved or renewed on or after 1 January 2026. Fixed-rate loans can have a fee. In Pakistan and other countries, check your agreement, because the charge depends on the bank.</li>
<li><strong>Check the tax.</strong> In India's old tax regime, home loan interest can lower your tax, so less interest also means a smaller deduction. In the new regime there is no such deduction for a home you live in.</li>
<li><strong>Get a new statement.</strong> After you pay, check that the amount owed fell by the full extra payment, and that it wasn't kept as an advance for future EMIs.</li>
</ol>

<h2>Work it out for your loan</h2>
<p>Excel and Google Sheets can tell you how many months are left after an extra payment:</p>
<pre><code>=NPER(8.5%/12, -34713, 3025087)</code></pre>
<p>Put in your own yearly rate, your EMI with a minus sign, and what you will owe after the extra payment. This example is our loan after 5 years, when 35,25,087 is owed and 5,00,000 is paid. The answer is about {nper:.1f}, so {m5 - 60} more payments, the last one very small.</p>
<p>To find your EMI and total interest first, use the <a href="/emi-calculator">EMI calculator</a> or the <a href="/mortgage-calculator">mortgage calculator</a>. For the formula itself, see <a href="/blog/emi-calculated-formula-worked-example">how EMI is calculated</a>.</p>

<h2>Common questions</h2>
<h3>Is it worth paying early near the end of the loan?</h3>
<p>It saves less, because by then most of each EMI is paying back the loan itself. In our example, {lakh(lump)} after 15 years saves {when[-1][1]}. That may still beat a savings account, but there is less reason to hurry.</p>
<h3>Is one big payment better than small ones?</h3>
<p>What matters is how early the money goes in. Small payments that start now can beat a big one years later.</p>
<h3>Does paying early hurt my credit score?</h3>
<p>Paying a loan off is a normal, positive event. The score may move a little for a short time when the account closes. Ask for a letter saying nothing is owed, and check that your credit report shows the loan as closed.</p>
""",
      "source": "Standard reducing-balance loan formula. India's fee rule: Reserve Bank of India (Pre-payment Charges on Loans) Directions, 2025. This guide explains the maths and isn't financial advice.",
    }


GUIDES = [pakistan_salary(), india_regimes(), cgpa(), sip_returns(), prepay()]

# Which calculator pages link to which guide.
FOR_CALCULATOR = {
  "pakistan-salary": ["pakistan-salary-tax-2026-27-explained"], "pakistan-income-tax": ["pakistan-salary-tax-2026-27-explained"],
  "tax": ["old-vs-new-tax-regime-india-2026-27"], "salary": ["old-vs-new-tax-regime-india-2026-27"],
  "cgpa": ["how-to-convert-cgpa-to-percentage"], "gpa": ["how-to-convert-cgpa-to-percentage"],
  "sip": ["how-sip-returns-work"], "compound": ["how-sip-returns-work"], "roi": ["how-sip-returns-work"],
  "emi": ["emi-calculated-formula-worked-example", "prepay-loan-how-much-you-save"], "mortgage": ["prepay-loan-how-much-you-save"], "debt": ["prepay-loan-how-much-you-save"],
}
