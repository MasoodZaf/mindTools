#!/usr/bin/env python3
"""
Deterministic Static Site + SEO/AEO Generator for CalcHive (thecalchive.com).
Generates index.html, 33 pre-rendered calculator pages, 4 legal/trust pages,
404.html, sitemap.xml, robots.txt, llms.txt, llms-full.txt, and _redirects.
"""
import hashlib
import html as html_lib
import json
import os
import re

from calchive_content import CONTENT
import calchive_guides
from site_common import (COMPANY, FONT_CACHE_HEADERS, FONT_HEAD, MAILTO, ORGANIZATION, ORG_ID,
                         PUBLISHER, copy_fonts, privacy_html, terms_end, terms_intro, write_ads_txt)

OUT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "CalcHive")
BASE_URL = "https://thecalchive.com"
TODAY = "2026-12-18"

def asset_url(name):
    """Address that changes with the file, so an update isn't hidden by an old cached copy."""
    with open(os.path.join(OUT_DIR, name), "rb") as f:
        return f"/{name}?v=" + hashlib.sha256(f.read()).hexdigest()[:10]
JS_URL, CSS_URL = asset_url("app.js"), asset_url("style.css")
APP_JS = open(os.path.join(OUT_DIR, "app.js"), encoding="utf-8").read()
FX_DATE = re.search(r"const FX_DATE = '(.+?)';", APP_JS).group(1)
FX = {c: float(r) for c, r in re.findall(r"([A-Z]{3}):([\d.]+)", re.search(r"const FX_RATES = \{(.*?)\};", APP_JS).group(1))}

THEME_BOOT = """<script>
(function(){var t='dark';try{t=JSON.parse(localStorage.getItem('ch-theme'))||'dark';}catch(e){}document.documentElement.setAttribute('data-theme',t==='light'?'light':'dark');})();
</script>"""

def share_btns(title, main_id, sub):
    return f"""<div class="share-actions">
  <button type="button" class="share-btn-sm" onclick="shareResult('{title}','{main_id}','{sub}')">Copy Result Summary</button>
  <button type="button" class="share-btn-sm" onclick="copyDeepLink()">Copy Shareable Link</button>
</div>"""

RELATED = {
  'bmi':['ideal','calorie','pace','macro'], 'emi':['mortgage','debt','compound','salary'],
  'age':['date','pregnancy','sleep'], 'calorie':['macro','pace','ideal','bmi'],
  'gpa':['cgpa','percent'], 'sip':['compound','roi','emi'], 'compound':['sip','roi','num2words'],
  'salary':['tax','emi','sip'], 'tax':['salary','sip','roi'],
  'pakistan-salary':['pakistan-income-tax','emi','percent'], 'pakistan-income-tax':['pakistan-salary','emi','percent'],
  'pregnancy':['date','age','water'], 'mortgage':['emi','debt','compound'],
  'macro':['calorie','ideal','water'], 'networth':['debt','compound','sip'],
  'water':['pace','bmi','sleep'], 'roi':['compound','sip','networth'],
  'date':['age','pregnancy','unit'], 'lucky':['zodiac','wyr','love'],
  'tip':['discount','percent','currency'], 'discount':['percent','tip','unit'],
  'percent':['discount','num2words','gpa'], 'currency':['unit','num2words','tip'],
  'cgpa':['gpa','percent'], 'wyr':['love','lucky','zodiac'], 'zodiac':['lucky','age','wyr'],
  'debt':['emi','networth','compound'], 'unit':['currency','pace'],
  'num2words':['percent','emi'], 'pace':['calorie','bmi','water'], 'ideal':['bmi','calorie','macro'], 'sleep':['water','calorie','age']
}

# Full definition of all 33 calculators with pre-rendered widget HTML, sidebar info, and rich AEO content
TOOLS = [
  {
    "id": "emi", "cat": "Finance", "slug": "emi-calculator",
    "h1": "EMI Calculator",
    "title": "EMI Calculator — Monthly Loan Payment & Interest | CalcHive",
    "meta_desc": "Calculate your monthly loan EMI, total interest payable, and principal-to-interest ratio instantly for home, car, or personal loans.",
    "sub": "Compute exact Equated Monthly Installments (EMI), total interest cost, and principal-vs-interest split.",
    "widget": f"""<div class="field-group"><label class="field-label" for="emi-p">Loan Principal Amount <span class="cur-sym">₹</span></label><input type="number" id="emi-p" value="500000" min="100" step="any"></div>
<div class="field-group"><label class="field-label" for="emi-r">Annual Interest Rate <span>% p.a.</span></label><input type="number" id="emi-r" value="8.5" min="0" max="60" step="0.1"></div>
<div class="field-group"><label class="field-label" for="emi-n">Loan Tenure <span>years</span></label><input type="number" id="emi-n" value="5" min="0.5" max="40" step="0.5"></div>
<button type="button" class="calc-btn" onclick="calcEMI()">Calculate EMI</button>
<div class="result-panel on" id="emi-res"><div class="rp-main" id="emi-main">₹10,258</div><div class="rp-sub">Monthly EMI payment</div>
<div style="margin-top:1rem;height:14px;border-radius:7px;overflow:hidden;display:flex"><div id="emi-p-bar" style="background:var(--accent3);height:100%;width:81%"></div><div id="emi-i-bar" style="background:var(--accent);height:100%;width:19%"></div></div>
<div style="display:flex;gap:1rem;margin-top:5px;font-size:11px"><span style="color:var(--accent3);font-weight:600">■ Principal</span><span style="color:var(--accent);font-weight:600">■ Total Interest</span></div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Loan Principal</div><div class="rp-item-v" id="emi-pr">₹5,00,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Total Interest</div><div class="rp-item-v" id="emi-int">₹1,15,496</div></div>
  <div class="rp-item"><div class="rp-item-l">Total Repayment</div><div class="rp-item-v" id="emi-tot">₹6,15,496</div></div>
  <div class="rp-item"><div class="rp-item-l">Interest Share</div><div class="rp-item-v" id="emi-pct">18.8%</div></div>
</div>{share_btns('Monthly EMI','emi-main','Loan EMI')}</div>""",
    "info": """<div class="cv-info-title">EMI Quick Guide</div>
<div class="info-block"><h4>Reducing-Balance Method</h4><p>Banks compute EMI on a monthly reducing principal balance. Early payments go mostly toward interest; later payments retire principal faster.</p></div>
<div class="info-block"><h4>28/36 Safe Debt Rule</h4><p>Financial planners recommend keeping housing EMI below 28% of gross monthly pay and all combined EMIs under 36%.</p></div>""",
    "definition": "An Equated Monthly Installment (EMI) is the fixed monthly payment a borrower pays a lender to amortize both principal and compound interest over a set loan tenure. Standard retail loans (home, auto, education, and personal loans) use the monthly reducing-balance amortization formula.",
    "formula": "EMI = P × r × (1 + r)^n / ((1 + r)^n − 1)",
    "example": "Worked example: On a ₹5,00,000 loan at 10% annual interest (r = 0.10 / 12 = 0.008333) for 5 years (n = 60 months), EMI = ₹10,624/month, total repayment = ₹6,37,411, and total interest = ₹1,37,411.",
    "table_title": "Sample Monthly EMI per 100,000 Borrowed Across Rates & Tenures",
    "table_headers": ["Interest Rate (p.a.)", "3 Years (36 mos)", "5 Years (60 mos)", "10 Years (120 mos)", "20 Years (240 mos)"],
    "table_rows": [
      ["7.5%", "3,111", "2,004", "1,187", "806"],
      ["8.5%", "3,157", "2,052", "1,240", "868"],
      ["10.0%", "3,227", "2,125", "1,322", "965"],
      ["12.0%", "3,321", "2,224", "1,435", "1,101"],
      ["15.0%", "3,467", "2,379", "1,613", "1,317"]
    ],
    "faqs": [
      ("How is monthly rate r calculated in the EMI formula?", "Divide the annual nominal interest rate by 12 and by 100. For example, 9% p.a. equals r = 9 / 12 / 100 = 0.0075 per month."),
      ("Does making part-prepayments reduce EMI or tenure?", "Most banks reduce the remaining loan tenure by default while keeping EMI constant, which saves significantly more total interest than lowering the monthly EMI."),
      ("What is the difference between flat-rate interest and reducing-balance EMI?", "A flat rate charges interest on the original principal for the entire tenure (making a 10% flat rate roughly equivalent to a 17.9%–18.5% reducing-balance APR). Our EMI calculator uses true monthly reducing-balance math."),
      ("What happens if the interest rate is 0% (no-cost EMI)?", "At 0% interest, EMI is simply Principal divided by Total Months (P / n), though lenders may still charge a one-time processing fee.")
    ],
    "source": "Standard Actuarial Reducing-Balance Amortization Formula"
  },
  {
    "id": "salary", "cat": "Finance", "slug": "salary-calculator",
    "h1": "Salary Calculator (India FY 2026-27)",
    "title": "Salary Calculator India FY 2026-27 — In-Hand Pay | CalcHive",
    "meta_desc": "Calculate monthly take-home salary in India for FY 2026-27 after New or Old Regime income tax, ₹75,000 standard deduction, and EPF.",
    "sub": "Estimate monthly in-hand take-home pay from annual gross salary under India's FY 2026-27 tax slabs and EPF rules.",
    "widget": f"""<div class="field-group"><label class="field-label" for="sal-gross">Annual Gross Salary (not CTC) <span>₹</span></label><input type="number" id="sal-gross" value="1200000" min="100000" step="10000"></div>
<div class="field-group"><div class="field-label">Income Tax Regime (FY 2026-27)</div><div class="toggle-group"><button type="button" class="tg-btn on" id="sal-new" onclick="setSalRegime('new')">New Regime (Default)</button><button type="button" class="tg-btn" id="sal-old" onclick="setSalRegime('old')">Old Regime</button></div></div>
<div class="field-group" id="sal-ded-wrap" style="display:none"><label class="field-label" for="sal-ded">Old Regime Deductions (80C + HRA + 80D) <span>₹</span></label><input type="number" id="sal-ded" value="150000" min="0" step="5000"></div>
<div class="field-group"><label class="field-label" for="sal-pf">Employee EPF % of Basic (Basic = 50% Gross) <span>%</span></label><input type="number" id="sal-pf" value="12" min="0" max="24" step="0.5"></div>
<button type="button" class="calc-btn" onclick="calcSalary()">Calculate In-Hand Salary</button>
<div class="result-panel on" id="sal-res"><div class="rp-main" id="sal-main">₹94,000</div><div class="rp-sub">Estimated monthly take-home pay</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Annual Take-Home</div><div class="rp-item-v" id="sal-ann">₹11,28,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Annual Income Tax + Cess</div><div class="rp-item-v" id="sal-tax">₹0</div></div>
  <div class="rp-item"><div class="rp-item-l">Annual Employee EPF</div><div class="rp-item-v" id="sal-pfd">₹72,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Effective Tax Rate</div><div class="rp-item-v" id="sal-rate">0.0%</div></div>
</div>{share_btns('Monthly Take-Home','sal-main','India FY26-27')}</div>""",
    "info": """<div class="cv-info-title">FY 2026-27 Highlights</div>
<div class="info-block"><h4>Zero Tax up to ₹12.75 Lakh</h4><p>In FY 2026-27, salaried employees get a ₹75,000 standard deduction plus a full tax rebate up to ₹12,00,000 taxable income.</p></div>
<div class="info-block"><h4>EPF Deduction</h4><p>Employee Provident Fund is typically 12% of Basic Salary (modeled here as 50% of Gross).</p></div>""",
    "definition": "Monthly take-home (in-hand) salary in India equals annual gross salary minus annual income tax (including 4% Health & Education Cess) and mandatory employee Provident Fund (EPF) contributions, divided by 12 months.",
    "formula": "Monthly In-Hand = (Annual Gross − Income Tax − Employee EPF) ÷ 12",
    "example": "Worked example: At ₹12,00,000 gross salary in FY 2026-27 under the New Regime, taxable income after the ₹75,000 standard deduction is ₹11,25,000 (≤ ₹12L), so Income Tax is ₹0. With 12% EPF on ₹6,00,000 basic (₹72,000/yr), monthly in-hand pay is ₹94,000.",
    "table_title": "FY 2026-27 Monthly In-Hand Salary Benchmarks (New Regime, 12% EPF)",
    "table_headers": ["Annual Gross Salary", "Taxable Income", "Annual Tax (incl. Cess)", "Annual EPF", "Monthly In-Hand"],
    "table_rows": [
      ["₹8,00,000", "₹7,25,000", "₹0", "₹48,000", "₹62,667"],
      ["₹12,00,000", "₹11,25,000", "₹0", "₹72,000", "₹94,000"],
      ["₹12,75,000", "₹12,00,000", "₹0", "₹76,500", "₹99,875"],
      ["₹16,00,000", "₹15,25,000", "₹1,13,100", "₹96,000", "₹1,15,908"],
      ["₹24,00,000", "₹23,25,000", "₹2,92,500", "₹1,44,000", "₹1,63,625"],
      ["₹60,00,000", "₹59,25,000", "₹15,52,980", "₹3,60,000", "₹3,40,585"]
    ],
    "faqs": [
      ("Why is income tax zero up to ₹12.75 lakh for salaried employees in FY 2026-27?", "The ₹75,000 standard deduction lowers ₹12,75,000 gross salary to ₹12,00,000 net taxable income, which qualifies for the tax rebate of up to ₹60,000."),
      ("Does this calculator apply marginal relief just above ₹12,75,000?", "Yes. If taxable income slightly exceeds ₹12,00,000, marginal relief caps the tax at the income excess above ₹12,00,000 before 4% cess."),
      ("Is Employer PF part of CTC?", "Many companies include both Employer PF (12% of basic) and gratuity inside headline CTC. Enter your Gross Salary (CTC minus employer PF/gratuity) for exact payslip matching."),
      ("Is Professional Tax included?", "State-level Professional Tax (typically ₹200/month or ₹2,400–₹2,500/year in states like Maharashtra, Karnataka, and West Bengal) is deducted separately on payslips.")
    ],
    "source": "Income-tax Act 2025 and Finance Act 2026 (India), and EPFO rules"
  },
  {
    "id": "tax", "cat": "Finance", "slug": "tax-calculator",
    "h1": "Income Tax Calculator (FY 2026-27)",
    "title": "Income Tax Calculator FY 2026-27 — Old vs New | CalcHive",
    "meta_desc": "Compare India Old vs New Income Tax Regime for FY 2026-27 with the ₹12 lakh rebate, surcharge, marginal relief, and 80C and HRA deductions.",
    "sub": "Side-by-side tax comparison between India's New Tax Regime and Old Tax Regime.",
    "widget": f"""<div class="field-group"><label class="field-label" for="itx-inc">Annual Gross Salary / Income <span>₹</span></label><input type="number" id="itx-inc" value="1500000" min="100000" step="10000"></div>
<div class="field-group"><label class="field-label" for="itx-80c">Section 80C Investments (Old Regime, max ₹1.5L) <span>₹</span></label><input type="number" id="itx-80c" value="150000" min="0" max="150000" step="5000"></div>
<div class="field-group"><label class="field-label" for="itx-hra">HRA / Home Loan 24(b) Exemption (Old Regime) <span>₹</span></label><input type="number" id="itx-hra" value="200000" min="0" step="10000"></div>
<div class="field-group"><label class="field-label" for="itx-oth">80D Health Insurance & NPS 80CCD(1B) <span>₹</span></label><input type="number" id="itx-oth" value="50000" min="0" step="5000"></div>
<button type="button" class="calc-btn" onclick="calcTax()">Compare Tax Regimes</button>
<div class="result-panel on" id="itx-res"><div class="rp-main" id="itx-main">New Regime wins</div><div class="rp-sub" id="itx-winner">New Regime saves you ₹35,100 in FY 2026-27</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">New Regime Tax</div><div class="rp-item-v" id="itx-new">₹97,500</div></div>
  <div class="rp-item"><div class="rp-item-l">Old Regime Tax</div><div class="rp-item-v" id="itx-old">₹1,32,600</div></div>
  <div class="rp-item"><div class="rp-item-l">Annual Tax Saved</div><div class="rp-item-v" id="itx-save">₹35,100</div></div>
  <div class="rp-item"><div class="rp-item-l">Recommended</div><div class="rp-item-v" id="itx-best">New Regime</div></div>
</div>{share_btns('Tax Regime Verdict','itx-winner','FY 2026-27')}</div>""",
    "info": """<div class="cv-info-title">FY 2026-27 Slab Structure</div>
<div class="info-block"><h4>New Regime Slabs</h4><ul><li>₹0 – ₹4L: Nil</li><li>₹4L – ₹8L: 5%</li><li>₹8L – ₹12L: 10%</li><li>₹12L – ₹16L: 15%</li><li>₹16L – ₹20L: 20%</li><li>₹20L – ₹24L: 25%</li><li>Above ₹24L: 30%</li></ul></div>
<div class="info-block"><h4>Standard Deduction</h4><p>₹75,000 in New Regime vs ₹50,000 in Old Regime, plus 4% cess on final tax.</p></div>
<div class="info-block"><h4>Who It Covers</h4><p>Residents under 60 with salary income. In the Old Regime, people aged 60 and over have a higher tax-free limit, which is not included here.</p></div>""",
    "definition": "India's personal income tax system offers taxpayers a choice between the default New Tax Regime (lower slab rates in ₹4,00,000 increments with ₹75,000 standard deduction and zero tax up to ₹12,00,000 taxable income) and the Old Tax Regime (higher rates but allowing Chapter VI-A deductions like 80C, 80D, and HRA).",
    "formula": "Total Tax Payable = (Slab Tax − Rebate + Surcharge) × 1.04",
    "example": "Worked example: On ₹16,00,000 salaried income in the New Regime, taxable income is ₹15,25,000. Slab tax = ₹0 (0–4L) + ₹20,000 (4–8L) + ₹40,000 (8–12L) + ₹48,750 (15% on ₹3.25L) = ₹1,08,750; adding 4% cess gives ₹1,13,100.",
    "table_title": "New Regime vs Old Regime Slab Comparison (FY 2026-27)",
    "table_headers": ["Taxable Income Band", "New Regime Rate (FY 26-27)", "Old Regime Rate (<60 yrs)"],
    "table_rows": [
      ["Up to ₹2,50,000", "Nil", "Nil"],
      ["₹2,50,001 – ₹4,00,000", "Nil", "5%"],
      ["₹4,00,001 – ₹5,00,000", "5% (nil after rebate up to ₹12L)", "5% (nil after rebate up to ₹5L)"],
      ["₹5,00,001 – ₹8,00,000", "5% (nil after rebate up to ₹12L)", "20%"],
      ["₹8,00,001 – ₹10,00,000", "10% (nil after rebate up to ₹12L)", "20%"],
      ["₹10,00,001 – ₹12,00,000", "10% (nil after rebate up to ₹12L)", "30%"],
      ["₹12,00,001 – ₹16,00,000", "15%", "30%"],
      ["₹16,00,001 – ₹20,00,000", "20%", "30%"],
      ["₹20,00,001 – ₹24,00,000", "25%", "30%"],
      ["Above ₹24,00,000", "30%, plus surcharge above ₹50 lakh", "30%, plus surcharge above ₹50 lakh"]
    ],
    "faqs": [
      ("How much deduction do I need for the Old Regime to beat the New Regime in FY 2026-27?", "For gross incomes above ₹24.75 lakh, you generally need more than ₹8,00,000 in combined exemptions (HRA + 80C + 80D + Home Loan interest) for the Old Regime to beat the New Regime."),
      ("Does the rebate cover capital gains?", "Not in the New Regime. The rebate only cancels tax worked out with the normal slabs. Tax at special rates, such as on gains from shares, still has to be paid."),
      ("What is the surcharge on income above ₹50 lakh?", "An extra charge on the tax itself: 10% when taxable income is above ₹50 lakh, 15% above ₹1 crore and 25% above ₹2 crore. In the Old Regime it rises to 37% above ₹5 crore. This calculator includes it, with marginal relief, so going slightly over a limit never costs more than the extra income."),
      ("Did the tax rates change for FY 2026-27?", "No. The slabs, rebate and surcharge are the same as in FY 2025-26, so you can use this calculator for either year. What changed is the law itself: the Income-tax Act 2025 replaced the 1961 Act on 1 April 2026, so many section numbers are new. We still say 80C and 80D because most people know those names."),
      ("Can salaried employees switch between Old and New Regime every year?", "Yes. Salaried individuals without business/professional income can choose the more beneficial regime every year when filing their return."),
      ("Are employer NPS contributions allowed in the New Regime?", "Yes. Employer contributions up to 14% of Basic + DA are deductible even under the New Tax Regime.")
    ],
    "source": "Income-tax Act 2025 and Finance Act 2026, Income Tax Department of India"
  },
  {
    "id": "pakistan-salary", "cat": "Finance", "slug": "pakistan-salary-calculator",
    "h1": "Pakistan Salary Calculator 2026-27",
    "title": "Salary Calculator Pakistan 2026-27 — Take-Home | CalcHive",
    "meta_desc": "Work out your monthly take-home salary in Pakistan for 2026-27 after FBR income tax and EOBI, and see how much less tax you pay than last year.",
    "sub": "Find your monthly take-home pay in Pakistan after income tax and EOBI, using the slabs in force from 1 July 2026 to 30 June 2027.",
    "widget": f"""<div class="field-group"><label class="field-label" for="pks-gross">Gross Monthly Salary <span>Rs</span></label><input type="number" id="pks-gross" value="200000" min="0" step="any"></div>
<div class="field-group"><label class="field-label" for="pks-med">Tax-Free Medical Allowance per Month (0 if unsure) <span>Rs</span></label><input type="number" id="pks-med" value="0" min="0" step="any"></div>
<div class="field-group"><label class="field-label" for="pks-eobi">EOBI per Month (0 if not deducted) <span>Rs</span></label><input type="number" id="pks-eobi" value="407" min="0" step="any"></div>
<div class="field-group"><label class="field-label" for="pks-other">Provident Fund and Other Deductions per Month <span>Rs</span></label><input type="number" id="pks-other" value="0" min="0" step="any"></div>
<button type="button" class="calc-btn" onclick="calcPkSalary()">Calculate Take-Home Pay</button>
<div class="result-panel on" id="pks-res"><div class="rp-main" id="pks-main">Rs 186,593</div><div class="rp-sub">Estimated monthly take-home pay</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Income Tax per Month</div><div class="rp-item-v" id="pks-tax">Rs 13,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Monthly Tax vs Last Year</div><div class="rp-item-v" id="pks-diff">Rs 500 less</div></div>
  <div class="rp-item"><div class="rp-item-l">Income Tax per Year</div><div class="rp-item-v" id="pks-year">Rs 156,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Taxable Salary per Year</div><div class="rp-item-v" id="pks-taxable">Rs 2,400,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Take-Home per Year</div><div class="rp-item-v" id="pks-home">Rs 2,239,116</div></div>
  <div class="rp-item"><div class="rp-item-l">Tax as Share of Salary</div><div class="rp-item-v" id="pks-rate">6.5%</div></div>
</div>{share_btns('Monthly Take-Home','pks-main','Pakistan 2026-27')}</div>""",
    "info": """<div class="cv-info-title">What Changed in 2026-27</div>
<div class="info-block"><h4>Lower Tax Above Rs 183,333 a Month</h4><p>The Finance Act 2026 cut the rates on yearly salary above Rs 2,200,000. Below that, salary tax is the same as last year.</p></div>
<div class="info-block"><h4>No Surcharge on Salary</h4><p>The 9% surcharge on salaries above Rs 10 million a year has ended.</p></div>
<div class="info-block"><h4>EOBI</h4><p>Your share is 1% of the minimum wage, not of your salary: Rs 407 a month on the Rs 40,700 wage. Change it if your payslip shows another figure.</p></div>""",
    "definition": "Monthly take-home salary in Pakistan is your gross monthly salary minus income tax, EOBI and any provident fund or other deductions. Your employer works out the tax on your yearly taxable salary with the FBR slabs and deducts it from each month's pay.",
    "formula": "Monthly Take-Home = Gross Salary − (Yearly Income Tax ÷ 12) − EOBI − Other Deductions",
    "example": "Worked example: A salary of Rs 200,000 a month is Rs 2,400,000 a year. Tax is Rs 116,000 plus 20% of the Rs 200,000 above Rs 2,200,000, which is Rs 156,000 a year or Rs 13,000 a month. After Rs 407 EOBI, take-home pay is Rs 186,593 a month.",
    "table_title": "Take-Home Salary in Pakistan, 2026-27 (after income tax, before EOBI)",
    "table_headers": ["Gross Monthly Salary", "Tax per Year", "Tax per Month", "Monthly Pay After Tax", "Monthly Tax Last Year"],
    "table_rows": [
      ["Rs 50,000", "Rs 0", "Rs 0", "Rs 50,000", "Rs 0"],
      ["Rs 75,000", "Rs 3,000", "Rs 250", "Rs 74,750", "Rs 250"],
      ["Rs 100,000", "Rs 6,000", "Rs 500", "Rs 99,500", "Rs 500"],
      ["Rs 150,000", "Rs 72,000", "Rs 6,000", "Rs 144,000", "Rs 6,000"],
      ["Rs 200,000", "Rs 156,000", "Rs 13,000", "Rs 187,000", "Rs 13,500"],
      ["Rs 250,000", "Rs 276,000", "Rs 23,000", "Rs 227,000", "Rs 25,000"],
      ["Rs 300,000", "Rs 416,000", "Rs 34,667", "Rs 265,333", "Rs 38,833"],
      ["Rs 400,000", "Rs 744,000", "Rs 62,000", "Rs 338,000", "Rs 71,750"],
      ["Rs 500,000", "Rs 1,104,000", "Rs 92,000", "Rs 408,000", "Rs 106,750"],
      ["Rs 750,000", "Rs 2,124,000", "Rs 177,000", "Rs 573,000", "Rs 194,250"]
    ],
    "faqs": [
      ("How much salary is tax-free in Pakistan in 2026-27?", "Taxable salary up to Rs 600,000 a year, or Rs 50,000 a month, is tax-free. Up to Rs 1,200,000 a year, the tax is only 1% of the amount above Rs 600,000."),
      ("How much tax do I pay on a salary of Rs 100,000 a month in Pakistan?", "Rs 500 a month. Rs 100,000 a month is Rs 1,200,000 a year, and the tax is 1% of the Rs 600,000 above the tax-free limit: Rs 6,000 a year."),
      ("Is medical allowance taxable in Pakistan?", "A medical allowance is tax-free up to 10% of basic salary, as long as your job doesn't also give you free treatment or pay back your medical bills. Anything above that is taxed as salary. For example, with basic pay of Rs 100,000 and a medical allowance of Rs 15,000, only Rs 10,000 is tax-free. Enter just the tax-free part in the calculator, and ask your payroll office if you are not sure."),
      ("Does a provident fund contribution reduce my income tax?", "Your own provident fund contribution comes out of your pay but does not lower your taxable salary, so this calculator takes it off after tax."),
      ("How much is the EOBI deduction from salary?", "The employee's share is 1% of the minimum wage: Rs 407 a month on the Rs 40,700 wage that applies from 1 July 2026. The employer pays 5%. EOBI doesn't rise with your salary, and not every job is covered, so check your payslip."),
      ("Do teachers still get the 25% tax rebate?", "No. The 25% reduction for full-time teachers and researchers ended after tax year 2025, so it is not applied here.")
    ],
    "source": "Income Tax Ordinance 2001, as amended by the Finance Act 2026 (First Schedule, Part I, Division I; section 4AB; Second Schedule, clause 139)"
  },
  {
    "id": "pakistan-income-tax", "cat": "Finance", "slug": "pakistan-income-tax-calculator",
    "h1": "Pakistan Income Tax Calculator 2026-27",
    "title": "Income Tax Calculator Pakistan 2026-27 | CalcHive",
    "meta_desc": "Calculate income tax in Pakistan for 2026-27 (tax year 2027) on salary or business income, with the FBR tax slabs, surcharge and change from last year.",
    "sub": "Work out your income tax for tax year 2027 (1 July 2026 to 30 June 2027). Choose Salary if it makes up more than 75% of your taxable income, or Business if not.",
    "widget": f"""<div class="field-group"><label class="field-label" for="pkt-inc">Taxable Income for the Year <span>Rs</span></label><input type="number" id="pkt-inc" value="2400000" min="0" step="any"></div>
<div class="field-group"><label class="field-label" for="pkt-type">Type of Income</label><select id="pkt-type" onchange="calcPkTax()"><option value="salaried">Salary</option><option value="business">Business</option></select></div>
<button type="button" class="calc-btn" onclick="calcPkTax()">Calculate Income Tax</button>
<div class="result-panel on" id="pkt-res"><div class="rp-main" id="pkt-main">Rs 156,000</div><div class="rp-sub">Income tax for 2026-27</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Tax per Month</div><div class="rp-item-v" id="pkt-mon">Rs 13,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Compared With Last Year</div><div class="rp-item-v" id="pkt-diff">Rs 6,000 less</div></div>
  <div class="rp-item"><div class="rp-item-l">Tax as Share of Income</div><div class="rp-item-v" id="pkt-rate">6.5%</div></div>
  <div class="rp-item"><div class="rp-item-l">Highest Slab Rate</div><div class="rp-item-v" id="pkt-top">20%</div></div>
  <div class="rp-item"><div class="rp-item-l">Surcharge Included</div><div class="rp-item-v" id="pkt-sur">Rs 0</div></div>
  <div class="rp-item"><div class="rp-item-l">Income After Tax</div><div class="rp-item-v" id="pkt-left">Rs 2,244,000</div></div>
</div>{share_btns('Income Tax','pkt-main','Pakistan 2026-27')}</div>""",
    "info": """<div class="cv-info-title">Business Tax Slabs 2026-27</div>
<div class="info-block"><h4>Business and Other Income</h4><ul><li>Up to Rs 600,000: no tax</li><li>Rs 600,001 to 1,200,000: 15%</li><li>Rs 1,200,001 to 1,600,000: 20%</li><li>Rs 1,600,001 to 3,200,000: 30%</li><li>Rs 3,200,001 to 5,600,000: 40%</li><li>Above Rs 5,600,000: 45%</li></ul></div>
<div class="info-block"><h4>Surcharge</h4><p>Business income above Rs 10 million a year pays a surcharge of 10% of the tax. Salary pays none.</p></div>
<div class="info-block"><h4>Not Included</h4><p>Income under its own rules, such as bank profit, dividends, property gains, pensions and export earnings. Tax credits aren’t applied either.</p></div>""",
    "definition": "Income tax in Pakistan is charged in slabs, and each rate applies only to the part of your income inside its slab. Salaried people, whose salary is more than 75% of their taxable income, pay 1% to 35% in 2026-27. Business owners and others pay 15% to 45%. The first Rs 600,000 is tax-free for both.",
    "formula": "Income Tax = Fixed Tax for Your Slab + Slab Rate × (Taxable Income − Start of Slab)",
    "example": "Worked example: On a taxable salary of Rs 3,600,000, tax is Rs 316,000 plus 25% of the Rs 400,000 above Rs 3,200,000, which is Rs 416,000. On the same amount of business income it is Rs 650,000 plus 40% of Rs 400,000, which is Rs 810,000.",
    "table_title": "Salary Tax Slabs in Pakistan, 2026-27 Compared With 2025-26",
    "table_headers": ["Taxable Salary per Year", "Tax in 2026-27", "Tax in 2025-26"],
    "table_rows": [
      ["Up to Rs 600,000", "No tax", "No tax"],
      ["Rs 600,001 – 1,200,000", "1% of the amount above Rs 600,000", "Same"],
      ["Rs 1,200,001 – 2,200,000", "Rs 6,000 + 11% above Rs 1,200,000", "Same"],
      ["Rs 2,200,001 – 3,200,000", "Rs 116,000 + 20% above Rs 2,200,000", "Rs 116,000 + 23% above Rs 2,200,000"],
      ["Rs 3,200,001 – 4,100,000", "Rs 316,000 + 25% above Rs 3,200,000", "Rs 346,000 + 30% above Rs 3,200,000"],
      ["Rs 4,100,001 – 5,600,000", "Rs 541,000 + 29% above Rs 4,100,000", "Rs 616,000 + 35% above Rs 4,100,000"],
      ["Rs 5,600,001 – 7,000,000", "Rs 976,000 + 32% above Rs 5,600,000", "Rs 616,000 + 35% above Rs 4,100,000"],
      ["Above Rs 7,000,000", "Rs 1,424,000 + 35% above Rs 7,000,000", "Rs 616,000 + 35% above Rs 4,100,000, plus 9% surcharge above Rs 10 million"]
    ],
    "faqs": [
      ("What are the income tax slabs for salaried people in Pakistan for 2026-27?", "No tax up to Rs 600,000, then 1% up to Rs 1,200,000, 11% up to Rs 2,200,000, 20% up to Rs 3,200,000, 25% up to Rs 4,100,000, 29% up to Rs 5,600,000, 32% up to Rs 7,000,000 and 35% above that. Each rate applies only to the income inside its slab."),
      ("Who counts as salaried for income tax in Pakistan?", "You are taxed at the salaried rates when your salary is more than 75% of your taxable income for the year. Otherwise the business rates apply to all of your normal income, including the salary."),
      ("Did income tax rates change for business owners in 2026-27?", "No. The Finance Act 2026 left the slabs for business individuals and partnerships (associations of persons) as they were. They still run from 15% to 45%, with a 10% surcharge on the tax when taxable income is above Rs 10 million."),
      ("Which dates does tax year 2027 cover?", "Tax year 2027 runs from 1 July 2026 to 30 June 2027. It is also written as 2026-27."),
      ("Does this work for freelancers?", "Use the business option for local freelance income. Foreign earnings that arrive through a bank can fall under the separate export tax in section 154A, which this calculator does not cover.")
    ],
    "source": "Income Tax Ordinance 2001, as amended by the Finance Act 2026 (First Schedule, Part I, Division I; section 4AB)"
  },
  {
    "id": "sip", "cat": "Finance", "slug": "sip-calculator",
    "h1": "SIP Calculator",
    "title": "SIP Calculator — Mutual Fund SIP Returns | CalcHive",
    "meta_desc": "Calculate mutual fund SIP maturity value, total capital invested, and compounded wealth gain over 5 to 40 years.",
    "sub": "Project future mutual fund corpus from monthly Systematic Investment Plan (SIP) contributions.",
    "widget": f"""<div class="field-group"><label class="field-label" for="sip-a">Monthly SIP Investment <span class="cur-sym">₹</span></label><input type="number" id="sip-a" value="10000" min="1" step="any"></div>
<div class="field-group"><label class="field-label" for="sip-r">Expected Annual Return (CAGR) <span>%</span></label><input type="number" id="sip-r" value="12" min="1" max="35" step="0.5"></div>
<div class="field-group"><label class="field-label" for="sip-t">Investment Horizon <span>years</span></label><input type="number" id="sip-t" value="10" min="1" max="45" step="1"></div>
<button type="button" class="calc-btn" onclick="calcSIP()">Calculate SIP Corpus</button>
<div class="result-panel on" id="sip-res"><div class="rp-main" id="sip-main">₹23,23,391</div><div class="rp-sub">Estimated maturity corpus</div>
<div style="margin-top:1rem;height:14px;border-radius:7px;overflow:hidden;display:flex"><div id="sip-inv-bar" style="background:var(--accent3);height:100%;width:52%"></div><div id="sip-ret-bar" style="background:var(--accent2);height:100%;width:48%"></div></div>
<div style="display:flex;gap:1rem;margin-top:5px;font-size:11px"><span style="color:var(--accent3);font-weight:600">■ Invested <span id="sip-iv">₹12,00,000</span></span><span style="color:var(--accent2);font-weight:600">■ Est. Returns <span id="sip-rv">₹11,23,391</span></span></div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Total Invested</div><div class="rp-item-v" id="sip-inv">₹12,00,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Wealth Multiplier</div><div class="rp-item-v" id="sip-ratio">1.94×</div></div>
</div>{share_btns('SIP Corpus','sip-main','SIP Calculator')}</div>""",
    "info": """<div class="cv-info-title">How SIP Works</div>
<div class="info-block"><h4>Annuity-Due Compounding</h4><p>Each monthly installment is invested at the start of the period and compounds monthly for the remaining months.</p></div>
<div class="info-block"><h4>Rupee Cost Averaging</h4><p>Fixed monthly contributions automatically buy more units during market dips and fewer at peaks.</p></div>""",
    "definition": "A Systematic Investment Plan (SIP) invests a fixed sum at monthly intervals into a mutual fund or index ETF. Mathematically, SIP maturity value follows the future value of an annuity-due formula where each monthly contribution compounds independently.",
    "formula": "FV = P × [((1 + r)^n − 1) / r] × (1 + r)",
    "example": "Worked example: Investing P = ₹10,000/month at 12% p.a. (r = 0.01/month) for 10 years (n = 120 months) invests ₹12,00,000 total and grows to ₹23,23,391 (₹11,23,391 gain).",
    "table_title": "₹10,000 Monthly SIP Growth Matrix Across Horizons & Return Rates",
    "table_headers": ["Horizon", "Total Invested", "At 10% p.a.", "At 12% p.a.", "At 15% p.a."],
    "table_rows": [
      ["5 Years", "₹6,00,000", "₹7,80,824", "₹8,24,864", "₹8,96,817"],
      ["10 Years", "₹12,00,000", "₹20,65,520", "₹23,23,391", "₹27,86,573"],
      ["15 Years", "₹18,00,000", "₹41,79,243", "₹50,45,760", "₹67,68,631"],
      ["20 Years", "₹24,00,000", "₹76,56,969", "₹99,91,479", "₹1,51,59,550"]
    ],
    "faqs": [
      ("What monthly rate r is used in SIP calculations?", "Standard AMFI mutual fund calculators divide nominal annual return by 12 (r = R / 12 / 100); some platforms use effective monthly rate (1 + R)^(1/12) − 1, which yields slightly lower estimates."),
      ("Are SIP returns guaranteed?", "No. Equity and hybrid mutual fund returns fluctuate with market performance; historical Nifty 50 10-to-15-year rolling returns have averaged ~11%–13% p.a."),
      ("How are equity SIP gains taxed in India?", "Long-Term Capital Gains (units held >12 months) above ₹1.25 lakh per financial year are taxed at 12.5% without indexation; each SIP installment has its own 12-month holding clock."),
      ("Can I pause or step up a SIP?", "Yes. Most fund houses allow penalty-free SIP pause and annual Step-Up SIPs (e.g., increasing contributions by 10% each year).")
    ],
    "source": "AMFI Standard Annuity-Due SIP Valuation Formula"
  },
  {
    "id": "compound", "cat": "Finance", "slug": "compound-calculator",
    "h1": "Compound Interest Calculator",
    "title": "Compound Interest Calculator — Daily to Annual | CalcHive",
    "meta_desc": "Calculate compound interest, final maturity value, growth multiple, and effective annual yield (APY) across daily, monthly, quarterly, or yearly compounding.",
    "sub": "Model lump-sum wealth compounding across custom interest rates, horizons, and compounding frequencies.",
    "widget": f"""<div class="field-group"><label class="field-label" for="ci-p">Principal Amount <span class="cur-sym">₹</span></label><input type="number" id="ci-p" value="100000" min="1" step="any"></div>
<div class="field-group"><label class="field-label" for="ci-r">Nominal Annual Rate <span>%</span></label><input type="number" id="ci-r" value="10" min="0.1" max="50" step="0.1"></div>
<div class="field-group"><label class="field-label" for="ci-t">Time Period <span>years</span></label><input type="number" id="ci-t" value="10" min="1" max="60" step="1"></div>
<div class="field-group"><label class="field-label" for="ci-n">Compounding Frequency</label><select id="ci-n"><option value="1">Annually (1×/yr)</option><option value="2">Semi-Annually (2×/yr)</option><option value="4">Quarterly (4×/yr)</option><option value="12" selected>Monthly (12×/yr)</option><option value="365">Daily (365×/yr)</option></select></div>
<button type="button" class="calc-btn" onclick="calcCompound()">Calculate Compound Growth</button>
<div class="result-panel on" id="ci-res"><div class="rp-main" id="ci-main">₹2,70,704</div><div class="rp-sub">Maturity value after compounding</div>
<div style="margin-top:1rem;height:14px;border-radius:7px;overflow:hidden;display:flex"><div id="ci-p-bar" style="background:var(--accent3);height:100%;width:37%"></div><div id="ci-i-bar" style="background:var(--accent2);height:100%;width:63%"></div></div>
<div style="display:flex;gap:1rem;margin-top:5px;font-size:11px"><span style="color:var(--accent3);font-weight:600">■ Principal <span id="ci-pv">₹1,00,000</span></span><span style="color:var(--accent2);font-weight:600">■ Interest <span id="ci-iv">₹1,70,704</span></span></div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Growth Multiple</div><div class="rp-item-v" id="ci-mult">2.71×</div></div>
  <div class="rp-item"><div class="rp-item-l">Effective Annual Yield (APY)</div><div class="rp-item-v" id="ci-eff">10.47%</div></div>
</div>{share_btns('Compound Value','ci-main','Compound Interest')}</div>""",
    "info": """<div class="cv-info-title">Compounding Essentials</div>
<div class="info-block"><h4>Nominal APR vs APY</h4><p>10% compounded monthly produces an Effective Annual Rate (APY) of 10.47% because earned interest begins earning interest every month.</p></div>
<div class="info-block"><h4>Rule of 72</h4><p>Divide 72 by the annual rate to estimate doubling time: at 10%, money doubles in ~7.2 years.</p></div>""",
    "definition": "Compound interest is interest calculated on both the initial principal and all previously accumulated interest from prior periods, creating exponential rather than linear wealth growth.",
    "formula": "A = P × (1 + r / n)^(n × t)   |   APY = (1 + r / n)^n − 1",
    "example": "Worked example: Investing 100,000 at 10% annual interest compounded monthly (n = 12) for 10 years yields A = 100,000 × (1 + 0.10/12)^120 = 270,704 (an effective yield of 10.47% APY).",
    "table_title": "Effect of Compounding Frequency on 10,000 at 10% Nominal Rate Over 10 Years",
    "table_headers": ["Frequency (n)", "Effective APY", "10-Year Value", "Total Interest Earned"],
    "table_rows": [
      ["Simple Interest", "10.00% (flat)", "20,000", "10,000"],
      ["Annually (n = 1)", "10.00%", "25,937", "15,937"],
      ["Quarterly (n = 4)", "10.38%", "26,851", "16,851"],
      ["Monthly (n = 12)", "10.47%", "27,070", "17,070"],
      ["Daily (n = 365)", "10.52%", "27,179", "17,179"]
    ],
    "faqs": [
      ("Why does monthly compounding beat annual compounding at the same nominal rate?", "Interest is credited 12 times a year instead of once, allowing each month's interest payout to earn interest for the rest of the year."),
      ("How accurate is the Rule of 72?", "For rates between 6% and 10%, 72 ÷ rate is accurate within ~0.1 years of the exact logarithmic doubling formula ln(2) / ln(1 + r)."),
      ("How do Indian bank Fixed Deposits (FDs) compound?", "Most cumulative bank FDs in India compound quarterly (n = 4), even when interest rates are quoted per annum."),
      ("Does inflation reduce real compound returns?", "Yes. Real annual return equals ((1 + nominal rate) / (1 + inflation rate)) − 1.")
    ],
    "source": "Standard Discrete Compound Interest & Effective Annual Rate (EAR) Formulas"
  },
  {
    "id": "mortgage", "cat": "Finance", "slug": "mortgage-calculator",
    "h1": "Mortgage / Home Loan Calculator",
    "title": "Mortgage Calculator — Home Loan EMI & Interest | CalcHive",
    "meta_desc": "Calculate monthly mortgage or home loan payments after down payment, total lifetime interest cost, and loan-to-value breakdown.",
    "sub": "Estimate monthly home loan principal & interest payments from property price, down payment, rate, and term.",
    "widget": f"""<div class="field-group"><label class="field-label" for="mort-price">Property / Home Price <span class="cur-sym">₹</span></label><input type="number" id="mort-price" value="5000000" min="1000" step="any"></div>
<div class="field-group"><label class="field-label" for="mort-down">Down Payment <span class="cur-sym">₹</span></label><input type="number" id="mort-down" value="1000000" min="0" step="any"></div>
<div class="field-group"><label class="field-label" for="mort-rate">Interest Rate <span>% per year</span></label><input type="number" id="mort-rate" value="8.5" min="0.1" max="30" step="0.1"></div>
<div class="field-group"><label class="field-label" for="mort-yrs">Loan Term <span>years</span></label><input type="number" id="mort-yrs" value="20" min="1" max="40" step="1"></div>
<button type="button" class="calc-btn" onclick="calcMortgage()">Calculate Mortgage Payment</button>
<div class="result-panel on" id="mort-res"><div class="rp-main" id="mort-main">₹34,713</div><div class="rp-sub">Monthly principal & interest payment</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Net Loan Amount</div><div class="rp-item-v" id="mort-loan">₹40,00,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Total Interest</div><div class="rp-item-v" id="mort-int">₹43,31,103</div></div>
  <div class="rp-item"><div class="rp-item-l">Total Loan Cost</div><div class="rp-item-v" id="mort-tot">₹83,31,103</div></div>
  <div class="rp-item"><div class="rp-item-l">Interest Share</div><div class="rp-item-v" id="mort-pct">52.0%</div></div>
</div>{share_btns('Home Loan EMI','mort-main','Mortgage Calculator')}</div>""",
    "info": """<div class="cv-info-title">Home Buying Tips</div>
<div class="info-block"><h4>20% Down Payment</h4><p>Putting at least 20% down lowers your Loan-to-Value (LTV) to 80%, unlocks better rates, and avoids private mortgage insurance (PMI) in the US.</p></div>
<div class="info-block"><h4>1 Extra EMI / Year</h4><p>Paying just 1 extra monthly installment per year on a 20-year 8.5% loan shaves ~3.2 years off your mortgage.</p></div>""",
    "definition": "A mortgage calculator computes the monthly principal-and-interest payment on real estate financing after subtracting your upfront down payment from the purchase price.",
    "formula": "Loan = Price − Down Payment   |   M = Loan × [r(1 + r)^n] / [(1 + r)^n − 1]",
    "example": "Worked example: Buying a 5,000,000 home with a 20% down payment (1,000,000) leaves a 4,000,000 loan. At 8.5% over 20 years (240 months), the monthly payment is 34,713 and total interest is 4,331,103.",
    "table_title": "15-Year vs 20-Year vs 30-Year Term Comparison (per 1,000,000 Loan at 8.5%)",
    "table_headers": ["Loan Term", "Monthly Payment", "Total Paid", "Total Interest", "Interest vs Principal"],
    "table_rows": [
      ["15 Years (180 mos)", "9,847", "1,772,531", "772,531", "77.3% of loan"],
      ["20 Years (240 mos)", "8,678", "2,082,776", "1,082,776", "108.3% of loan"],
      ["30 Years (360 mos)", "7,689", "2,768,089", "1,768,089", "176.8% of loan"]
    ],
    "faqs": [
      ("What costs are not included in principal-and-interest EMI?", "Property taxes, homeowner insurance, HOA/maintenance dues, stamp duty, and registration fees are paid on top of loan EMI."),
      ("Why does total interest exceed principal on a 20-year home loan?", "Over 240 months at 8.5%, compound interest accrues on a large unpaid balance during the first decade, making total interest ~108% of the borrowed amount."),
      ("Should I choose a 15-year or 20-year mortgage?", "A 15-year term raises monthly EMI by ~13.5% at 8.5% but cuts total lifetime interest by nearly 29%. Another flexible approach is taking a 20-year term and making voluntary principal prepayments."),
      ("How does switching currency in the top bar affect this calculator?", "Selecting $, ₹, €, or £ scales default examples and formats numbers in your local currency convention using the exact same mortgage math.")
    ],
    "source": "Fixed-Rate Mortgage Amortization Formula"
  },
  {
    "id": "roi", "cat": "Finance", "slug": "roi-calculator",
    "h1": "ROI & CAGR Calculator",
    "title": "ROI Calculator — Return on Investment & CAGR | CalcHive",
    "meta_desc": "Calculate net profit, percentage Return on Investment (ROI), and annualized CAGR for stocks, real estate, marketing campaigns, or business projects.",
    "sub": "Measure absolute return percentage and time-adjusted Compound Annual Growth Rate (CAGR).",
    "widget": f"""<div class="field-group"><label class="field-label" for="roi-c">Initial Cost / Investment <span class="cur-sym">₹</span></label><input type="number" id="roi-c" value="100000" min="1" step="any"></div>
<div class="field-group"><label class="field-label" for="roi-r">Final Value / Proceeds <span class="cur-sym">₹</span></label><input type="number" id="roi-r" value="145000" min="0" step="any"></div>
<div class="field-group"><label class="field-label" for="roi-t">Holding Period <span>years (optional, for CAGR)</span></label><input type="number" id="roi-t" value="3" min="0" step="0.25"></div>
<button type="button" class="calc-btn" onclick="calcROI()">Calculate ROI</button>
<div class="result-panel on" id="roi-res"><div class="rp-main" id="roi-main">+45.00%</div><div class="rp-sub">Total Return on Investment</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Net Profit / Loss</div><div class="rp-item-v" id="roi-profit">+₹45,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Absolute ROI</div><div class="rp-item-v" id="roi-pct">45.00%</div></div>
  <div class="rp-item"><div class="rp-item-l">Annualized Return</div><div class="rp-item-v" id="roi-ann">13.19% CAGR</div></div>
  <div class="rp-item"><div class="rp-item-l">Doubles In</div><div class="rp-item-v" id="roi-verd">5.6 years</div></div>
</div>{share_btns('ROI','roi-main','ROI & CAGR')}</div>""",
    "info": """<div class="cv-info-title">ROI vs CAGR</div>
<div class="info-block"><h4>Why Time Matters</h4><p>A 45% total ROI in 1 year is extraordinary; over 10 years it is just 3.79% CAGR—barely matching inflation.</p></div>
<div class="info-block"><h4>Include All Costs</h4><p>Add brokerage fees, taxes, maintenance, or ad spend into Initial Cost for true net ROI.</p></div>""",
    "definition": "Return on Investment (ROI) measures net gain or loss relative to initial capital cost, while Compound Annual Growth Rate (CAGR) normalizes that return across multi-year holding periods.",
    "formula": "ROI (%) = ((Final Value − Cost) / Cost) × 100   |   CAGR = (Final / Cost)^(1 / Years) − 1",
    "example": "Worked example: Growing 100,000 to 145,000 over 3 years yields a net profit of 45,000, an absolute ROI of +45.00%, and an annualized CAGR of (1.45^(1/3) − 1) = 13.19% per year.",
    "table_title": "How Holding Period Changes Annualized CAGR on a +50% Total ROI",
    "table_headers": ["Holding Period", "Absolute ROI", "Annualized CAGR", "Typical Benchmark"],
    "table_rows": [
      ["1 Year", "+50.0%", "50.00% / yr", "Venture / breakout equity"],
      ["3 Years", "+50.0%", "14.47% / yr", "Strong equity index outperformance"],
      ["5 Years", "+50.0%", "8.45% / yr", "Balanced 60/40 portfolio"],
      ["10 Years", "+50.0%", "4.14% / yr", "Government bonds / savings"]
    ],
    "faqs": [
      ("What is a good annualized ROI?", "Broad equity indices historically return 9%–12% nominal CAGR; residential real estate averages 7%–10% including rental yield; operating business projects typically target 15%–25%+ IRR."),
      ("Can ROI be negative?", "Yes. If Final Value is less than Initial Cost, ROI is negative (up to −100% for an unleveraged asset wipeout)."),
      ("What is the difference between ROI and ROAS in marketing?", "ROAS (Return on Ad Spend) is Gross Revenue ÷ Ad Cost, whereas ROI subtracts product cost and ad spend first: (Net Profit ÷ Total Cost) × 100."),
      ("When does CAGR not work?", "CAGR applies to single lump-sum investments with positive ending values; for irregular cash flows (like monthly SIPs), use XIRR instead.")
    ],
    "source": "Corporate Finance Standard ROI & Geometric CAGR Formulas"
  },
  {
    "id": "debt", "cat": "Finance", "slug": "debt-calculator",
    "h1": "Debt Payoff Planner (Avalanche vs Snowball)",
    "title": "Debt Payoff Calculator — Avalanche vs Snowball | CalcHive",
    "meta_desc": "Compare Debt Avalanche (highest interest first) vs Debt Snowball (smallest balance first) to see exact months to debt freedom and interest saved.",
    "sub": "Simulate multi-loan payoff timelines and interest savings using rollover Debt Avalanche and Debt Snowball strategies.",
    "widget": f"""<div style="display:grid;grid-template-columns:1.8fr 1.1fr .9fr 1fr;gap:6px;margin-bottom:6px"><div style="font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase">Debt</div><div style="font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase">Balance</div><div style="font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase">APR %</div><div style="font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase">Min/mo</div></div>
<div id="debt-rows"></div>
<button type="button" onclick="addDebtRow()" style="font-size:12px;font-weight:700;color:var(--accent);background:none;border:none;cursor:pointer;padding:4px 0;margin-bottom:.75rem;font-family:var(--font-sans)">+ Add another debt</button>
<div class="field-group"><label class="field-label" for="debt-extra">Extra Monthly Payment Toward Debt <span class="cur-sym">₹</span></label><input type="number" id="debt-extra" value="3000" min="0" step="any"></div>
<button type="button" class="calc-btn" onclick="calcDebt()">Compare Payoff Strategies</button>
<div class="result-panel on" id="debt-res">
<div class="rp-grid" style="margin-top:0">
  <div class="rp-item"><div class="rp-item-l">Avalanche Time</div><div class="rp-item-v" id="debt-av-m">33 mos (2.8 yrs)</div></div>
  <div class="rp-item"><div class="rp-item-l">Avalanche Interest</div><div class="rp-item-v" id="debt-av-i">₹51,650</div></div>
  <div class="rp-item"><div class="rp-item-l">Snowball Time</div><div class="rp-item-v" id="debt-sb-m">33 mos (2.8 yrs)</div></div>
  <div class="rp-item"><div class="rp-item-l">Snowball Interest</div><div class="rp-item-v" id="debt-sb-i">₹51,650</div></div>
</div>
<div id="debt-winner" style="margin-top:1rem;padding:.85rem 1rem;border-radius:var(--radius-sm);border:1px solid var(--border);background:var(--surface)"></div>
{share_btns('Debt Payoff','debt-av-m','Avalanche vs Snowball')}</div>""",
    "info": """<div class="cv-info-title">Rollover Acceleration</div>
<div class="info-block"><h4>How Payment Rollover Works</h4><p>Whenever one loan hits zero, its old minimum payment is automatically rolled into the next target debt—creating a compounding payoff snowball.</p></div>
<div class="info-block"><h4>Avalanche vs Snowball</h4><p>Avalanche orders by highest APR (saves the most money); Snowball orders by lowest balance (delivers quick psychological wins).</p></div>""",
    "definition": "Debt Avalanche and Debt Snowball are structured debt-elimination methods where you pay minimums on every account, direct all extra cash (plus freed-up minimums from paid-off accounts) at a single priority debt, and repeat until debt-free.",
    "formula": "Monthly Interest_i = Balance_i × (APR_i / 12 / 100)   |   Total Outflow = Σ Minimums + Extra",
    "example": "Worked example: If you carry a 24% APR credit card and a 9% auto loan, directing extra monthly cash to the 24% card first (Avalanche) avoids 24% annual compounding before tackling the cheaper 9% loan.",
    "table_title": "Debt Avalanche vs Debt Snowball Comparison",
    "table_headers": ["Feature", "Debt Avalanche", "Debt Snowball"],
    "table_rows": [
      ["Sorting Rule", "Highest interest rate (APR) first", "Smallest balance first"],
      ["Total Interest Paid", "Mathematically lowest possible", "Slightly higher if small debts have low APR"],
      ["Time to First Closed Account", "Slower if highest-APR debt is large", "Fastest — builds behavioral momentum"],
      ["Best Suited For", "High-APR credit cards & rate optimizers", "Multiple small nuisance balances"]
    ],
    "faqs": [
      ("Does rolling over minimum payments happen automatically in this simulator?", "Yes. As soon as a debt is paid off, its former minimum monthly payment is added to your extra payment pool for the remaining debts."),
      ("What if my minimum payment is less than monthly interest?", "That causes negative amortization where the balance grows each month; increase your extra monthly payment so total payments exceed monthly interest."),
      ("Should I build a starter emergency fund before aggressive debt payoff?", "Keeping 1 month of essential expenses in liquid savings prevents unexpected bills from forcing you back onto high-APR credit cards."),
      ("When do Avalanche and Snowball give the exact same result?", "Whenever your smallest balance also happens to carry your highest interest rate (which is very common with credit cards).")
    ],
    "source": "Monthly Rollover Amortization Simulation & Harvard Business Review Debt-Snowball Research"
  },
  {
    "id": "networth", "cat": "Finance", "slug": "networth-calculator",
    "h1": "Net Worth Tracker",
    "title": "Net Worth Calculator — Assets Minus Liabilities | CalcHive",
    "meta_desc": "Calculate your personal net worth and debt-to-asset ratio privately in your browser with zero login or cloud data uploads.",
    "sub": "Tally liquid cash, investments, and property against loans and credit balances—100% private in your browser.",
    "widget": f"""<div style="display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-bottom:1rem">
  <div><div style="font-size:11px;font-weight:700;color:var(--accent2);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.5rem">Assets (What You Own)</div><div id="nw-a-list"></div><button type="button" onclick="addNWRow('a')" style="font-size:12px;font-weight:700;color:var(--accent2);background:none;border:none;cursor:pointer;padding:3px 0;font-family:var(--font-sans)">+ Add asset</button></div>
  <div><div style="font-size:11px;font-weight:700;color:var(--accent);text-transform:uppercase;letter-spacing:.06em;margin-bottom:.5rem">Liabilities (What You Owe)</div><div id="nw-l-list"></div><button type="button" onclick="addNWRow('l')" style="font-size:12px;font-weight:700;color:var(--accent);background:none;border:none;cursor:pointer;padding:3px 0;font-family:var(--font-sans)">+ Add liability</button></div>
</div>
<button type="button" class="calc-btn" onclick="calcNetWorth()">Calculate Net Worth</button>
<div class="result-panel on" id="nw-res"><div class="rp-main" id="nw-main">₹14,65,000</div><div class="rp-sub" id="nw-sub">You own more than you owe</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Total Assets</div><div class="rp-item-v" id="nw-assets">₹30,00,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Total Liabilities</div><div class="rp-item-v" id="nw-liab">₹15,35,000</div></div>
  <div class="rp-item"><div class="rp-item-l">Debt-to-Asset Ratio</div><div class="rp-item-v" id="nw-ratio">51.2%</div></div>
  <div class="rp-item"><div class="rp-item-l">Debt Level</div><div class="rp-item-v" id="nw-status">Moderate debt</div></div>
</div>{share_btns('Net Worth','nw-main','Personal Balance Sheet')}</div>""",
    "info": """<div class="cv-info-title">Balance Sheet Rules</div>
<div class="info-block"><h4>Market Value, Not Cost</h4><p>List property and vehicles at conservative current resale value rather than what you originally paid.</p></div>
<div class="info-block"><h4>100% Client-Side Privacy</h4><p>Numbers entered here never leave your device.</p></div>""",
    "definition": "Personal net worth is the single clearest scorecard of financial health, calculated by subtracting every outstanding debt or liability from the current market value of everything you own.",
    "formula": "Net Worth = Total Assets − Total Liabilities   |   Debt-to-Asset Ratio = Liabilities ÷ Assets",
    "example": "Worked example: Owning 300,000 in cash, retirement funds, and home value while owing 153,500 on a mortgage and car loan yields a net worth of +146,500 and a 51.2% debt-to-asset ratio.",
    "table_title": "What to Include vs Exclude in Personal Net Worth",
    "table_headers": ["Include in Assets", "Include in Liabilities", "Optional / Conservative"],
    "table_rows": [
      ["Checking, savings & FDs", "Remaining mortgage principal", "Depreciating electronics/furniture (exclude)"],
      ["Stocks, mutual funds, EPF/401(k)", "Auto, student & personal loans", "Unvested stock options (exclude until vested)"],
      ["Current market value of real estate", "Credit card & tax balances", "Primary car at wholesale resale value"]
    ],
    "faqs": [
      ("Is it normal to have negative net worth in your twenties?", "Yes—recent graduates with education loans often start negative; steady career savings and principal payoff flip net worth positive quickly."),
      ("What is a healthy debt-to-asset ratio?", "Under 35% is considered strong solvency (especially as you approach retirement); 35%–60% is typical for homeowners carrying an active mortgage."),
      ("Should I include my primary residence in net worth?", "Include your home equity (market value minus mortgage) in total net worth, and also track 'Liquid Investable Net Worth' separately for retirement planning."),
      ("How often should I track net worth?", "Quarterly or semi-annually filters out daily market noise while keeping long-term progress visible.")
    ],
    "source": "Personal Financial Planning Balance-Sheet Accounting Standards"
  },
  {
    "id": "bmi", "cat": "Health", "slug": "bmi-calculator",
    "h1": "BMI Calculator",
    "title": "BMI Calculator — Body Mass Index & Healthy Range | CalcHive",
    "meta_desc": "Calculate your Body Mass Index (BMI) in metric (kg/cm) or imperial (lbs/in), view WHO weight categories, and check your healthy weight range.",
    "sub": "Compute Body Mass Index in Metric or Imperial units with WHO category scale and target weight range.",
    "widget": f"""<div class="field-group"><div class="field-label">Measurement Units</div><div class="toggle-group"><button type="button" class="tg-btn on" id="bmi-m" onclick="setBMIUnit('metric')">Metric (kg / cm)</button><button type="button" class="tg-btn" id="bmi-i" onclick="setBMIUnit('imperial')">Imperial (lbs / in)</button></div></div>
<div class="field-group"><label class="field-label" for="bmi-weight">Weight <span id="bmi-wu">kg</span></label><input type="number" id="bmi-weight" value="70" min="10" max="500" step="0.1"></div>
<div class="field-group"><label class="field-label" for="bmi-height">Height <span id="bmi-hu">cm</span></label><input type="number" id="bmi-height" value="172" min="50" max="275" step="0.5"></div>
<button type="button" class="calc-btn" onclick="calcBMI()">Calculate BMI</button>
<div class="result-panel on" id="bmi-res"><div class="rp-main" id="bmi-main">23.7</div><div class="rp-sub" id="bmi-cat" style="font-size:15px;font-weight:700">Normal weight</div>
<div style="margin-top:1rem;height:12px;border-radius:6px;background:linear-gradient(to right,#3B82F6 0%,#2D7A5E 35%,#D99B26 68%,#D6684B 100%);position:relative"><div id="bmi-marker" style="position:absolute;top:-4px;left:45%;width:5px;height:20px;background:var(--ink);border-radius:3px;transform:translateX(-50%)"></div></div>
<div style="display:flex;justify-content:space-between;margin-top:4px;font-size:10.5px;color:var(--ink3)"><span>&lt;18.5 Under</span><span>18.5–24.9 Normal</span><span>25–29.9 Over</span><span>30+ Obese</span></div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Exact BMI</div><div class="rp-item-v" id="bmi-val">23.7 kg/m²</div></div>
  <div class="rp-item"><div class="rp-item-l">WHO Category</div><div class="rp-item-v" id="bmi-cat2">Normal weight</div></div>
  <div class="rp-item"><div class="rp-item-l">Healthy Weight Range</div><div class="rp-item-v" id="bmi-range">54.7 kg – 73.7 kg</div></div>
  <div class="rp-item"><div class="rp-item-l">Distance from Range</div><div class="rp-item-v" id="bmi-diff">Within healthy range ✓</div></div>
</div>{share_btns('BMI','bmi-main','BMI Calculator')}</div>""",
    "info": """<div class="cv-info-title">Clinical Context</div>
<div class="info-block"><h4>Screening Tool, Not Diagnosis</h4><p>BMI screens population weight-for-height quickly but cannot distinguish lean skeletal muscle from visceral adipose tissue.</p></div>
<div class="info-block"><h4>Waist-to-Height Check</h4><p>Pairing BMI with waist circumference (&lt; 0.5 × height) gives a much stronger cardiometabolic signal.</p></div>""",
    "definition": "Body Mass Index (BMI), formulated by Adolphe Quetelet and standardized by the World Health Organization (WHO), is an adult weight-for-height index expressed in kilograms per square meter (kg/m²).",
    "formula": "Metric: BMI = weight (kg) ÷ [height (m)]²   |   Imperial: BMI = 703 × weight (lbs) ÷ [height (in)]²",
    "example": "Worked example: An adult weighing 70 kg at 172 cm (1.72 m) has BMI = 70 ÷ (1.72 × 1.72) = 70 ÷ 2.9584 = 23.66 kg/m² (Normal weight).",
    "table_title": "World Health Organization (WHO) Adult BMI Classification",
    "table_headers": ["BMI Range (kg/m²)", "WHO Adult Category", "Asian-Pacific Cut-off Guidance"],
    "table_rows": [
      ["Below 18.5", "Underweight", "Below 18.5 (Underweight)"],
      ["18.5 – 24.9", "Normal / Healthy weight", "18.5 – 22.9 (Normal)"],
      ["25.0 – 29.9", "Overweight (Pre-obese)", "23.0 – 24.9 (Overweight at-risk)"],
      ["30.0 – 34.9", "Obese Class I", "25.0+ (Obese I/II in Asian guidelines)"],
      ["35.0+", "Obese Class II / III", "30.0+ (Severe obesity)"]
    ],
    "faqs": [
      ("Why can strength athletes show an 'Overweight' BMI despite low body fat?", "Muscle tissue is denser than fat; BMI only uses total scale weight and height, so muscular athletes often score 25–28 with <15% body fat."),
      ("Does this adult BMI table apply to children and teens?", "No. For ages 2–19, clinicians interpret BMI using age- and sex-specific CDC/WHO percentiles rather than fixed adult cut-offs."),
      ("Why do Asian health agencies use a lower 23.0 overweight threshold?", "Epidemiological studies show South and East Asian populations carry higher visceral fat and type-2 diabetes risk at lower BMI levels."),
      ("How is my Healthy Weight Range calculated?", "We multiply 18.5 × height²(m²) for the lower bound and 24.9 × height²(m²) for the upper bound.")
    ],
    "source": "World Health Organization (WHO) Adult BMI Classification & CDC Anthropometric Standards"
  },
  {
    "id": "calorie", "cat": "Health", "slug": "calorie-calculator",
    "h1": "Calorie & TDEE Calculator",
    "title": "Calorie & TDEE Calculator — BMR & Weight Loss | CalcHive",
    "meta_desc": "Calculate your Basal Metabolic Rate (BMR) and Total Daily Energy Expenditure (TDEE) with the Mifflin-St Jeor equation for maintenance, fat loss or muscle gain.",
    "sub": "Estimate daily maintenance calories (TDEE), resting BMR, and safe deficit/surplus targets.",
    "widget": f"""<div class="field-group"><div class="field-label">Biological Sex</div><div class="toggle-group"><button type="button" class="tg-btn on" id="cal-m" onclick="setCalGender('male')">Male</button><button type="button" class="tg-btn" id="cal-f" onclick="setCalGender('female')">Female</button></div></div>
<div class="field-group"><label class="field-label" for="cal-age">Age <span>years</span></label><input type="number" id="cal-age" value="28" min="15" max="105"></div>
<div class="field-group"><label class="field-label" for="cal-wt">Weight <span>kg</span></label><input type="number" id="cal-wt" value="72" min="25" max="300" step="0.5"></div>
<div class="field-group"><label class="field-label" for="cal-ht">Height <span>cm</span></label><input type="number" id="cal-ht" value="175" min="100" max="240"></div>
<div class="field-group"><label class="field-label" for="cal-act">Weekly Activity Multiplier</label><select id="cal-act"><option value="1.2">Sedentary (desk job, &lt;4k steps)</option><option value="1.375">Lightly active (1–3 workouts/wk)</option><option value="1.55" selected>Moderately active (3–5 workouts/wk)</option><option value="1.725">Very active (6–7 intense sessions/wk)</option><option value="1.9">Extra active (physical labor / 2× training)</option></select></div>
<button type="button" class="calc-btn" onclick="calcCalorie()">Calculate Daily Calories</button>
<div class="result-panel on" id="cal-res"><div class="rp-main" id="cal-main">2,602 kcal/day</div><div class="rp-sub">Maintenance calories (TDEE)</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Mild Deficit (−0.45 kg/wk)</div><div class="rp-item-v" id="cal-lose1">2,102 kcal</div></div>
  <div class="rp-item"><div class="rp-item-l">Aggressive Cut (−0.9 kg/wk)</div><div class="rp-item-v" id="cal-lose2">1,602 kcal</div></div>
  <div class="rp-item"><div class="rp-item-l">Lean Gain (+350 kcal)</div><div class="rp-item-v" id="cal-gain">2,952 kcal</div></div>
  <div class="rp-item"><div class="rp-item-l">Resting BMR</div><div class="rp-item-v" id="cal-bmr">1,679 kcal</div></div>
</div>{share_btns('Daily TDEE','cal-main','Calorie Calculator')}</div>""",
    "info": """<div class="cv-info-title">Energy Balance</div>
<div class="info-block"><h4>BMR vs TDEE</h4><p>BMR is energy burned in complete rest; TDEE multiplies BMR by physical movement, exercise, and digestion (TEF).</p></div>
<div class="info-block"><h4>7,700 kcal Rule</h4><p>One kilogram of body fat stores ~7,700 kcal, so a 500 kcal daily deficit loses roughly 0.45 kg (1 lb) per week.</p></div>""",
    "definition": "Total Daily Energy Expenditure (TDEE) is the total number of kilocalories your body burns in 24 hours, combining Basal Metabolic Rate (BMR), Non-Exercise Activity Thermogenesis (NEAT), exercise, and the Thermic Effect of Food.",
    "formula": "Male BMR = 10W + 6.25H − 5A + 5   |   Female BMR = 10W + 6.25H − 5A − 161   |   TDEE = BMR × Activity",
    "example": "Worked example: A 28-year-old male weighing 72 kg at 175 cm has BMR = 720 + 1,093.75 − 140 + 5 = 1,679 kcal/day. At Moderate Activity (×1.55), TDEE = 2,602 kcal/day.",
    "table_title": "Standard Katch / Harris-Benedict Physical Activity Multipliers",
    "table_headers": ["Activity Tier", "Multiplier", "Typical Weekly Routine"],
    "table_rows": [
      ["Sedentary", "1.20× BMR", "Office/remote work, minimal structured exercise"],
      ["Lightly Active", "1.375× BMR", "Light exercise or brisk walking 1–3 days/week"],
      ["Moderately Active", "1.55× BMR", "Moderate resistance or cardio training 3–5 days/week"],
      ["Very Active", "1.725× BMR", "Hard training 6–7 days/week or active on-feet job"],
      ["Extra Active", "1.90× BMR", "Endurance athletes or heavy manual labor"]
    ],
    "faqs": [
      ("Why use Mifflin-St Jeor instead of Harris-Benedict?", "The American Dietetic Association found Mifflin-St Jeor (1990) predicts measured resting metabolic rate within 10% more often than the 1919 Harris-Benedict equation."),
      ("What is the safe minimum daily calorie floor?", "Clinical nutrition guidelines advise staying above 1,200 kcal/day for women and 1,500 kcal/day for men unless supervised by a physician."),
      ("How often should I recalculate TDEE during weight loss?", "Re-estimate every 4–5 kg lost, as a lighter body requires slightly fewer calories at rest and during movement."),
      ("How do I turn my TDEE into protein, carb, and fat grams?", "Pass your TDEE straight into CalcHive's Macro Calculator to split calories into gram targets.")
    ],
    "source": "Mifflin MD, St Jeor ST et al., American Journal of Clinical Nutrition (1990)"
  },
  {
    "id": "pregnancy", "cat": "Health", "slug": "pregnancy-calculator",
    "h1": "Pregnancy Due Date Calculator",
    "title": "Pregnancy Due Date Calculator — Week & Trimester | CalcHive",
    "meta_desc": "Calculate estimated delivery date (EDD), current gestational week, trimester timeline, and key prenatal scan milestones from LMP or conception date.",
    "sub": "Estimate your baby's due date, current pregnancy week, trimester, and upcoming clinical milestones.",
    "widget": f"""<div class="field-group"><div class="field-label">Calculation Method</div><div class="toggle-group"><button type="button" class="tg-btn on" id="preg-lmp" onclick="setPregMode('lmp')">Last Period (LMP)</button><button type="button" class="tg-btn" id="preg-con" onclick="setPregMode('con')">Conception Date</button></div></div>
<div class="field-group"><label class="field-label" id="preg-lbl" for="preg-date">First day of last period (LMP)</label><input type="date" id="preg-date"></div>
<button type="button" class="calc-btn" onclick="calcPreg()">Calculate Due Date</button>
<div class="result-panel on" id="preg-res"><div class="rp-main" id="preg-main">—</div><div class="rp-sub">Estimated Due Date (40 weeks)</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Current Gestation</div><div class="rp-item-v" id="preg-wk">—</div></div>
  <div class="rp-item"><div class="rp-item-l">Current Trimester</div><div class="rp-item-v" id="preg-tri">—</div></div>
  <div class="rp-item"><div class="rp-item-l">Countdown</div><div class="rp-item-v" id="preg-days">—</div></div>
  <div class="rp-item"><div class="rp-item-l">Est. Conception</div><div class="rp-item-v" id="preg-con2">—</div></div>
</div>
<div style="margin-top:1rem;background:var(--surface);border-radius:var(--radius-sm);padding:.85rem 1rem;border:1px solid var(--border)" id="preg-ms"></div>
{share_btns('Estimated Due Date','preg-main','Pregnancy Timeline')}</div>""",
    "info": """<div class="cv-info-title">Obstetric Dating</div>
<div class="info-block"><h4>Naegele's Rule</h4><p>Standard obstetric dating counts 280 days (40 weeks) from the first day of your Last Menstrual Period, or 266 days from ovulation/conception.</p></div>
<div class="info-block"><h4>Clinical Disclaimer</h4><p>Only ~4%–5% of births occur on the exact EDD; first-trimester ultrasound is the clinical gold standard.</p></div>""",
    "definition": "An Estimated Due Date (EDD) projects full-term delivery at 40 weeks (280 days) of gestational age measured from the first day of the last menstrual period (LMP), assuming a regular 28-day ovulatory cycle.",
    "formula": "EDD (from LMP) = LMP + 280 days   |   EDD (from Conception) = Conception + 266 days",
    "example": "Worked example: If the first day of your last period was March 1, adding 280 days (40 weeks) places the Estimated Due Date on December 6.",
    "table_title": "Pregnancy Trimesters & Key Prenatal Milestones",
    "table_headers": ["Trimester", "Gestational Weeks", "Key Developmental & Screening Milestones"],
    "table_rows": [
      ["First Trimester", "Weeks 1 – 12", "Implantation, cardiac activity (~Wk 6), dating & NT ultrasound (Wk 11–13)"],
      ["Second Trimester", "Weeks 13 – 27", "Detailed anatomy scan (Wk 18–22), fetal movement, glucose screening (Wk 24–28)"],
      ["Third Trimester", "Weeks 28 – 40+", "Rapid fetal weight gain, lung maturation, early term at Wk 37, full term Wk 39–40"]
    ],
    "faqs": [
      ("Why am I already '4 weeks pregnant' when I miss my period?", "Obstetricians date pregnancy from LMP (roughly 2 weeks before ovulation) because LMP is usually known more reliably than exact ovulation day."),
      ("What if my menstrual cycle is longer or shorter than 28 days?", "Each day your cycle exceeds 28 days pushes ovulation—and likely your due date—roughly one day later; a first-trimester crown-rump length ultrasound confirms exact dating."),
      ("What gestational age is considered full term?", "ACOG defines Early Term as 37w0d–38w6d, Full Term as 39w0d–40w6d, and Late Term as 41w0d–41w6d."),
      ("How is IVF due date calculated?", "Day-5 blastocyst transfer adds 261 days to the transfer date; Day-3 embryo transfer adds 263 days.")
    ],
    "source": "ACOG Committee Opinion on Methods for Estimating the Due Date (Naegele's Rule)"
  },
  {
    "id": "sleep", "cat": "Health", "slug": "sleep-calculator",
    "h1": "Sleep Cycle Calculator",
    "title": "Sleep Calculator — Bedtime & Wake-Up Times | CalcHive",
    "meta_desc": "Find the best bedtime or wake-up time aligned to 90-minute NREM/REM sleep cycles and sleep-onset latency so you wake up alert.",
    "sub": "Time your alarm between 90-minute sleep cycles to reduce morning sleep inertia.",
    "widget": f"""<div class="field-group"><div class="field-label">Planning Mode</div><div class="toggle-group"><button type="button" class="tg-btn on" id="slp-wake" onclick="setSleepMode('wake')">I need to wake up at…</button><button type="button" class="tg-btn" id="slp-bed" onclick="setSleepMode('bed')">I'm going to sleep now</button></div></div>
<div class="field-group" id="slp-time-field"><label class="field-label" id="slp-time-lbl" for="slp-time">Target Wake-Up Time</label><input type="time" id="slp-time" value="06:30"></div>
<div class="field-group"><label class="field-label" for="slp-fall">Average Time to Fall Asleep</label><select id="slp-fall"><option value="7">7 minutes (fast sleeper)</option><option value="14" selected>14 minutes (healthy adult average)</option><option value="20">20 minutes</option><option value="30">30 minutes</option></select></div>
<button type="button" class="calc-btn" onclick="calcSleep()">Find Optimal Times</button>
<div class="result-panel on" id="slp-res"><div class="rp-sub" id="slp-heading" style="margin-bottom:.75rem;font-weight:600"></div><div id="slp-times" style="display:flex;flex-direction:column;gap:8px"></div></div>""",
    "info": """<div class="cv-info-title">Sleep Architecture</div>
<div class="info-block"><h4>90-Minute Ultradian Rhythm</h4><p>Healthy sleep progresses through Light N1/N2, Deep Slow-Wave N3, and REM dreaming in ~90-minute waves.</p></div>
<div class="info-block"><h4>Sleep Latency</h4><p>Healthy adults take ~10–20 minutes (14 min mean) to transition from lights-out to Stage N1 sleep.</p></div>""",
    "definition": "A sleep cycle calculator schedules lights-out or alarm times in multiples of 90 minutes plus sleep-onset latency so your alarm rings during light sleep at the end of a REM phase rather than mid-slow-wave sleep.",
    "formula": "Bedtime = Wake Time − (90 min × Cycles + Sleep Latency)",
    "example": "Worked example: To wake at 6:30 AM with 5 full cycles (450 min = 7.5 hours) and 14 minutes to fall asleep, turn lights out at 10:46 PM.",
    "table_title": "Sleep Cycle Count vs Total Sleep Duration (for a 7:00 AM Alarm, 14m Latency)",
    "table_headers": ["Cycles", "Net Sleep Duration", "Lights-Out Time", "Suitability"],
    "table_rows": [
      ["6 Cycles", "9 hours 00 min", "9:46 PM", "Athletes, teens & high recovery"],
      ["5 Cycles", "7 hours 30 min", "11:16 PM", "Optimal target for most adults"],
      ["4 Cycles", "6 hours 00 min", "12:46 AM", "Short-term minimum"],
      ["3 Cycles", "4 hours 30 min", "2:16 AM", "Emergency late night only"]
    ],
    "faqs": [
      ("Are all sleep cycles exactly 90 minutes?", "90 minutes is the population average; individual cycles naturally range between 80 and 110 minutes across the night."),
      ("Why do I feel groggy after sleeping 8 hours?", "If 8 hours interrupts the middle of a deep N3 slow-wave phase, you experience 'sleep inertia'—often avoided at 7.5 or 9 hours."),
      ("How much sleep do adults officially need?", "The American Academy of Sleep Medicine and National Sleep Foundation recommend 7 to 9 hours per night for adults aged 18–64."),
      ("Does snoozing help recovery?", "Fragmented 9-minute snooze intervals prevent restorative REM/N3 re-entry and typically prolong grogginess.")
    ],
    "source": "National Sleep Foundation & AASM Ultradian Sleep Architecture Guidelines"
  },
  {
    "id": "ideal", "cat": "Health", "slug": "ideal-calculator",
    "h1": "Ideal Weight Calculator",
    "title": "Ideal Body Weight Calculator — 4 Formulas | CalcHive",
    "meta_desc": "Compare your Ideal Body Weight (IBW) across four peer-reviewed clinical formulas: Devine (1974), Robinson (1983), Miller (1983), and Hamwi (1964).",
    "sub": "Compare four established clinical height-based Ideal Body Weight (IBW) equations side by side.",
    "widget": f"""<div class="field-group"><div class="field-label">Biological Sex</div><div class="toggle-group"><button type="button" class="tg-btn on" id="iw-m" onclick="setIWGender('male')">Male</button><button type="button" class="tg-btn" id="iw-f" onclick="setIWGender('female')">Female</button></div></div>
<div class="field-group"><label class="field-label" for="iw-ht">Height <span>cm</span></label><input type="number" id="iw-ht" value="172" min="120" max="240" step="0.5"></div>
<button type="button" class="calc-btn" onclick="calcIdeal()">Calculate Ideal Weight</button>
<div class="result-panel on" id="iw-res"><div class="rp-main" id="iw-main">67.6 kg</div><div class="rp-sub">Mean across 4 clinical equations</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Robinson (1983)</div><div class="rp-item-v" id="iw-rob">66.7 kg</div></div>
  <div class="rp-item"><div class="rp-item-l">Miller (1983)</div><div class="rp-item-v" id="iw-mil">67.1 kg</div></div>
  <div class="rp-item"><div class="rp-item-l">Devine (1974)</div><div class="rp-item-v" id="iw-dev">67.7 kg</div></div>
  <div class="rp-item"><div class="rp-item-l">Hamwi (1964)</div><div class="rp-item-v" id="iw-ham">68.8 kg</div></div>
</div>{share_btns('Ideal Body Weight','iw-main','4-Formula Average')}</div>""",
    "info": """<div class="cv-info-title">About IBW Equations</div>
<div class="info-block"><h4>Clinical Origin</h4><p>Devine (1974) is the medical standard for weight-based medication dosing and ventilator tidal volume; Miller and Robinson refined it using actuarial longevity tables.</p></div>""",
    "definition": "Ideal Body Weight (IBW) equations estimate a reference adult weight from height above 5 feet (60 inches / 152.4 cm), originally created for clinical pharmacology and mortality-risk research.",
    "formula": "Devine Male: 50 + 2.3 × (in − 60) kg   |   Devine Female: 45.5 + 2.3 × (in − 60) kg",
    "example": "Worked example: At 172 cm (67.717 inches, or 7.717 inches over 5 ft), Male Devine IBW = 50 + 2.3 × 7.717 = 67.7 kg.",
    "table_title": "Comparison of the Four Standard Clinical IBW Formulas",
    "table_headers": ["Formula", "Male Baseline (at 5'0\")", "Male per inch > 5'", "Female Baseline (at 5'0\")", "Female per inch > 5'"],
    "table_rows": [
      ["Hamwi (1964)", "48.0 kg", "+2.70 kg", "45.5 kg", "+2.20 kg"],
      ["Devine (1974)", "50.0 kg", "+2.30 kg", "45.5 kg", "+2.30 kg"],
      ["Robinson (1983)", "52.0 kg", "+1.90 kg", "49.0 kg", "+1.70 kg"],
      ["Miller (1983)", "56.2 kg", "+1.41 kg", "53.1 kg", "+1.36 kg"]
    ],
    "faqs": [
      ("Why do the four formulas give slightly different weights?", "Devine and Hamwi have steeper slopes per inch (favoring taller frames), whereas Miller and Robinson align closer to BMI ~21–22 medians."),
      ("Does body frame size affect Ideal Body Weight?", "Clinicians traditionally allow ±10% around the Hamwi/Devine estimate for small vs large skeletal frame sizes."),
      ("What if someone is shorter than 5 feet (152.4 cm)?", "Linear inch-over-60 equations plateau at 5 feet; for heights under 152 cm, use the BMI healthy range (18.5–24.9 × height²) instead."),
      ("Should athletes aim for clinical IBW?", "Not necessarily—athletes with above-average lean mass should prioritize body fat percentage and performance markers.")
    ],
    "source": "Devine BJ (1974), Robinson JD (1983), Miller DR (1983), Hamwi GJ (1964)"
  },
  {
    "id": "water", "cat": "Health", "slug": "water-calculator",
    "h1": "Daily Water Intake Calculator",
    "title": "Water Intake Calculator — Daily Hydration Goal | CalcHive",
    "meta_desc": "Calculate your optimal daily water intake in liters, milliliters, and 250 ml glasses based on body weight, exercise intensity, and ambient climate.",
    "sub": "Determine daily fluid targets in liters and glasses adjusted for body mass, sweat rate, and heat.",
    "widget": f"""<div class="field-group"><label class="field-label" for="wat-wt">Body Weight <span>kg</span></label><input type="number" id="wat-wt" value="70" min="15" max="250" step="0.5"></div>
<div class="field-group"><label class="field-label" for="wat-act">Daily Exercise Level</label><select id="wat-act"><option value="0">Sedentary (minimal sweat)</option><option value="0.5" selected>Moderate (30–45 min workout)</option><option value="1.0">High (60+ min vigorous training)</option><option value="1.6">Endurance athlete (90+ min)</option></select></div>
<div class="field-group"><label class="field-label" for="wat-clim">Ambient Climate</label><select id="wat-clim"><option value="0">Cool / Temperate (&lt;22°C)</option><option value="0.4" selected>Warm (22–30°C)</option><option value="0.9">Hot / Humid (30–38°C)</option><option value="1.4">Extreme Heat (&gt;38°C)</option></select></div>
<button type="button" class="calc-btn" onclick="calcWater()">Calculate Hydration Target</button>
<div class="result-panel on" id="wat-res"><div class="rp-main" id="wat-main">2.90 L / day</div><div class="rp-sub">Recommended daily fluid intake</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">250 ml Glasses</div><div class="rp-item-v" id="wat-gl">12 glasses (250 ml)</div></div>
  <div class="rp-item"><div class="rp-item-l">In Milliliters</div><div class="rp-item-v" id="wat-ml">2,900 ml</div></div>
  <div class="rp-item"><div class="rp-item-l">Weight Baseline</div><div class="rp-item-v" id="wat-base">2.45 L</div></div>
  <div class="rp-item"><div class="rp-item-l">Sweat & Heat Adjustment</div><div class="rp-item-v" id="wat-extra">+0.45 L</div></div>
</div>{share_btns('Daily Water Intake','wat-main','Hydration')}</div>""",
    "info": """<div class="cv-info-title">Hydration Science</div>
<div class="info-block"><h4>Food Counts Too</h4><p>Roughly 20% of daily water comes from water-rich foods (fruit, vegetables, yogurt, soups); the remaining 80% comes from beverages.</p></div>""",
    "definition": "Daily hydration needs scale primarily with body mass (~35 ml per kilogram of body weight at rest) plus sweat replacement for physical exercise and warm or humid climates.",
    "formula": "Daily Water (L) = (Weight_kg × 0.035) + Exercise Allowance + Climate Allowance",
    "example": "Worked example: A 70 kg adult has a resting baseline of 70 × 0.035 = 2.45 L/day; adding moderate exercise and warm weather brings total target intake to ~2.90 L (12 standard 250 ml glasses).",
    "table_title": "Baseline Resting Water Intake by Body Weight (Before Exercise/Heat)",
    "table_headers": ["Body Weight", "Baseline Liters / Day", "In Milliliters", "250 ml Glasses"],
    "table_rows": [
      ["50 kg (110 lbs)", "1.75 L", "1,750 ml", "7 glasses"],
      ["65 kg (143 lbs)", "2.28 L", "2,275 ml", "9–10 glasses"],
      ["75 kg (165 lbs)", "2.63 L", "2,625 ml", "11 glasses"],
      ["90 kg (198 lbs)", "3.15 L", "3,150 ml", "13 glasses"]
    ],
    "faqs": [
      ("Is the '8 glasses a day' rule accurate for everyone?", "Eight 250 ml glasses (2.0 L) fits a sedentary 57 kg person in cool weather, but underestimates needs for larger or active adults in warm climates."),
      ("Do coffee and tea count toward daily hydration?", "Yes. Moderate caffeinated beverages contribute net positive fluid in habitual drinkers."),
      ("Can you drink too much plain water?", "Drinking several liters rapidly during endurance events without electrolytes can cause hyponatremia (low blood sodium); include electrolytes during prolonged heavy sweating."),
      ("What is the easiest real-time check for hydration?", "Pale straw-colored urine throughout the day reliably indicates adequate hydration.")
    ],
    "source": "EFSA & National Academies (IOM) Dietary Reference Intakes for Water"
  },
  {
    "id": "macro", "cat": "Health", "slug": "macro-calculator",
    "h1": "Macro Calculator (Protein, Carbs & Fats)",
    "title": "Macro Calculator — Protein, Carbs & Fat Grams | CalcHive",
    "meta_desc": "Calculate daily macronutrient targets in grams for fat loss (cut), maintenance, or lean muscle gain (bulk) using evidence-based g/kg protein targets.",
    "sub": "Split daily calories into optimal protein, carbohydrate, and fat grams based on body weight and goal.",
    "widget": f"""<div class="field-group"><label class="field-label" for="mac-goal">Fitness Goal</label><select id="mac-goal"><option value="cut">Fat Loss / Cut (−500 kcal, high protein)</option><option value="maintain" selected>Body Recomp / Maintain</option><option value="bulk">Lean Muscle Gain / Bulk (+300 kcal)</option></select></div>
<div class="field-group"><label class="field-label" for="mac-wt">Body Weight <span>kg</span></label><input type="number" id="mac-wt" value="72" min="30" max="220" step="0.5"></div>
<div class="field-group"><label class="field-label" for="mac-cals">Maintenance TDEE Calories <span>kcal</span></label><input type="number" id="mac-cals" value="2400" min="1000" max="7000" step="50"></div>
<button type="button" class="calc-btn" onclick="calcMacro()">Calculate Macros</button>
<div class="result-panel on" id="mac-res"><div class="rp-main" id="mac-main">2,400 kcal</div><div class="rp-sub" id="mac-sub">Daily maintenance split</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Protein (4 kcal/g)</div><div class="rp-item-v" id="mac-pro">115 g</div></div>
  <div class="rp-item"><div class="rp-item-l">Carbohydrates (4 kcal/g)</div><div class="rp-item-v" id="mac-carb">323 g</div></div>
  <div class="rp-item"><div class="rp-item-l">Dietary Fats (9 kcal/g)</div><div class="rp-item-v" id="mac-fat">72 g</div></div>
  <div class="rp-item"><div class="rp-item-l">Protein Density</div><div class="rp-item-v" id="mac-pkg">1.6 g/kg</div></div>
</div>
<div style="margin-top:1rem"><div style="height:12px;border-radius:6px;overflow:hidden;display:flex"><div id="mac-pb" style="background:var(--accent3);height:100%;width:19%"></div><div id="mac-cb" style="background:var(--accent2);height:100%;width:54%"></div><div id="mac-fb" style="background:var(--accent);height:100%;width:27%"></div></div><div style="display:flex;gap:1rem;margin-top:5px;font-size:11px"><span style="color:var(--accent3);font-weight:600">■ Protein</span><span style="color:var(--accent2);font-weight:600">■ Carbs</span><span style="color:var(--accent);font-weight:600">■ Fats</span></div></div>
{share_btns('Daily Macros','mac-main','Macro Split')}</div>""",
    "info": """<div class="cv-info-title">Atwater Energy Values</div>
<div class="info-block"><h4>Caloric Density</h4><ul><li>Protein: 4 kcal per gram</li><li>Carbohydrates: 4 kcal per gram</li><li>Fats: 9 kcal per gram</li></ul></div>
<div class="info-block"><h4>Why Protein Rises on a Cut</h4><p>Higher protein (2.0–2.2 g/kg) preserves lean muscle mass and increases satiety while in a calorie deficit.</p></div>""",
    "definition": "Macronutrient partitioning sets protein by body mass (1.6–2.2 g/kg), allocates ~25%–30% of total energy to essential dietary fats for hormone health, and fills remaining energy with carbohydrates to fuel training.",
    "formula": "Calories = (4 × Protein_g) + (4 × Carbs_g) + (9 × Fat_g)",
    "example": "Worked example: On a 1,900 kcal cut at 72 kg, protein is set to 2.2 g/kg = 158 g (632 kcal), fat at 27% = 57 g (513 kcal), and carbs take the remaining 755 kcal = 189 g.",
    "table_title": "Evidence-Based Protein & Calorie Targets by Goal",
    "table_headers": ["Goal", "Calorie Adjustment", "Protein Target", "Fat Share", "Carbohydrates"],
    "table_rows": [
      ["Fat Loss (Cut)", "TDEE − 500 kcal", "2.2 g / kg", "27% of kcal", "Remainder of kcal"],
      ["Maintenance", "100% of TDEE", "1.6 g / kg", "27% of kcal", "Remainder of kcal"],
      ["Lean Bulk", "TDEE + 300 kcal", "1.9 g / kg", "27% of kcal", "Remainder of kcal"]
    ],
    "faqs": [
      ("Why anchor protein to body weight instead of a fixed percentage?", "A fixed 30% protein split over-prescribes protein on 4,000 kcal bulks and under-prescribes it on 1,500 kcal cuts; g/kg scaling matches physiological muscle protein synthesis needs."),
      ("What if I have high body fat—should I use total weight or goal weight for protein?", "If body fat exceeds ~30%, using your target healthy weight or height-in-cm as grams of protein avoids overestimating protein requirements."),
      ("Is dietary fat below 20% of calories safe?", "Chronically dropping fat below 0.6 g/kg (~15%–20% of calories) can impair fat-soluble vitamin absorption (A, D, E, K) and endocrine function."),
      ("Do fiber calories count?", "Soluble fiber yields ~2 kcal/g; tracking total carbs consistently within ±5g is accurate enough for body composition.")
    ],
    "source": "International Society of Sports Nutrition (ISSN) Position Stand on Diets & Body Composition"
  },
  {
    "id": "pace", "cat": "Health", "slug": "pace-calculator",
    "h1": "Running Pace Calculator",
    "title": "Running Pace Calculator — Min/km & Race Splits | CalcHive",
    "meta_desc": "Calculate running pace in min/km and min/mile, speed in km/h, and finish times for 5K, 10K, Half Marathon (21.1 km), and Full Marathon (42.2 km).",
    "sub": "Convert between race finish time, min/km pace, min/mile pace, and km/h speed.",
    "widget": f"""<div class="field-group"><label class="field-label" for="pace-dist">Race Distance</label><select id="pace-dist" onchange="document.getElementById('pace-cust-f').style.display=this.value==='custom'?'':'none';calcPace()"><option value="5">5K (5.0 km)</option><option value="10" selected>10K (10.0 km)</option><option value="21.0975">Half Marathon (21.1 km)</option><option value="42.195">Full Marathon (42.2 km)</option><option value="custom">Custom Distance (km)</option></select></div>
<div class="field-group" id="pace-cust-f" style="display:none"><label class="field-label" for="pace-cust">Custom Distance <span>km</span></label><input type="number" id="pace-cust" value="15" min="0.1" step="0.1"></div>
<div class="field-group"><div class="field-label">Input Mode</div><div class="toggle-group"><button type="button" class="tg-btn on" id="pace-mt" onclick="setPaceMode('time')">From Finish Time</button><button type="button" class="tg-btn" id="pace-mp" onclick="setPaceMode('pace')">From Target Pace</button></div></div>
<div id="pace-time-f"><div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:8px" class="field-group"><div><label class="field-label" for="pace-h">Hours</label><input type="number" id="pace-h" value="0" min="0"></div><div><label class="field-label" for="pace-m">Minutes</label><input type="number" id="pace-m" value="52" min="0" max="59"></div><div><label class="field-label" for="pace-s">Seconds</label><input type="number" id="pace-s" value="30" min="0" max="59"></div></div></div>
<div id="pace-pace-f" style="display:none"><div style="display:grid;grid-template-columns:1fr 1fr;gap:8px" class="field-group"><div><label class="field-label" for="pace-pm">Min / km</label><input type="number" id="pace-pm" value="5" min="1"></div><div><label class="field-label" for="pace-ps">Sec / km</label><input type="number" id="pace-ps" value="15" min="0" max="59"></div></div></div>
<button type="button" class="calc-btn" onclick="calcPace()">Calculate Pace & Splits</button>
<div class="result-panel on" id="pace-res"><div class="rp-main" id="pace-main">5:15 /km</div><div class="rp-sub" id="pace-sub">0h 52m 30s total for 10 km</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Metric Pace</div><div class="rp-item-v" id="pace-pkm">5:15 min/km</div></div>
  <div class="rp-item"><div class="rp-item-l">Imperial Pace</div><div class="rp-item-v" id="pace-pmi">8:27 min/mi</div></div>
  <div class="rp-item"><div class="rp-item-l">Average Speed</div><div class="rp-item-v" id="pace-spd">11.43 km/h</div></div>
  <div class="rp-item"><div class="rp-item-l">Finish Time</div><div class="rp-item-v" id="pace-fin">0h 52m 30s</div></div>
</div>{share_btns('Running Pace','pace-main','Race Pace')}</div>""",
    "info": """<div class="cv-info-title">Exact Race Distances</div>
<div class="info-block"><ul><li>5K: 5.000 km (3.107 mi)</li><li>10K: 10.000 km (6.214 mi)</li><li>Half Marathon: 21.0975 km (13.109 mi)</li><li>Marathon: 42.195 km (26.219 mi)</li></ul></div>""",
    "definition": "Running pace is the time required to cover one unit of distance (minutes per kilometer or minutes per mile), equal to total elapsed seconds divided by race distance.",
    "formula": "Pace (sec/km) = Total Seconds ÷ Distance_km   |   Pace (/mi) = Pace (/km) × 1.609344",
    "example": "Worked example: Finishing a 10K in 50:00 (3,000 seconds) averages 300 sec/km = 5:00 min/km (8:03 min/mile) at 12.0 km/h.",
    "table_title": "Common Race Finish Times by Even Split Pace",
    "table_headers": ["Pace (min/km)", "Pace (min/mi)", "5K Finish", "10K Finish", "Half Marathon", "Full Marathon"],
    "table_rows": [
      ["4:15 /km", "6:50 /mi", "21:15", "42:30", "1:29:40", "2:59:20"],
      ["5:00 /km", "8:03 /mi", "25:00", "50:00", "1:45:29", "3:30:59"],
      ["5:41 /km", "9:09 /mi", "28:25", "56:50", "1:59:55", "3:59:50"],
      ["6:30 /km", "10:28 /mi", "32:30", "1:05:00", "2:17:08", "4:34:16"]
    ],
    "faqs": [
      ("What pace breaks a 4-hour marathon?", "You need an average pace of 5:41 per kilometer (9:09 per mile) across all 42.195 kilometers."),
      ("What pace breaks a 2-hour half marathon?", "An even pace of 5:41 per kilometer (9:09 per mile) finishes 21.0975 km in 1:59:55."),
      ("Why did this calculator use 42.195 km instead of 42.2 km?", "World Athletics defines the official marathon as exactly 42.195 km (26 miles, 385 yards); rounding to 42.2 km skews finish times by several seconds."),
      ("Can I extrapolate my 5K pace directly to a marathon?", "No—aerobic fatigue slows sustainable pace by ~4.5%–6% each time race distance doubles (Riegel's endurance formula: T2 = T1 × (D2/D1)^1.06).")
    ],
    "source": "World Athletics Official Road Race Distance Standards"
  },
  {
    "id": "gpa", "cat": "Student", "slug": "gpa-calculator",
    "h1": "GPA Calculator (4.0 & 10-Point)",
    "title": "GPA Calculator — 4.0 & 10.0 Scale Semester GPA | CalcHive",
    "meta_desc": "Calculate your credit-weighted semester or cumulative GPA on a 4.0 US scale or 10-point university SGPA scale with unlimited courses.",
    "sub": "Compute credit-weighted Grade Point Average on 4.0 or 10-point academic scales.",
    "widget": f"""<div class="field-group"><div class="field-label">Grading Scale</div><div class="toggle-group"><button type="button" class="tg-btn on" id="gpa-s4" onclick="setGPAScale(4)">4.0 Scale (US / Global)</button><button type="button" class="tg-btn" id="gpa-s10" onclick="setGPAScale(10)">10-Point SGPA</button></div></div>
<div style="display:grid;grid-template-columns:1fr 90px 80px;gap:6px;margin-bottom:5px;font-size:10.5px;font-weight:700;color:var(--ink3);text-transform:uppercase"><div>Course</div><div>Grade Pts</div><div>Credits</div></div>
<div id="gpa-rows"></div>
<button type="button" onclick="addGPARow()" style="font-size:12px;font-weight:700;color:var(--accent);background:none;border:none;cursor:pointer;padding:4px 0;margin-bottom:8px;font-family:var(--font-sans)">+ Add another course</button>
<button type="button" class="calc-btn" onclick="calcGPA()">Calculate Weighted GPA</button>
<div class="result-panel on" id="gpa-res"><div class="rp-main" id="gpa-main">3.77 / 4.0</div><div class="rp-sub" id="gpa-grade">Closest letter grade: A-</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Total Credits</div><div class="rp-item-v" id="gpa-cr">14</div></div>
  <div class="rp-item"><div class="rp-item-l">Closest Letter</div><div class="rp-item-v" id="gpa-let">A-</div></div>
</div>{share_btns('Weighted GPA','gpa-main','GPA Calculator')}</div>""",
    "info": """<div class="cv-info-title">Standard 4.0 Points</div>
<div class="info-block"><ul><li>A / A+ = 4.0 · A− = 3.7</li><li>B+ = 3.3 · B = 3.0 · B− = 2.7</li><li>C+ = 2.3 · C = 2.0 · D = 1.0 · F = 0.0</li></ul></div>""",
    "definition": "A credit-weighted Grade Point Average (GPA) multiplies each course's numeric grade points by its credit hours, sums those quality points, and divides by total attempted credits.",
    "formula": "GPA = Σ (Course Grade Points × Course Credits) ÷ Σ Course Credits",
    "example": "Worked example: Earning 4.0 in a 4-credit CS course (16 pts) and 3.0 in a 2-credit elective (6 pts) gives 22 quality points ÷ 6 credits = 3.67 GPA (higher than an unweighted 3.50 average).",
    "table_title": "Standard 4.0 US Letter-to-Grade-Point Reference",
    "table_headers": ["Letter Grade", "4.0 Scale Points", "Typical Percentage Band", "10-Point UGC Equivalent"],
    "table_rows": [
      ["A / A+", "4.0", "93% – 100%", "10 (O — Outstanding)"],
      ["A−", "3.7", "90% – 92%", "9 (A+ — Excellent)"],
      ["B+", "3.3", "87% – 89%", "8 (A — Very Good)"],
      ["B", "3.0", "83% – 86%", "7 (B+ — Good)"],
      ["C", "2.0", "73% – 76%", "6 (B — Above Average)"],
      ["D / F", "1.0 / 0.0", "Below 65%", "4 / 0 (Pass / Fail)"]
    ],
    "faqs": [
      ("What is the difference between unweighted and weighted high school GPA?", "Unweighted GPA caps all courses at 4.0, whereas weighted high school GPA adds +0.5 for Honors and +1.0 for AP/IB courses (up to 5.0)."),
      ("Do Pass/Fail courses affect GPA?", "A 'Pass' awards credit hours toward graduation without adding quality points or credits to the GPA denominator; a 'Fail' usually counts as 0.0."),
      ("How do I combine my previous cumulative GPA with this semester?", "Add one row where 'Course' is 'Prior Credits', 'Grade Pts' is your current cumulative GPA, and 'Credits' is your total completed credits so far."),
      ("Should I convert my 10-point Indian CGPA directly to 4.0 by dividing by 2.5?", "Never divide by 2.5—most US admissions offices and WES map Indian First Class (7.5–8.5+ CGPA) much higher (3.3–3.8+ on 4.0).")
    ],
    "source": "AACRAO / Standard Credit-Hour Quality Point Weighting"
  },
  {
    "id": "cgpa", "cat": "Student", "slug": "cgpa-calculator",
    "h1": "CGPA to Percentage Calculator",
    "title": "CGPA to Percentage Calculator — CBSE, VTU & MU | CalcHive",
    "meta_desc": "Convert 10-point or 5-point CGPA into exact marks percentage using official CBSE (×9.5), UGC (×10), VTU, and Mumbai University conversion formulas.",
    "sub": "Convert CGPA to percentage marks using official Indian board and university formulas.",
    "widget": f"""<div class="field-group"><label class="field-label" for="cgpa-v">Your Cumulative CGPA</label><input type="number" id="cgpa-v" value="8.4" min="0.1" max="10" step="0.01"></div>
<div class="field-group"><label class="field-label" for="cgpa-f">Board / University Formula</label><select id="cgpa-f" onchange="calcCGPA()"><option value="9.5" selected>CBSE (CGPA × 9.5)</option><option value="10">Anna University, or Delhi from 2022 (CGPA × 10)</option><option value="du">Delhi before 2022 (CGPA × 9.5)</option><option value="vtu22">VTU 2021 and 2022 schemes (CGPA × 10)</option><option value="vtu">VTU 2015–2018 schemes, or MAKAUT ((CGPA − 0.75) × 10)</option><option value="gtu">GTU ((CGPA − 0.5) × 10)</option><option value="mumbai">Mumbai before 2026 (7.1 × CGPA + 11)</option><option value="mumbai-eng">Mumbai engineering before 2026</option><option value="20">5-Point Scale (CGPA × 20)</option></select></div>
<button type="button" class="calc-btn" onclick="calcCGPA()">Convert to Percentage</button>
<div class="result-panel on" id="cgpa-res"><div class="rp-main" id="cgpa-main">79.80%</div><div class="rp-sub" id="cgpa-grade">Usually First Class with Distinction</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Input CGPA</div><div class="rp-item-v" id="cgpa-inp">8.40 / 10</div></div>
  <div class="rp-item"><div class="rp-item-l">Equivalent Marks</div><div class="rp-item-v" id="cgpa-pct">79.80%</div></div>
</div>{share_btns('CGPA Percentage','cgpa-main','CGPA Converter')}</div>""",
    "info": """<div class="cv-info-title">Why × 9.5 in CBSE?</div>
<div class="info-block"><p>CBSE analyzed 5 years of board results and found that students scoring in the top A1 grade (91–100 marks, 10 grade points) had an empirical mean of 95 marks—establishing 95 ÷ 10 = 9.5 as the official multiplier.</p></div>""",
    "definition": "CGPA-to-percentage conversion translates a 10-point Cumulative Grade Point Average into equivalent percentage marks using the specific linear formula mandated by your examining board or university.",
    "formula": "CBSE: % = CGPA × 9.5   |   VTU: % = (CGPA − 0.75) × 10   |   GTU: % = (CGPA − 0.5) × 10   |   Mumbai Univ: % = (7.1 × CGPA) + 11",
    "example": "Worked example: An 8.40 CGPA equals 79.80% under CBSE (8.4 × 9.5), 84.00% under UGC/DU (8.4 × 10), 76.50% under VTU ((8.4 − 0.75) × 10), 79.00% under GTU ((8.4 − 0.5) × 10), and 70.64% under Mumbai University.",
    "table_title": "Official University CGPA-to-Percentage Conversion Reference Table",
    "table_headers": ["CGPA (10-pt)", "CBSE (× 9.5)", "UGC / DU (× 10)", "VTU ((C−0.75)×10)", "GTU ((C−0.5)×10)", "Mumbai Univ (7.1C+11)"],
    "table_rows": [
      ["6.5", "61.75%", "65.00%", "57.50%", "60.00%", "57.15%"],
      ["7.0", "66.50%", "70.00%", "62.50%", "65.00%", "60.70%"],
      ["7.5", "71.25%", "75.00%", "67.50%", "70.00%", "64.25%"],
      ["8.0", "76.00%", "80.00%", "72.50%", "75.00%", "67.80%"],
      ["8.5", "80.75%", "85.00%", "77.50%", "80.00%", "71.35%"],
      ["9.0", "85.50%", "90.00%", "82.50%", "85.00%", "74.90%"],
      ["9.5", "90.25%", "95.00%", "87.50%", "90.00%", "78.45%"]
    ],
    "faqs": [
      ("Which formula should I use for CAT, GATE, or PSU job forms?", "Use the formula your own university gives, usually on the back of the transcript or in a circular. If it doesn't give one, follow the instructions on the form, or ask your university for a conversion certificate."),
      ("Why can CBSE × 9.5 never reach 100%?", "Because a perfect 10.0 CGPA represents the 91–100 marks band whose midpoint is 95%, capping converted percentage at 95.0%."),
      ("What is First Class with Distinction in CGPA?", "It depends on the university. At GTU it starts at a CGPA of 7.1, with First Class from 6.5 and Second Class from 5.5. At VTU it starts at 70%, with First Class from 60%. Many others use 75% for distinction."),
      ("How do I convert percentage back to 10-point CGPA?", "Divide your percentage by 9.5 (for CBSE) or by 10 (for UGC 10-point scales).")
    ],
    "source": "CBSE Circular, UGC CBCS Guidelines, VTU, GTU & University of Mumbai Ordinances"
  },
  {
    "id": "percent", "cat": "Student", "slug": "percent-calculator",
    "h1": "Percentage Calculator",
    "title": "Percentage Calculator — % Change, Markup & More | CalcHive",
    "meta_desc": "Solve all 4 percentage formulas instantly: What is X% of Y, X is what % of Y, percentage increase/decrease between two numbers, and adding X%.",
    "sub": "Four-in-one percentage solver for proportions, percentage change, discounts, and markups.",
    "widget": f"""<div class="field-group"><label class="field-label" for="pct-mode">Calculation Type</label><select id="pct-mode" onchange="renderPctMode()"><option value="of">1. What is X% of Y?</option><option value="is">2. X is what % of Y?</option><option value="change">3. Percentage change from Old to New</option><option value="increase">4. Increase / Markup X by Y%</option></select></div>
<div id="pct-fields"></div>
<button type="button" class="calc-btn" onclick="calcPct()">Calculate Percentage</button>
<div class="result-panel on" id="pct-res"><div class="rp-main" id="pct-main">45</div><div class="rp-sub" id="pct-sub">18% of 250 = 45</div>{share_btns('Percentage Result','pct-main','Percentage')}</div>""",
    "info": """<div class="cv-info-title">Mental Math Shortcut</div>
<div class="info-block"><h4>Percentages Are Reversible!</h4><p><strong>X% of Y always equals Y% of X.</strong> Need 16% of 50? Flip it to 50% of 16 = 8 in one second!</p></div>""",
    "definition": "A percentage expresses a dimensionless ratio as parts per hundred ('per centum'). Different everyday problems require distinct denominators—especially distinguishing percentage of a total from percentage change over time.",
    "formula": "X% of Y = (X/100)×Y   |   % Change = ((New − Old) ÷ |Old|) × 100",
    "example": "Worked example: Rising from 120 to 156 is a gain of +36; dividing 36 by the original value 120 gives +30.00% change.",
    "table_title": "All Four Core Percentage Formulas & Real Examples",
    "table_headers": ["Problem Type", "Formula", "Sample Input", "Exact Output"],
    "table_rows": [
      ["Find X% of Y", "(X ÷ 100) × Y", "18% of 250", "45"],
      ["X is what % of Y?", "(X ÷ Y) × 100", "45 out of 180", "25.00%"],
      ["Percentage Change", "((New − Old) ÷ |Old|) × 100", "From 80 to 100", "+25.00%"],
      ["Reverse Drop Trap", "((New − Old) ÷ |Old|) × 100", "From 100 down to 80", "−20.00% (needs +25% to recover!)"]
    ],
    "faqs": [
      ("Why doesn't a 20% loss followed by a 20% gain get me back to 100?", "20% off 100 drops you to 80; a 20% gain on 80 only adds 16, leaving you at 96. Recovering from a 20% drop requires a +25% gain."),
      ("What is the difference between percentage change and percentage points?", "Moving an interest rate from 4% to 6% is a +2 percentage-point (200 bps) increase, but a +50% relative percentage increase."),
      ("How do I calculate pre-tax price from a GST/VAT-inclusive bill?", "Divide the tax-inclusive total by (1 + tax_rate/100). For an 18% GST bill of 1,180, pre-tax price = 1,180 ÷ 1.18 = 1,000."),
      ("Is X% of Y really always equal to Y% of X?", "Yes, because multiplication is commutative: (X/100)×Y = (X×Y)/100 = (Y/100)×X.")
    ],
    "source": "Standard Arithmetic Ratio & Relative Change Identities"
  },
  {
    "id": "num2words", "cat": "Student", "slug": "num2words-calculator",
    "h1": "Number to Words Converter",
    "title": "Number to Words Converter — Lakh, Crore & Million | CalcHive",
    "meta_desc": "Convert any number into English words instantly in both Indian (Lakh / Crore) and International (Million / Billion) cheque-writing formats.",
    "sub": "Spell out numbers accurately for bank cheques, invoices, and legal agreements.",
    "widget": f"""<div class="field-group"><label class="field-label" for="n2w-num">Enter Number</label><input type="number" id="n2w-num" value="125400" min="0" max="999999999999" step="any" oninput="liveN2W()"></div>
<div class="field-group"><div class="field-label">Numbering System</div><div class="toggle-group"><button type="button" class="tg-btn on" id="n2w-ind" onclick="setN2WFmt('indian')">Indian (Lakh / Crore)</button><button type="button" class="tg-btn" id="n2w-int" onclick="setN2WFmt('intl')">International (Million / Billion)</button></div></div>
<div class="result-panel on" id="n2w-res" style="display:block;margin-top:1rem">
  <div id="n2w-main" style="font-family:var(--font-serif);font-size:20px;font-weight:700;color:var(--ink);line-height:1.45">One lakh twenty-five thousand four hundred</div>
  <div id="n2w-cheque" style="font-size:12.5px;color:var(--ink2);margin-top:.55rem;font-style:italic"></div>
  {share_btns('Number in Words','n2w-main','Cheque Format')}
</div>""",
    "info": """<div class="cv-info-title">Cheque Safety Tip</div>
<div class="info-block"><p>Always append <strong>"Only"</strong> immediately after the spelled-out amount on physical cheques so no additional words can be fraudulently appended.</p></div>""",
    "definition": "Number-to-words conversion maps positional digits into English cardinal words using either 3-2-2 Indian grouping (Thousand, Lakh, Crore) or 3-3-3 International grouping (Thousand, Million, Billion).",
    "formula": "1 Lakh = 1,00,000 (10^5)   |   1 Million = 1,000,000 (10^6)   |   1 Crore = 1,00,00,000 (10^7)",
    "example": "Worked example: 1,25,400 reads 'One lakh twenty-five thousand four hundred' in the Indian system and 'One hundred and twenty-five thousand four hundred' internationally.",
    "table_title": "Indian vs International Place-Value Equivalence Table",
    "table_headers": ["Power of 10", "Indian Format", "Indian Name", "International Format", "International Name"],
    "table_rows": [
      ["10^5", "1,00,000", "1 Lakh", "100,000", "One Hundred Thousand"],
      ["10^6", "10,00,000", "10 Lakhs", "1,000,000", "1 Million"],
      ["10^7", "1,00,00,000", "1 Crore", "10,000,000", "10 Million"],
      ["10^8", "10,00,00,000", "10 Crores", "100,000,000", "100 Million"],
      ["10^9", "100,00,00,000", "100 Crores (1 Arab)", "1,000,000,000", "1 Billion"]
    ],
    "faqs": [
      ("How many lakhs make 1 million?", "Exactly 10 lakhs equal 1 million (1,000,000)."),
      ("How many crores make 1 billion?", "Exactly 100 crores equal 1 billion (1,000,000,000)."),
      ("What happens if words and figures differ on a bank cheque?", "Under Section 18 of the Negotiable Instruments Act, the amount stated in words is the legally binding amount."),
      ("Should numbers like 25 be hyphenated?", "Standard English style hyphenates compound numbers from twenty-one through ninety-nine.")
    ],
    "source": "Reserve Bank of India Cheque Standards & ISO Positional Numbering"
  },
  {
    "id": "love", "cat": "Fun", "slug": "love-calculator",
    "h1": "Love Compatibility Calculator",
    "title": "Love Calculator — Fun Name Compatibility | CalcHive",
    "meta_desc": "Test playful name compatibility with our deterministic, order-independent Love Calculator and share the lighthearted score with your partner.",
    "sub": "Enter two names for a lighthearted, order-independent compatibility score—strictly for entertainment!",
    "widget": f"""<div class="field-group"><label class="field-label" for="love-n1">First Name</label><input type="text" id="love-n1" value="Maya" placeholder="Enter first name"></div>
<div class="field-group"><label class="field-label" for="love-n2">Second Name</label><input type="text" id="love-n2" value="Liam" placeholder="Enter second name"></div>
<button type="button" class="calc-btn" onclick="calcLove()">Calculate Compatibility</button>
<div class="result-panel on" id="love-res"><div class="rp-main" id="love-main" style="color:var(--accent)">62%</div><div class="rp-sub" id="love-msg">Playful opposites — keeps life interesting!</div>
<div style="margin-top:1rem;height:12px;border-radius:6px;background:var(--border);overflow:hidden"><div id="love-bar" style="height:100%;background:var(--accent);border-radius:6px;width:62%"></div></div>
<div class="rp-grid"><div class="rp-item"><div class="rp-item-l">Match Score</div><div class="rp-item-v" id="love-score">62%</div></div><div class="rp-item"><div class="rp-item-l">Playful Verdict</div><div class="rp-item-v" id="love-verdict">Spark Potential</div></div></div>
{share_btns('Love Compatibility','love-main','Just for Fun')}</div>""",
    "info": """<div class="cv-info-title">Entertainment Note</div>
<div class="info-block"><p>Names are sorted alphabetically before hashing so "Maya + Liam" and "Liam + Maya" always produce the exact same score. Real relationship health rests on trust, empathy, and communication!</p></div>""",
    "definition": "A name love calculator is a classic party-game algorithm that hashes the characters of two normalized names into a deterministic percentage for lighthearted social sharing.",
    "formula": "Pair = sort(lower(Name1), lower(Name2))   |   Score = 56 + (|DJB2Hash(Pair)| mod 41)",
    "example": "Worked example: Because both names are sorted alphabetically prior to character hashing, swapping who types their name first never alters your pair's playful score.",
    "table_title": "Playful Score Brackets",
    "table_headers": ["Score Range", "Verdict Label", "Real-World Takeaway"],
    "table_rows": [
      ["90% – 96%", "Soulmates", "Fun icebreaker — celebrate shared values"],
      ["78% – 89%", "Great Match", "Strong conversational spark"],
      ["66% – 77%", "Good Match", "Curiosity and active listening win"],
      ["56% – 65%", "Spark Potential", "Complementary strengths"]
    ],
    "faqs": [
      ("Does swapping Name 1 and Name 2 change the score?", "No—we sort both names alphabetically first so the result is 100% symmetric."),
      ("Are the names stored anywhere?", "Never. Calculation runs locally in JavaScript in your browser."),
      ("Is there any scientific validity to name compatibility?", "None at all—psychologists find relationship satisfaction is driven by emotional responsiveness, conflict repair, and shared goals."),
      ("Want a habit-based comparison instead?", "Try our 5-question Couple Compatibility Quiz to compare real lifestyle preferences.")
    ],
    "source": "Deterministic Symmetric Character Hash (Entertainment Only)"
  },
  {
    "id": "lucky", "cat": "Fun", "slug": "lucky-calculator",
    "h1": "Life Path & Numerology Calculator",
    "title": "Life Path Number Calculator — Numerology | CalcHive",
    "meta_desc": "Calculate your Pythagorean Life Path Number (1–9 and Master Numbers 11, 22, 33), Destiny Name Number, and traditional color association.",
    "sub": "Compute your birth-date Life Path Number (preserving Master Numbers 11, 22, 33) and Pythagorean Name Number.",
    "widget": f"""<div class="field-group"><label class="field-label" for="lk-name">Full Name</label><input type="text" id="lk-name" value="Alex Rivera"></div>
<div class="field-group"><label class="field-label" for="lk-dob">Date of Birth</label><input type="date" id="lk-dob" value="1994-11-18"></div>
<button type="button" class="calc-btn" onclick="calcLucky()">Calculate Life Path</button>
<div class="result-panel on" id="lk-res"><div class="rp-main" id="lk-main" style="color:var(--accent)">Life Path 7</div><div class="rp-sub" id="lk-desc">Analytical Seeker</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Life Path Number</div><div class="rp-item-v" id="lk-life">7</div></div>
  <div class="rp-item"><div class="rp-item-l">Expression / Name #</div><div class="rp-item-v" id="lk-namenum">7</div></div>
  <div class="rp-item"><div class="rp-item-l">Combined Lucky #</div><div class="rp-item-v" id="lk-lucky">5</div></div>
  <div class="rp-item"><div class="rp-item-l">Color Motif</div><div class="rp-item-v" id="lk-colour">Sky Blue</div></div>
</div>{share_btns('Life Path','lk-main','Numerology')}</div>""",
    "info": """<div class="cv-info-title">Pythagorean Cipher</div>
<div class="info-block"><p>Letters map cyclically 1–9 (A=1, B=2 … I=9, J=1 … Z=8), and birth-date digits undergo digital-root reduction while preserving Master Numbers 11, 22, and 33.</p></div>""",
    "definition": "In Western Pythagorean numerology, the Life Path Number is the digital root of your Gregorian birth date (reduced to 1–9 or Master Numbers 11, 22, 33), while the Expression Number reduces the letter values of your name.",
    "formula": "Digital Root(YYYYMMDD) → 1..9 or {11, 22, 33}   |   Letter Value = ((CharCode − 65) mod 9) + 1",
    "example": "Worked example: Birth date 1994-11-18 sums digits 1+9+9+4+1+1+1+8 = 34 → 3 + 4 = Life Path 7.",
    "table_title": "Pythagorean Letter-to-Number Mapping Table",
    "table_headers": ["1", "2", "3", "4", "5", "6", "7", "8", "9"],
    "table_rows": [
      ["A", "B", "C", "D", "E", "F", "G", "H", "I"],
      ["J", "K", "L", "M", "N", "O", "P", "Q", "R"],
      ["S", "T", "U", "V", "W", "X", "Y", "Z", "—"]
    ],
    "faqs": [
      ("What are Master Numbers 11, 22, and 33?", "In traditional numerology, double-digit totals of 11, 22, and 33 are not reduced further to 2, 4, or 6 because they carry distinct symbolic archetypes."),
      ("Should I enter my birth certificate name or everyday nickname?", "Traditional practitioners use the full birth-certificate name for Expression Number and everyday name for 'Minor Expression'."),
      ("Is numerology scientific?", "No—numerology is a symbolic folkloric tradition based on modular arithmetic (mod 9) and is intended purely for entertainment."),
      ("Why does summing digits equal modulo 9?", "In base-10 arithmetic, 10 ≡ 1 (mod 9), so repeatedly summing digits computes n mod 9 (mapping multiples of 9 to 9).")
    ],
    "source": "Traditional Western Pythagorean Numerology (Entertainment Only)"
  },
  {
    "id": "zodiac", "cat": "Fun", "slug": "zodiac-calculator",
    "h1": "Zodiac Sign & Birth Chart Calculator",
    "title": "Zodiac Sign Calculator — Sun & Chinese Zodiac | CalcHive",
    "meta_desc": "Find your Western Tropical Sun Sign, approximate Moon Sign, Chinese Zodiac animal, classical element, and ruling planet from your birth date.",
    "sub": "Look up your Tropical Sun Sign, Chinese Zodiac animal, element, and approximate lunar sign.",
    "widget": f"""<div class="field-group"><label class="field-label" for="zod-dob">Date of Birth</label><input type="date" id="zod-dob" value="1996-08-04"></div>
<div class="field-group"><label class="field-label" for="zod-hr">Birth Hour (optional, for approx. Moon Sign)</label><select id="zod-hr"><option value="-1">Unknown birth time</option><option value="6">06:00 AM</option><option value="12" selected>12:00 PM (Noon)</option><option value="18">06:00 PM</option><option value="23">11:00 PM</option></select></div>
<button type="button" class="calc-btn" onclick="calcZodiac()">Reveal Zodiac Profile</button>
<div class="result-panel on" id="zod-res"><div class="rp-main" id="zod-main">♌ Leo</div><div class="rp-sub" id="zod-sub">Jul 23 – Aug 22 · Fire Element</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Sun Sign</div><div class="rp-item-v" id="zod-sun">♌ Leo</div></div>
  <div class="rp-item"><div class="rp-item-l">Moon Sign</div><div class="rp-item-v" id="zod-moon">♈ Aries (approx)</div></div>
  <div class="rp-item"><div class="rp-item-l">Chinese Zodiac</div><div class="rp-item-v" id="zod-chin">Rat</div></div>
  <div class="rp-item"><div class="rp-item-l">Classical Element</div><div class="rp-item-v" id="zod-elem">Fire</div></div>
  <div class="rp-item"><div class="rp-item-l">Ruling Body</div><div class="rp-item-v" id="zod-plan">Sun</div></div>
  <div class="rp-item"><div class="rp-item-l">Life Path</div><div class="rp-item-v" id="zod-life">1</div></div>
</div>
<div style="margin-top:1rem;background:var(--surface);border-radius:var(--radius-sm);padding:.85rem 1rem;border:1px solid var(--border)" id="zod-traits"></div>
{share_btns('Zodiac Sign','zod-main','Astrology Profile')}</div>""",
    "info": """<div class="cv-info-title">Tropical Zodiac Dates</div>
<div class="info-block"><p>Western astrology divides the 360° ecliptic into twelve 30° sectors anchored to the March vernal equinox (0° Aries).</p></div>""",
    "definition": "Your Western Sun Sign reflects which of the twelve 30° tropical ecliptic segments the Sun occupied on your calendar date of birth, grouped into four classical elements: Fire, Earth, Air, and Water.",
    "formula": "Tropical Ecliptic = 12 Signs × 30°   |   Mean Moon Motion ≈ 13.18° / day (~2.25 days per sign)",
    "example": "Worked example: August 4 falls inside July 23 – August 22, placing the Sun in Leo (Fire element, ruled by the Sun).",
    "table_title": "Complete 12 Tropical Zodiac Signs, Dates & Elements",
    "table_headers": ["Zodiac Sign", "Date Window", "Element", "Ruler"],
    "table_rows": [
      ["♈ Aries / ♉ Taurus / ♊ Gemini", "Mar 21–Apr 19 / Apr 20–May 20 / May 21–Jun 20", "Fire / Earth / Air", "Mars / Venus / Mercury"],
      ["♋ Cancer / ♌ Leo / ♍ Virgo", "Jun 21–Jul 22 / Jul 23–Aug 22 / Aug 23–Sep 22", "Water / Fire / Earth", "Moon / Sun / Mercury"],
      ["♎ Libra / ♏ Scorpio / ♐ Sagittarius", "Sep 23–Oct 22 / Oct 23–Nov 21 / Nov 22–Dec 21", "Air / Water / Fire", "Venus / Pluto / Jupiter"],
      ["♑ Capricorn / ♒ Aquarius / ♓ Pisces", "Dec 22–Jan 19 / Jan 20–Feb 18 / Feb 19–Mar 20", "Earth / Air / Water", "Saturn / Uranus / Neptune"]
    ],
    "faqs": [
      ("What if I was born on a cusp day (e.g., 19th–23rd of a month)?", "Exact Sun ingress shifts by a few hours across leap-year cycles; births on cusp dates depend on birth hour and timezone."),
      ("Why does Vedic (Jyotish) astrology show a different sign?", "Vedic astrology uses the Sidereal zodiac adjusted for axial precession (~24° lahiri ayanamsa), shifting most dates back by roughly one sign."),
      ("When does the Chinese Zodiac year actually change?", "The lunar New Year falls between Jan 21 and Feb 20; births in January/early February belong to the prior lunar animal year."),
      ("Why does Moon sign require birth hour?", "The Moon moves ~13.2° per day and crosses sign boundaries roughly every 54 hours.")
    ],
    "source": "Tropical Ecliptic Calendar & J2000 Mean Lunar Longitude (Entertainment Only)"
  },
  {
    "id": "wyr", "cat": "Fun", "slug": "wyr-calculator",
    "h1": "Couple Compatibility Quiz",
    "title": "Couple Compatibility Quiz — 5 Lifestyle Questions | CalcHive",
    "meta_desc": "Compare daily habits, conflict style, travel preferences, and money mindset side-by-side with our 5-question Couple Compatibility Quiz.",
    "sub": "Compare two partners across five everyday lifestyle dimensions side by side.",
    "widget": f"""<div id="wyr-qs"></div>
<button type="button" class="calc-btn" onclick="calcWYR()">Update Compatibility Score</button>
<div class="result-panel on" id="wyr-res"><div class="rp-main" id="wyr-main" style="color:var(--accent)">80%</div><div class="rp-sub" id="wyr-msg">Highly aligned lifestyle & communication!</div>
<div style="margin-top:1rem;height:12px;border-radius:6px;background:var(--border);overflow:hidden"><div id="wyr-bar" style="height:100%;background:var(--accent);border-radius:6px;width:80%"></div></div>
<div class="rp-grid"><div class="rp-item"><div class="rp-item-l">Aligned Habits</div><div class="rp-item-v" id="wyr-matches">4 of 5</div></div><div class="rp-item"><div class="rp-item-l">Alignment Score</div><div class="rp-item-v" id="wyr-score">80%</div></div></div>
{share_btns('Lifestyle Alignment','wyr-main','Couple Quiz')}</div>""",
    "info": """<div class="cv-info-title">Why These 5 Dimensions?</div>
<div class="info-block"><p>Social energy, chronotype, novelty seeking, conflict repair timing, and saving-vs-spending habits are the five everyday friction points couples navigate most often.</p></div>""",
    "definition": "This 5-question side-by-side quiz measures lifestyle overlap across social energy, sleep chronotype, travel planning, conflict processing, and financial priorities.",
    "formula": "Alignment (%) = (Matching Dimensions ÷ 5) × 100",
    "example": "Worked example: Agreeing on 4 out of 5 dimensions yields 80% alignment while highlighting the 1 dimension where explicit compromise helps.",
    "table_title": "Five Core Couple Lifestyle Dimensions",
    "table_headers": ["Dimension", "Why It Matters", "Healthy Compromise Tip"],
    "table_rows": [
      ["Social Recharge", "Introvert vs extrovert weekend energy", "Alternate quiet Fridays with social Saturdays"],
      ["Chronotype", "Morning lark vs night owl overlap", "Protect overlapping dinner/evening hours"],
      ["Conflict Timing", "Immediate discussion vs cool-off pause", "Agree on a fixed 30-minute pause before revisiting"],
      ["Money Mindset", "Automated saver vs experience spender", "Automate savings first, then spend guilt-free"]
    ],
    "faqs": [
      ("Do happy couples need 100% identical preferences?", "Not at all—relationship research (such as Gottman Institute studies) shows how couples negotiate perpetual differences matters far more than being identical."),
      ("Which single difference causes the most misunderstanding?", "Conflict timing—when one partner wants to resolve an issue immediately while the other needs quiet time to prevent emotional flooding."),
      ("Can friends or roommates use this quiz?", "Yes! Chronotype, social hosting, conflict style, and shared budgeting apply directly to roommates and travel buddies."),
      ("Is any quiz data stored?", "No—selections stay entirely in your browser tab.")
    ],
    "source": "Behavioral Lifestyle Alignment Prompt Set"
  },
  {
    "id": "age", "cat": "Utility", "slug": "age-calculator",
    "h1": "Age Calculator",
    "title": "Age Calculator — Exact Years, Months & Days | CalcHive",
    "meta_desc": "Calculate exact chronological age in years, months, and days between your date of birth and any target date, accounting for leap years.",
    "sub": "Find your exact chronological age in years, months, and total days—plus days until your next birthday.",
    "widget": f"""<div class="field-group"><label class="field-label" for="dob">Date of Birth</label><input type="date" id="dob" value="1995-06-15"></div>
<div class="field-group"><label class="field-label" for="calcDate">Calculate Age As Of</label><input type="date" id="calcDate" value="{TODAY}"></div>
<button type="button" class="calc-btn" onclick="calcAge()">Calculate Exact Age</button>
<div class="result-panel on" id="age-res"><div class="rp-main" id="age-main">31 yrs, 5 mos, 18 days</div><div class="rp-sub" id="age-sub"></div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Completed Months</div><div class="rp-item-v" id="age-months">377</div></div>
  <div class="rp-item"><div class="rp-item-l">Total Days Lived</div><div class="rp-item-v" id="age-days">11,494</div></div>
  <div class="rp-item"><div class="rp-item-l">Next Birthday</div><div class="rp-item-v" id="age-next">Jun 15, 2027</div></div>
  <div class="rp-item"><div class="rp-item-l">Countdown</div><div class="rp-item-v" id="age-until">194 days</div></div>
</div>{share_btns('Exact Age','age-main','Age Calculator')}</div>""",
    "info": """<div class="cv-info-title">Calendar Precision</div>
<div class="info-block"><h4>Leap-Year Aware</h4><p>Correctly handles 28-, 29-, 30-, and 31-day months plus century leap-year rules (divisible by 4, except centuries not divisible by 400).</p></div>""",
    "definition": "Chronological age measures completed Gregorian calendar years, months, and remaining days from date of birth to a reference date—required on exam eligibility forms, passports, insurance policies, and pediatric charts.",
    "formula": "Years = ΔY − borrow_M   |   Months = (ΔM + 12×borrow_M) − borrow_D   |   Days = ΔD + DaysInPrevMonth",
    "example": "Worked example: From June 15, 1995 to December 3, 2026 is 31 years, 5 months, and 18 days (377 completed months, or 11,494 total days including 8 leap days).",
    "table_title": "Gregorian Month Lengths & Leap-Year Rules",
    "table_headers": ["Month Group", "Days", "Calendar Rule"],
    "table_rows": [
      ["Jan, Mar, May, Jul, Aug, Oct, Dec", "31 days", "Fixed 31-day months"],
      ["Apr, Jun, Sep, Nov", "30 days", "Fixed 30-day months"],
      ["February (Common Year)", "28 days", "Years not divisible by 4 (or centuries like 1900, 2100)"],
      ["February (Leap Year)", "29 days", "Divisible by 4 (and 400 for centuries, e.g., 2000, 2024, 2028)"]
    ],
    "faqs": [
      ("Why can't you just divide total days by 365.25?", "Dividing days by 365.25 gives a decimal approximation, whereas legal and exam cut-offs count exact calendar anniversaries (completed years, months, and days)."),
      ("How does this calculator avoid timezone off-by-one bugs?", "Dates are parsed directly in local calendar year-month-day components rather than UTC midnight timestamps, preventing Western Hemisphere date shifts."),
      ("When do Feb 29 'leapling' birthdays celebrate in non-leap years?", "It depends on the country. In the UK and Hong Kong, the law counts a leapling as a year older on March 1. Some other countries use Feb 28. This calculator uses March 1."),
      ("Can I check my exact age on a past or future exam cut-off date?", "Yes—change the 'Calculate Age As Of' field to any past or future eligibility date.")
    ],
    "source": "Gregorian Calendar Chronological Age Algorithm (ISO 8601)"
  },
  {
    "id": "date", "cat": "Utility", "slug": "date-calculator",
    "h1": "Date Duration & Business Days Calculator",
    "title": "Date Calculator — Days Between Two Dates | CalcHive",
    "meta_desc": "Count exact calendar days, business weekdays, weekends, and weeks between two dates, or add/subtract days from any start date.",
    "sub": "Count calendar days, weekdays, and weekends between dates—or project future/past deadline dates.",
    "widget": f"""<div class="field-group"><div class="field-label">Mode</div><div class="toggle-group"><button type="button" class="tg-btn on" id="dt-btn-btw" onclick="setDateMode('between')">Days Between Dates</button><button type="button" class="tg-btn" id="dt-btn-add" onclick="setDateMode('add')">Add / Subtract Days</button></div></div>
<div id="dt-between-fields">
  <div class="field-group"><label class="field-label" for="dt-start">Start Date</label><input type="date" id="dt-start"></div>
  <div class="field-group"><label class="field-label" for="dt-end">End Date</label><input type="date" id="dt-end"></div>
</div>
<div id="dt-add-fields" style="display:none">
  <div class="field-group"><label class="field-label" for="dt-base">Base Date</label><input type="date" id="dt-base"></div>
  <div class="field-group"><label class="field-label" for="dt-add-val">Days to Add (use negative to subtract)</label><input type="number" id="dt-add-val" value="45"></div>
</div>
<button type="button" class="calc-btn" onclick="calcDate()">Calculate Date</button>
<div class="result-panel on" id="dt-res"><div class="rp-main" id="dt-main">30 days</div><div class="rp-sub" id="dt-sub"></div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Total Weeks</div><div class="rp-item-v" id="dt-wks">4.3 wks</div></div>
  <div class="rp-item"><div class="rp-item-l">Approx. Months</div><div class="rp-item-v" id="dt-mos">1.0 mos</div></div>
  <div class="rp-item"><div class="rp-item-l">Mon–Fri Weekdays</div><div class="rp-item-v" id="dt-wkd">22</div></div>
  <div class="rp-item"><div class="rp-item-l">Sat–Sun Weekend Days</div><div class="rp-item-v" id="dt-wkn">8</div></div>
</div>{share_btns('Date Span','dt-main','Date Calculator')}</div>""",
    "info": """<div class="cv-info-title">Common Deadlines</div>
<div class="info-block"><ul><li>Net-30 / Net-60 invoice due dates</li><li>90-day Schengen / tourist visa windows</li><li>Notice periods (30, 60, or 90 days)</li></ul></div>""",
    "definition": "A date duration calculator computes exact elapsed days (end minus start) along with Monday–Friday weekday counts, or offsets a calendar date forward or backward by N days.",
    "formula": "Elapsed Days = |End Date − Start Date|   |   Target Date = Base Date ± N Calendar Days",
    "example": "Worked example: Adding 90 days to March 1 lands on May 30 (since March has 31 days and April has 30 days).",
    "table_title": "Standard Notice, Visa & Invoice Day Spans",
    "table_headers": ["Day Count", "In Weeks", "Approx. Weekdays (Mon–Fri)", "Common Usage"],
    "table_rows": [
      ["14 Days", "2.0 weeks", "10 weekdays", "2-week notice / sprint"],
      ["30 Days", "4.3 weeks", "21–22 weekdays", "Net-30 invoice / monthly billing"],
      ["60 Days", "8.6 weeks", "42–43 weekdays", "60-day notice / escrow"],
      ["90 Days", "12.9 weeks", "64–65 weekdays", "Quarterly OKR / 90-day visa window"],
      ["180 Days", "25.7 weeks", "128–129 weekdays", "6-month passport / tax residency test"]
    ],
    "faqs": [
      ("Is the end date included in 'Days Between Dates'?", "Standard subtraction counts elapsed nights/days (e.g., Jan 1 to Jan 2 = 1 day). Add 1 if you need inclusive calendar days."),
      ("Does the weekday count exclude public holidays?", "It excludes all Saturdays and Sundays; subtract any local bank holidays that fall Monday–Friday in your region."),
      ("How do I subtract days from a date?", "Switch to 'Add / Subtract Days' and enter a negative number such as -30 or -90."),
      ("Why is 1 average month equal to 30.4375 days?", "365.25 average Gregorian days per year divided by 12 months equals 30.4375 days/month.")
    ],
    "source": "ISO 8601 Calendar Date Arithmetic"
  },
  {
    "id": "tip", "cat": "Utility", "slug": "tip-calculator",
    "h1": "Tip & Bill Splitter Calculator",
    "title": "Tip Calculator & Bill Splitter — Per Person | CalcHive",
    "meta_desc": "Calculate restaurant tip amount and split the total check evenly across 1 to 20 guests in seconds.",
    "sub": "Slide tip percentage and party size to split any restaurant bill cleanly per person.",
    "widget": f"""<div class="field-group"><label class="field-label" for="tip-bill">Bill Subtotal <span class="cur-sym">$</span></label><input type="number" id="tip-bill" value="85" min="0.01" step="0.01" oninput="calcTip()"></div>
<div class="field-group"><label class="field-label" for="tip-pct">Tip Percentage <span id="tip-pct-lbl">18%</span></label><input type="range" id="tip-pct" min="0" max="30" value="18" oninput="document.getElementById('tip-pct-lbl').textContent=this.value+'%';calcTip()"></div>
<div class="field-group"><label class="field-label" for="tip-ppl">Split Between <span id="tip-ppl-lbl">2 people</span></label><input type="range" id="tip-ppl" min="1" max="20" value="2" oninput="document.getElementById('tip-ppl-lbl').textContent=this.value+(this.value==='1'?' person':' people');calcTip()"></div>
<button type="button" class="calc-btn" onclick="calcTip()">Split Bill</button>
<div class="result-panel on" id="tip-res"><div class="rp-main" id="tip-main">$50.15</div><div class="rp-sub">Total per person</div>
<div class="rp-grid">
  <div class="rp-item"><div class="rp-item-l">Total Tip</div><div class="rp-item-v" id="tip-amt">$15.30</div></div>
  <div class="rp-item"><div class="rp-item-l">Tip / Person</div><div class="rp-item-v" id="tip-tpp">$7.65</div></div>
  <div class="rp-item"><div class="rp-item-l">Subtotal / Person</div><div class="rp-item-v" id="tip-bpp">$42.50</div></div>
  <div class="rp-item"><div class="rp-item-l">Grand Total</div><div class="rp-item-v" id="tip-tot">$100.30</div></div>
</div>{share_btns('Per-Person Split','tip-main','Bill Splitter')}</div>""",
    "info": """<div class="cv-info-title">Pre-Tax Tipping</div>
<div class="info-block"><p>Etiquette experts note that tipping is traditionally calculated on the <strong>pre-tax food & beverage subtotal</strong> rather than after sales tax—and check whether an automatic 10%–18% service charge was already added!</p></div>""",
    "definition": "A tip and bill-splitting calculator multiplies your check subtotal by the chosen gratuity percentage and divides both the tip and grand total evenly across your group.",
    "formula": "Tip = Bill × (Tip% ÷ 100)   |   Per Person = (Bill + Tip) ÷ Party Size",
    "example": "Worked example: On an $85.00 dinner with an 18% tip ($15.30), the $100.30 grand total split between 2 diners is $50.15 each.",
    "table_title": "Global Tipping Etiquette Reference",
    "table_headers": ["Region", "Sit-Down Restaurants", "Check First"],
    "table_rows": [
      ["United States & Canada", "15% – 20% standard", "Large parties (6+) often include 18% auto-gratuity"],
      ["UK & Europe", "10% – 12.5% (or round up)", "Often included as 'Service Charge' / 'Coperto'"],
      ["India & Middle East", "5% – 10% optional", "Check bill for optional 5%–10% Service Charge"],
      ["Japan & South Korea", "0% (no tipping)", "Tipping is not customary and may be declined"]
    ],
    "faqs": [
      ("How do I calculate a 15% or 20% tip in my head?", "Move the decimal one place left for 10% ($85 → $8.50): double it for 20% ($17.00), or add half of 10% ($4.25) for 15% ($12.75)."),
      ("Should I tip on sales tax?", "Standard etiquette calculates tip on the pre-tax subtotal before VAT, GST, or state sales tax."),
      ("What if a restaurant already adds a Service Charge?", "An itemized Service Charge goes to staff/house; additional cash tipping on top is completely optional."),
      ("Can I switch the currency symbol from $ to ₹, €, or £?", "Yes—use the currency selector in the top navigation bar.")
    ],
    "source": "Hospitality Gratuity & Even-Split Arithmetic"
  },
  {
    "id": "discount", "cat": "Utility", "slug": "discount-calculator",
    "h1": "Discount & Sale Price Calculator",
    "title": "Discount Calculator — Sale Price & Exact Savings | CalcHive",
    "meta_desc": "Calculate the final sale price and exact money saved after any percentage markdown.",
    "sub": "Find the final checkout price and exact savings amount on any retail discount.",
    "widget": f"""<div class="field-group"><label class="field-label" for="disc-price">Original Sticker Price <span class="cur-sym">₹</span></label><input type="number" id="disc-price" value="2500" min="0.01" step="any"></div>
<div class="field-group"><label class="field-label" for="disc-pct">Discount Percentage <span>%</span></label><input type="number" id="disc-pct" value="20" min="0" max="100" step="0.5"></div>
<button type="button" class="calc-btn" onclick="calcDiscount()">Calculate Sale Price</button>
<div class="result-panel on" id="disc-res"><div class="rp-main" id="disc-main">₹2,000.00</div><div class="rp-sub">Final price after discount</div>
<div class="rp-grid"><div class="rp-item"><div class="rp-item-l">Total Saved</div><div class="rp-item-v" id="disc-save">₹500.00 (20% off)</div></div><div class="rp-item"><div class="rp-item-l">Markdown Value</div><div class="rp-item-v" id="disc-amt">₹500.00</div></div></div>
{share_btns('Sale Price','disc-main','Discount')}</div>""",
    "info": """<div class="cv-info-title">BOGO & Stacked Sales</div>
<div class="info-block"><p><strong>Buy 1 Get 1 Free</strong> equals 50% off (if both items cost the same). <strong>Buy 2 Get 1 Free</strong> equals 33.3% off. And "40% + extra 20% off" equals 52% off—not 60%!</p></div>""",
    "definition": "A markdown or retail discount subtracts a percentage of the original list price, leaving you paying (100% − Discount%) of the sticker price.",
    "formula": "Savings = Price × (Discount% ÷ 100)   |   Final Price = Price − Savings",
    "example": "Worked example: 20% off 2,500 saves 500 and reduces the final price to 2,000.",
    "table_title": "True Effective Discount of Common Retail Promo Structures",
    "table_headers": ["Store Promotion", "Effective Discount %", "Final Multiplier Paid"],
    "table_rows": [
      ["Buy 1, Get 1 50% Off", "25.0% off (on 2 equal items)", "0.75 × total"],
      ["Buy 2, Get 1 Free", "33.3% off (on 3 equal items)", "0.667 × total"],
      ["Buy 1, Get 1 Free (BOGO)", "50.0% off (on 2 equal items)", "0.50 × total"],
      ["30% Off + Extra 20% Off", "44.0% off (not 50%!)", "0.70 × 0.80 = 0.56"],
      ["50% Off + Extra 20% Off", "60.0% off (not 70%!)", "0.50 × 0.80 = 0.40"]
    ],
    "faqs": [
      ("Why is '50% off + extra 20% off' equal to 60% off instead of 70%?", "The extra 20% applies to the already-reduced 50% balance (20% of 50% = 10%), giving 50% + 10% = 60% total off."),
      ("Does sales tax apply before or after a store discount?", "For regular store markdowns, sales tax / GST is charged on the discounted transaction price."),
      ("Why does 'Buy 1 Get 1 Free' save less if the two items have different prices?", "Retailers always make the cheaper item free, so buying a $100 jacket and $40 shirt for $100 is only 28.6% off ($40 saved on $140 value)."),
      ("How do I find the original price from a sale price?", "Divide the sale price by (1 − Discount%/100). For example, $75 after 25% off was originally $75 ÷ 0.75 = $100.")
    ],
    "source": "Retail Markdown & Multiplicative Discount Arithmetic"
  },
  {
    "id": "currency", "cat": "Utility", "slug": "currency-calculator",
    "h1": "Currency Converter (30 World Currencies)",
    "title": "Currency Converter — 30 World Currencies | CalcHive",
    "meta_desc": "Convert between USD, EUR, GBP, INR, JPY, AED, CAD, AUD, SGD, and 21 other currencies. Rates are updated by hand, and the page shows their date.",
    "sub": "Instant cross-currency conversions across 30 major global currencies.",
    "widget": f"""<div class="field-group"><label class="field-label" for="cur-amt">Amount to Convert</label><input type="number" id="cur-amt" value="1000" min="0" step="any" oninput="liveCur()"></div>
<div style="display:grid;grid-template-columns:1fr auto 1fr;gap:8px;align-items:end;margin-bottom:1rem">
  <div><label class="field-label" for="cur-from">From Currency</label><select id="cur-from" onchange="liveCur()"></select></div>
  <button type="button" aria-label="Swap currencies" onclick="swapCur()" style="padding:10px 12px;background:var(--bg);border:1px solid var(--border2);border-radius:var(--radius-sm);cursor:pointer;font-size:16px;color:var(--ink)">⇄</button>
  <div><label class="field-label" for="cur-to">To Currency</label><select id="cur-to" onchange="liveCur()"></select></div>
</div>
<div class="result-panel on" id="cur-res" style="display:block">
  <div class="rp-main" id="cur-main">₹{1000 * FX['INR']:,.2f}</div><div class="rp-sub" id="cur-sub"></div>
  <div class="rp-grid" id="cur-grid"></div>
  <div style="font-size:11px;color:var(--ink3);margin-top:.75rem;font-family:var(--font-mono)">Rates from {FX_DATE}, not live. Banks and card companies usually charge a little more.</div>
  {share_btns('FX Conversion','cur-main','Currency Converter')}
</div>""",
    "info": """<div class="cv-info-title">Smart Travel FX</div>
<div class="info-block"><p>When paying by card abroad, always choose to be charged in the <strong>local currency</strong> (decline Dynamic Currency Conversion) so Visa/Mastercard sets the FX rate rather than the merchant's terminal.</p></div>""",
    "definition": "Foreign exchange (FX) cross-conversion translates a value from Currency A to Currency B via USD-normalized reference mid-market rates—the midpoint between wholesale institutional buy and sell quotes.",
    "formula": "Cross Rate (A → B) = (USD → B) ÷ (USD → A)   |   Converted = Amount × Cross Rate",
    "example": f"Worked example: With 1 USD = {FX['EUR']:.4f} EUR and 1 USD = {FX['INR']:.2f} INR, 1 EUR = {FX['INR']:.2f} ÷ {FX['EUR']:.4f} = {round(FX['INR'], 2) / round(FX['EUR'], 4):.2f} INR.",
    "table_title": "ISO 4217 Currency Codes & Major Pegged/Floating Regimes",
    "table_headers": ["ISO Code", "Currency", "Regime Note"],
    "table_rows": [
      ["USD / EUR / GBP / JPY", "US Dollar, Euro, Pound, Yen", "Free-floating G4 reserve currencies"],
      ["INR /SGD / AUD / CAD", "Indian Rupee, Singapore/Aus/Can Dollar", "Managed or free-floating major trade currencies"],
      ["AED / SAR / QAR", "UAE Dirham, Saudi Riyal, Qatari Riyal", "Pegged to USD (1 USD = 3.6725 AED; 3.75 SAR)"],
      ["JPY / KRW / IDR", "Yen, Korean Won, Indonesian Rupiah", "Zero-decimal everyday pricing denominations"]
    ],
    "faqs": [
      ("Why do airport exchange booths give less than mid-market calculators?", "Retail exchange desks earn revenue via a bid-ask spread (often 5%–12% at airports vs 0%–2% on zero-forex travel cards)."),
      ("Which currencies have fixed pegs to the US Dollar?", "The UAE Dirham (3.6725), Saudi Riyal (3.75), Qatari Riyal (3.64), Omani Rial (0.385), and Hong Kong Dollar (7.75–7.85 band) maintain official USD pegs."),
      ("What is Dynamic Currency Conversion (DCC) on card machines?", "DCC offers to bill your card in your home currency at a steep 3%–7% markup; declining DCC and paying in local currency is almost always cheaper."),
      ("Are these live rates?", f"No. They are from {FX_DATE}, mostly the European Central Bank's daily reference rates, and stay the same until we update them. Use them for rough planning, and check with your bank before you exchange money.")
    ],
    "source": f"European Central Bank reference rates, {FX_DATE}. Rates for PKR, BDT and TWD are rounded market rates"
  },
  {
    "id": "unit", "cat": "Utility", "slug": "unit-calculator",
    "h1": "All-in-One Unit Converter",
    "title": "Unit Converter — Weight, Length & Temperature | CalcHive",
    "meta_desc": "Convert metric and imperial units simultaneously across Weight (kg/lbs), Length (m/ft/mi), Temperature (°C/°F/K), Volume, Speed, and Area.",
    "sub": "Type once to see simultaneous conversions across every metric and imperial unit in that category.",
    "widget": f"""<div class="field-group"><label class="field-label" for="unit-cat">Measurement Category</label><select id="unit-cat" onchange="renderUnitFields()"><option value="weight">Weight & Mass (kg, lbs, oz, g, tonnes)</option><option value="length">Length & Distance (m, cm, ft, in, km, miles)</option><option value="temp">Temperature (°C, °F, Kelvin)</option><option value="volume">Volume (Litres, ml, US Gallons, Cups, fl oz)</option><option value="speed">Speed (km/h, mph, m/s, knots)</option><option value="area">Area (m², ft², Acres, Hectares, km²)</option></select></div>
<div id="unit-fields"></div>
<div class="result-panel on" id="unit-res" style="display:block;margin-top:.5rem"><div id="unit-results"></div></div>""",
    "info": """<div class="cv-info-title">Exact NIST Factors</div>
<div class="info-block"><ul><li>1 inch = 2.54 cm (exact definition)</li><li>1 lb = 0.45359237 kg (exact)</li><li>1 mile = 1.609344 km (exact)</li><li>°F = (°C × 1.8) + 32</li></ul></div>""",
    "definition": "Unit conversion translates physical quantities between the International System of Units (SI / Metric) and Imperial / US Customary systems using exact NIST-defined conversion constants.",
    "formula": "Base SI = Input ÷ Factor_from   |   Target = Base SI × Factor_to   |   °F = °C × 9/5 + 32",
    "example": "Worked example: 10 kg × 2.20462262 = 22.0462 lbs (or 352.74 oz), and 25 °C = (25 × 1.8) + 32 = 77 °F (298.15 K).",
    "table_title": "Essential Metric ↔ Imperial Exact Conversion Constants",
    "table_headers": ["Dimension", "1 Metric Unit Equals", "1 Imperial/US Unit Equals"],
    "table_rows": [
      ["Mass", "1 kg = 2.20462 lbs = 35.274 oz", "1 lb = 0.45359237 kg (453.59 g)"],
      ["Length", "1 metre = 3.28084 ft = 39.3701 in", "1 inch = 2.54 cm · 1 mile = 1.609344 km"],
      ["Volume", "1 Litre = 0.264172 US gal = 33.814 fl oz", "1 US gallon = 3.78541 Litres"],
      ["Area", "1 Hectare = 10,000 m² = 2.47105 Acres", "1 Acre = 43,560 ft² = 4,046.86 m²"],
      ["Temperature", "0 °C = 32 °F = 273.15 K", "−40 °C = −40 °F (exact crossover)"]
    ],
    "faqs": [
      ("At what temperature are Celsius and Fahrenheit exactly equal?", "At −40 degrees (−40 °C = −40 °F)."),
      ("What is the difference between a US Gallon and a UK Imperial Gallon?", "A US liquid gallon is 3.78541 Litres (128 US fl oz), whereas a UK Imperial gallon is ~20% larger at 4.54609 Litres."),
      ("How many square feet are in 1 Acre and 1 Hectare?", "1 Acre = 43,560 sq ft; 1 Hectare = 107,639 sq ft (~2.471 Acres)."),
      ("What is 1 knot in km/h and mph?", "One knot (1 nautical mile per hour) equals exactly 1.852 km/h or 1.15078 mph.")
    ],
    "source": "NIST Special Publication 811 & BIPM SI Brochure"
  }
]

# Plain-English page text lives in calchive_content.py; a page without an entry keeps the text above.
for t in TOOLS:
    t.update(CONTENT.get(t["id"], {}))

TOOL_BY_ID = {t["id"]: t for t in TOOLS}

def nav_html(active_cat=None):
    return f"""<nav aria-label="Primary">
  <a class="logo" href="/"><span class="logo-dot"></span>CalcHive</a>
  <div class="nav-right">
    <a class="nav-btn{' on' if active_cat=='all' else ''}" data-nav-cat="all" href="/">All Tools</a>
    <a class="nav-btn{' on' if active_cat=='finance' else ''}" data-nav-cat="finance" href="/?cat=finance">Finance</a>
    <a class="nav-btn{' on' if active_cat=='health' else ''}" data-nav-cat="health" href="/?cat=health">Health</a>
    <a class="nav-btn{' on' if active_cat=='student' else ''}" data-nav-cat="student" href="/?cat=student">Student</a>
    <a class="nav-btn{' on' if active_cat=='utility' else ''}" data-nav-cat="utility" href="/?cat=utility">Utility</a>
    <select id="global-cur" class="cur-select" aria-label="Display currency" onchange="setGlobalCurrency(this.value)">
      <option value="INR">₹ INR</option>
      <option value="USD">$ USD</option>
      <option value="EUR">€ EUR</option>
      <option value="GBP">£ GBP</option>
      <option value="PKR">Rs PKR</option>
      <option value="AED">AED</option>
      <option value="SAR">SAR</option>
    </select>
    <button type="button" class="theme-btn" id="theme-btn" onclick="toggleTheme()">◑ Dark</button>
  </div>
</nav>
<div class="top-bar">
  <div class="top-bar-inner">
    <span class="streak-pill" id="streak-el"></span>
    <div class="top-bar-right" id="recent-row"></div>
  </div>
</div>"""

FOOTER_HTML = """<footer>
  <div class="footer-inner">
    <div>
      <div class="footer-brand">CalcHive</div>
      <div class="footer-desc">33 free calculators for money, health, study and everyday sums. Your numbers stay on your device, and you don't need an account.</div>
    </div>
    <div class="footer-col">
      <h4>Popular Tools</h4>
      <a href="/emi-calculator">EMI Calculator</a>
      <a href="/tax-calculator">India Income Tax</a>
      <a href="/salary-calculator">India Salary</a>
      <a href="/pakistan-income-tax-calculator">Pakistan Income Tax</a>
      <a href="/pakistan-salary-calculator">Pakistan Salary</a>
      <a href="/sip-calculator">SIP Calculator</a>
      <a href="/bmi-calculator">BMI Calculator</a>
      <a href="/gpa-calculator">GPA Calculator</a>
    </div>
    <div class="footer-col">
      <h4>Categories</h4>
      <a href="/?cat=finance">Finance Calculators</a>
      <a href="/?cat=health">Health & Fitness</a>
      <a href="/?cat=student">Student & Math</a>
      <a href="/?cat=utility">Everyday Utility</a>
      <a href="/?cat=fun">Fun & Lifestyle</a>
    </div>
    <div class="footer-col">
      <h4>Company & Info</h4>
      <a href="/about">About CalcHive</a>
      <a href="/guides">Guides</a>
      <a href="/privacy">Privacy Policy</a>
      <a href="/terms">Terms & Disclaimer</a>
      <a href="/contact">Contact</a>
      <a href="/llms.txt">AI / LLMs Guide</a>
    </div>
  </div>
  <div class="footer-bottom">
    <span>© 2026 Oryxen Labs. Results are estimates for planning and learning.</span>
    <span>Free · No account needed</span>
  </div>
</footer>"""

def head_meta(title, desc, path, schema_obj, noindex=False):
    canon = f"{BASE_URL}/{path}".rstrip("/")
    if path == "":
        canon = f"{BASE_URL}/"
    robots = '<meta name="robots" content="noindex, follow">\n' if noindex else '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">\n'
    schema_tag = f'<script type="application/ld+json">\n{json.dumps(schema_obj, indent=2, ensure_ascii=False)}\n</script>' if schema_obj else ''
    return f"""<!DOCTYPE html>
<html lang="en" data-theme="dark">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#10243A">
<title>{title}</title>
<meta name="description" content="{desc}">
{robots}<link rel="canonical" href="{canon}">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<meta property="og:site_name" content="CalcHive">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE_URL}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="CalcHive — 33 free calculators for EMI, income tax, BMI, SIP, GPA and more">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{desc}">
<meta name="twitter:image" content="{BASE_URL}/og-image.png">
<meta name="twitter:image:alt" content="CalcHive — 33 free calculators for EMI, income tax, BMI, SIP, GPA and more">
{FONT_HEAD}
<link rel="stylesheet" href="{CSS_URL}">
{THEME_BOOT}
{schema_tag}
</head>"""

def build_index():
    schema = {
      "@context": "https://schema.org",
      "@graph": [
        ORGANIZATION,
        {
          "@type": "WebSite",
          "@id": f"{BASE_URL}/#website",
          "name": "CalcHive",
          "url": f"{BASE_URL}/",
          "publisher": {"@id": ORG_ID},
          "description": "Suite of 33 free, privacy-first online calculators for finance, tax, health, GPA, and everyday math."
        },
        {
          "@type": "ItemList",
          "name": "CalcHive Online Calculators",
          "numberOfItems": len(TOOLS),
          "itemListElement": [
            {"@type": "ListItem", "position": idx+1, "name": t["h1"], "url": f"{BASE_URL}/{t['slug']}"}
            for idx, t in enumerate(TOOLS)
          ]
        }
      ]
    }
    cards_static = "\n".join(
      f"""<div class="calc-card-wrap">
        <a class="calc-card cat-{t['cat'].lower()}" href="/{t['slug']}">
          <div class="cc-top"><span class="cc-cat">{t['cat']}</span></div>
          <div class="cc-title">{t['h1']}</div>
          <div class="cc-desc">{t['meta_desc'][:105]}</div>
        </a>
      </div>"""
      for t in TOOLS
    )
    guide_items = "".join(f'<li><a href="/blog/{slug}">{h1}</a></li>' for slug, h1, _ in GUIDE_CARDS)
    html = f"""{head_meta("CalcHive — 33 Free Finance, Health & GPA Calculators", "Fast, accurate, signup-free online calculators for EMI, India FY 2026-27 Income Tax, SIP, BMI, TDEE Calories, GPA, CGPA to Percentage, Age, and Unit Conversion.", "", schema)}
<body>
{nav_html('all')}
<main id="home-view">
  <section class="hero">
    <div>
      <div class="hero-tag">Free · Private · No sign-up</div>
      <h1>Quick answers for<br>everyday <em>numbers</em></h1>
      <p class="hero-sub">Free calculators for loans, tax, salary, health, study and everyday maths. They work on your device and need no account.</p>
      <div class="hero-stats">
        <div><span class="hstat-n" id="hero-count">33</span><span class="hstat-l">Calculators</span></div>
        <div><span class="hstat-n">0</span><span class="hstat-l">Sign-ups</span></div>
        <div><span class="hstat-n">100%</span><span class="hstat-l">On Your Device</span></div>
      </div>
    </div>
    <div class="hero-visual" aria-label="Sample live calculations">
      <a class="mini-calc" href="/age-calculator"><div class="mc-label">Age Calculator</div><div class="mc-result" id="hero-age">31 yrs</div><div class="mc-sub">Exact years, months &amp; days</div></a>
      <div class="mini-row">
        <a class="mini-calc" href="/bmi-calculator"><div class="mc-label">BMI Index</div><div class="mc-result" style="font-size:18px">18.5 – 24.9</div><div class="mc-sub">WHO healthy range</div></a>
        <a class="mini-calc" href="/emi-calculator"><div class="mc-label">Loan EMI / mo</div><div class="mc-result" style="font-size:18px">₹10,624</div><div class="mc-sub">₹5L · 5 yr · 10% p.a.</div></a>
      </div>
    </div>
  </section>

  <div class="pers-wrap" id="pers-pinned-section" style="display:none">
    <div class="pers-row"><div class="pers-label">★ Pinned Calculators</div><div class="pin-strip" id="pinned-strip"></div></div>
  </div>
  <div class="pers-wrap" id="pers-freq-section" style="display:none">
    <div class="pers-row"><div class="pers-label">Frequently Used</div><div class="pin-strip" id="freq-strip"></div></div>
  </div>

  <div class="search-wrap">
    <div class="search-box">
      <svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5"/><path d="M13.5 13.5L17 17"/></svg>
      <input type="search" aria-label="Search calculators" placeholder="Search 33 tools — EMI, FY 2026-27 tax, BMI, TDEE, CGPA, pace, age…" id="searchInput" oninput="handleSearch()">
    </div>
  </div>

  <section class="daily-wrap" aria-label="Daily math quiz and smart rule">
    <div class="daily-card">
      <div>
        <div style="font-family:var(--font-mono);font-size:10px;font-weight:700;color:var(--accent);text-transform:uppercase;letter-spacing:.08em;margin-bottom:.55rem">Daily Number Challenge</div>
        <div id="daily-q" style="font-size:13.5px;font-weight:600;color:var(--ink);margin-bottom:.75rem;line-height:1.5"></div>
        <div id="daily-opts"></div>
      </div>
      <div>
        <div style="font-family:var(--font-mono);font-size:10px;font-weight:700;color:var(--accent2);text-transform:uppercase;letter-spacing:.08em;margin-bottom:.45rem">Smart Mental-Math Rule · <span id="rule-tag">Compound Math</span></div>
        <div id="rule-title" style="font-family:var(--font-serif);font-size:22px;font-weight:700;color:var(--ink);margin-bottom:.35rem">Rule of 72</div>
        <div id="rule-desc" style="font-size:13px;color:var(--ink2);line-height:1.65">Divide 72 by your annual return % to estimate how many years it takes to double your principal.</div>
      </div>
    </div>
  </section>

  <section class="cats" aria-label="Calculator directory">
    <div class="cats-header">
      <h2 class="section-title" id="count-label">All calculators (33)</h2>
      <button type="button" class="compact-btn" id="compact-btn" onclick="toggleCompact()">⊞ Compact</button>
    </div>
    <div class="tab-bar" id="tab-bar" role="tablist">
      <button type="button" class="cat-tab on" data-cat="all">All <span class="ct" id="ct-all">33</span></button>
      <button type="button" class="cat-tab" data-cat="finance">Finance <span class="ct" id="ct-finance">9</span></button>
      <button type="button" class="cat-tab" data-cat="health">Health <span class="ct" id="ct-health">8</span></button>
      <button type="button" class="cat-tab" data-cat="student">Student <span class="ct" id="ct-student">4</span></button>
      <button type="button" class="cat-tab" data-cat="utility">Utility <span class="ct" id="ct-utility">6</span></button>
      <button type="button" class="cat-tab" data-cat="fun">Fun <span class="ct" id="ct-fun">4</span></button>
    </div>
    <div class="calc-grid" id="calc-grid">
      {cards_static}
    </div>
  </section>

  <section class="cats home-guides" aria-labelledby="home-guides-title">
    <h2 class="section-title" id="home-guides-title">Guides</h2>
    <ul>{guide_items}</ul>
  </section>
</main>
{FOOTER_HTML}
<script src="{JS_URL}"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "index.html"), "w", encoding="utf-8") as f:
        f.write(html)

def build_tool_page(t):
    rel_ids = RELATED.get(t["id"], [])[:3]
    sections = "".join(f"\n      <h2>{h}</h2>\n      {body}" for h, body in t.get("sections", []))
    rel_html = "\n".join(
      f"""<a class="related-link" href="/{TOOL_BY_ID[rid]['slug']}">
        <span style="width:8px;height:8px;border-radius:50%;background:var(--accent);flex-shrink:0"></span>
        <span><strong style="display:block;font-size:13px;color:var(--ink)">{TOOL_BY_ID[rid]['h1']}</strong><span style="font-size:11.5px;color:var(--ink3)">{TOOL_BY_ID[rid]['sub'][:68]}</span></span>
      </a>"""
      for rid in rel_ids if rid in TOOL_BY_ID
    )
    th_cells = "".join(f"<th>{h}</th>" for h in t["table_headers"])
    tr_rows = "\n".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in t["table_rows"])
    faq_html = "\n".join(
      f"""<details class="faq-details"{' open' if i==0 else ''}><summary>{q}</summary><p>{a}</p></details>"""
      for i, (q, a) in enumerate(t["faqs"])
    )
    schema = {
      "@context": "https://schema.org",
      "@graph": [
        {
          "@type": "WebApplication",
          "@id": f"{BASE_URL}/{t['slug']}#app",
          "name": t["h1"],
          "url": f"{BASE_URL}/{t['slug']}",
          "description": t["meta_desc"],
          "applicationCategory": "FinanceApplication" if t["cat"]=="Finance" else ("HealthApplication" if t["cat"]=="Health" else "UtilitiesApplication"),
          "operatingSystem": "All",
          "offers": {"@type": "Offer", "price": "0", "priceCurrency": "USD"},
          "publisher": PUBLISHER,
          "dateModified": TODAY
        },
        {
          "@type": "BreadcrumbList",
          "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "CalcHive", "item": f"{BASE_URL}/"},
            {"@type": "ListItem", "position": 2, "name": f"{t['cat']} Calculators", "item": f"{BASE_URL}/?cat={t['cat'].lower()}"},
            {"@type": "ListItem", "position": 3, "name": t["h1"], "item": f"{BASE_URL}/{t['slug']}"}
          ]
        },
        {
          "@type": "FAQPage",
          "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in t["faqs"]
          ]
        }
      ]
    }
    html = f"""{head_meta(t["title"], t["meta_desc"], t["slug"], schema)}
<body data-calc-id="{t['id']}">
{nav_html(t['cat'].lower())}
<main>
  <div class="calc-view">
    <nav class="breadcrumbs" aria-label="Breadcrumb">
      <a href="/">Home</a> <span>›</span>
      <a href="/?cat={t['cat'].lower()}">{t['cat']}</a> <span>›</span>
      <span aria-current="page">{t['h1']}</span>
    </nav>
    <div class="cv-layout">
      <section class="cv-main" id="calc-widget" aria-labelledby="page-h1">
        <h1 class="cv-title" id="page-h1">{t['h1']}</h1>
        <p class="cv-desc">{t['sub']}</p>
        {t['widget']}
      </section>
      <aside class="cv-side">
        <div class="cv-info" id="calc-info">
          {t['info']}
        </div>
        <div class="related-panel">
          <div style="font-family:var(--font-mono);font-size:10.5px;font-weight:700;text-transform:uppercase;letter-spacing:.08em;color:var(--ink3);margin-bottom:.65rem">Related Calculators</div>
          <div style="display:flex;flex-direction:column;gap:8px">{rel_html}</div>
        </div>
      </aside>
    </div>
  </div>

  <article class="aeo-guide">
    <div class="aeo-card">
      <h2>About This Calculator</h2>
      <p>{t['definition']}</p>
      <div class="formula-callout">
        <div class="formula-callout-label">Formula</div>
        <code>{t['formula']}</code>
        <div class="formula-example">{t['example']}</div>
      </div>

      <h2>{t['table_title']}</h2>
      <div class="aeo-table-wrap">
        <table class="aeo-table">
          <thead><tr>{th_cells}</tr></thead>
          <tbody>
            {tr_rows}
          </tbody>
        </table>
      </div>
{sections}{guide_links(t['id'])}

      <h2>Frequently Asked Questions</h2>
      <div class="faq-list">
        {faq_html}
      </div>

      <div class="methodology-box">
        <span><strong>Where this comes from:</strong> {t['source']}</span>
        <span>Last checked: December 2026</span>
      </div>
    </div>
  </article>
</main>
{FOOTER_HTML}
<script src="{JS_URL}"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, f"{t['slug']}.html"), "w", encoding="utf-8") as f:
        f.write(html)

def build_legal_pages():
    pages = [
      ("about", "About CalcHive: Who We Are and How We Check Our Calculators", "CalcHive is a set of 33 free calculators made by Oryxen Labs in Pakistan. Here is how we choose formulas, check every figure and keep tax rules up to date.",
       """<h1>About CalcHive</h1>
       <p>CalcHive (<strong>thecalchive.com</strong>) is a set of 33 free calculators for money, health, study and everyday sums. You don't need an account, and the calculations run on your own device. It is made by <a href="https://oryxenlabs.com">Oryxen Labs</a>, a small software company in Pakistan. Apps for Android and iPhone are on the way.</p>
       <h2>Who it is for</h2>
       <p>Anyone who wants a quick, clear answer. The money calculators work in 91 currencies and start in yours. Some calculators follow the rules of a particular country:</p>
       <ul>
         <li><strong>India:</strong> <a href="/tax-calculator">income tax</a>, <a href="/salary-calculator">in-hand salary</a> and <a href="/cgpa-calculator">CGPA to percentage</a>.</li>
         <li><strong>Pakistan:</strong> <a href="/pakistan-income-tax-calculator">income tax</a> and <a href="/pakistan-salary-calculator">take-home salary</a>.</li>
       </ul>
       <h2>How we check our figures</h2>
       <ul>
         <li><strong>Published rules only.</strong> Each calculator uses a standard formula or the law in force, such as the Finance Act 2026 in India or the Income Tax Ordinance 2001, as amended by the Finance Act 2026, in Pakistan. Every page names its sources at the bottom.</li>
         <li><strong>Worked examples from the same rules.</strong> The examples and tables on each page are worked out with the same rules as the calculator, and we compare them with the calculator before a page goes live.</li>
         <li><strong>Tests.</strong> We keep automatic tests for the calculators that are easiest to get wrong, such as tax, age, GPA and number to words, and run them before every change.</li>
         <li><strong>Saying what we couldn't confirm.</strong> When we could only find a rule on other websites, not from the official body, the page says so.</li>
         <li><strong>Dates you can see.</strong> Tax pages say which tax year they cover. Currency rates show the date they are from, because they are not live.</li>
       </ul>
       <h2>Keeping up to date</h2>
       <p>Tax rules change every year: India's in the budget around February, and Pakistan's in the budget around June. We update those calculators when the new rules are published, and each page shows when it was last checked. If you spot something out of date, please <a href="/contact">tell us</a>. We fix confirmed errors quickly.</p>
       <h2>Your privacy</h2>
       <p>The numbers, names and dates you type are worked out on your device and aren't sent to us. Your settings, favourites and recent calculators are stored only on your device. Our <a href="/privacy">privacy policy</a> explains this in full, including how advertising will work.</p>
       <h2>What CalcHive isn't</h2>
       <p>CalcHive gives estimates for planning and learning. It isn't financial, tax, legal or medical advice. For decisions that matter, such as filing a tax return, taking out a loan or a health question, please check with a qualified professional. See our <a href="/terms">terms</a>.</p>
       <h2>Contact</h2>
       <p>Questions, ideas for new calculators or a university formula we should add: write to """ + MAILTO + """. CalcHive is published by """ + COMPANY + """.</p>"""),
      ("privacy", "Privacy Policy | CalcHive", "How the CalcHive website and apps handle your data: calculations stay on your device, no account is needed, and how advertising will work.",
       privacy_html("CalcHive", "thecalchive.com",
         """<p>The numbers, dates and names you type into CalcHive are worked out on your device and are not sent to us. Your theme, currency, pinned or favourite calculators and recent history are saved only on your device.</p>""",
         """<li><strong>Links you share:</strong> a shared link contains the values you typed, so the other person sees the same calculation. Anyone with the link can read them, so take care with private figures.</li>""",
         "We will never give ad companies the figures you type into a calculator.")),
      ("terms", "Terms of Use & Financial/Medical Disclaimer | CalcHive", "Terms of use and educational disclaimer for CalcHive's financial, tax, and health calculators.",
       """<h1>Terms of Use &amp; Disclaimer</h1>
       """ + terms_intro("CalcHive", "thecalchive.com") + """
       <h2>1. Informational &amp; Educational Purpose Only</h2>
       <p>CalcHive provides mathematical calculators for general informational, planning, and educational purposes only. Nothing on the website or in the apps constitutes certified financial planning, tax filing advice, legal counsel, or medical diagnosis.</p>
       <h2>2. Financial &amp; Tax Disclaimer</h2>
       <p>Loan EMIs, SIP projections, currency benchmarks, and FY 2026-27 tax comparisons are estimates based on user inputs. Always verify final loan sanction schedules with your bank and consult a Chartered Accountant (CA) or licensed tax advisor before filing returns.</p>
       <h2>3. Health &amp; Wellness Disclaimer</h2>
       <p>BMI, TDEE calorie estimates, Ideal Body Weight, Hydration, and Pregnancy Due Date tools are screening and educational references—not substitutes for clinical evaluation by a qualified physician or registered dietitian.</p>
       """ + terms_end("CalcHive", 4)),
      ("contact", "Contact Us & Report an Issue | CalcHive", "Get in touch with the CalcHive team to suggest a new calculator, report a formula edge case, or share feedback.",
       """<h1>Contact CalcHive</h1>
       <p>Spot a university grading formula we should add, a tax edge case to include, or have feedback on any of our 33 calculators? We read every note.</p>
       <h2>Reach Us</h2>
       <ul>
         <li><strong>Email:</strong> """ + MAILTO + """</li>
         <li><strong>Publisher:</strong> """ + COMPANY + """ (<a href="https://oryxenlabs.com">oryxenlabs.com</a>)</li>
       </ul>
       <p>When reporting a calculation question, feel free to include the "Copy Shareable Link" URL from the calculator so we can reproduce the exact inputs immediately.</p>""")
    ]
    for slug, title, desc, body in pages:
        schema = {"@context":"https://schema.org","@type":"AboutPage" if slug == "about" else "ContactPage" if slug == "contact" else "WebPage","name":title,"url":f"{BASE_URL}/{slug}","description":desc,"publisher":ORGANIZATION,"dateModified":TODAY}
        html = f"""{head_meta(title, desc, slug, schema)}
<body>
{nav_html()}
<main class="prose-page">
  <div class="prose-card">
    {body}
  </div>
</main>
{FOOTER_HTML}
<script src="{JS_URL}"></script>
</body>
</html>
"""
        with open(os.path.join(OUT_DIR, f"{slug}.html"), "w", encoding="utf-8") as f:
            f.write(html)

def build_404():
    html = f"""{head_meta("Page Not Found (404) | CalcHive", "The requested page could not be found on CalcHive.", "404", None, noindex=True)}
<body>
{nav_html()}
<main class="prose-page" style="text-align:center">
  <div class="prose-card">
    <div style="font-family:var(--font-serif);font-size:80px;font-weight:700;color:var(--accent);line-height:1">404</div>
    <h1 style="margin-top:.5rem">Page Not Found</h1>
    <p>That URL doesn't match any of our 33 calculators. Jump straight into one of our most-used tools below:</p>
    <div style="display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:1.5rem 0">
      <a class="pin-btn" href="/emi-calculator">EMI Calculator</a>
      <a class="pin-btn" href="/tax-calculator">Income Tax India</a>
      <a class="pin-btn" href="/bmi-calculator">BMI Calculator</a>
      <a class="pin-btn" href="/sip-calculator">SIP Calculator</a>
      <a class="pin-btn" href="/age-calculator">Age Calculator</a>
    </div>
    <a href="/" class="calc-btn" style="display:inline-block;width:auto;padding:12px 28px;text-decoration:none">Browse All 33 Calculators</a>
  </div>
</main>
{FOOTER_HTML}
<script src="{JS_URL}"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "404.html"), "w", encoding="utf-8") as f:
        f.write(html)

BLOG_DIR = os.path.join(OUT_DIR, "blog")

GUIDE_CARDS = [(g["slug"], g["h1"], g["card"]) for g in calchive_guides.GUIDES] + [
  ("emi-calculated-formula-worked-example", "How Is EMI Calculated? The Formula and a Worked Example", "The EMI formula by hand, where each payment goes, and how to check your bank's figure in a spreadsheet."),
]

def guide_links(tool_id):
    """The "Read more" links on a calculator page. They sit in the part of the page the apps leave out."""
    names = {slug: h1 for slug, h1, _ in GUIDE_CARDS}
    slugs = calchive_guides.FOR_CALCULATOR.get(tool_id, [])
    if not slugs:
        return ""
    items = "".join(f'<li><a href="/blog/{s}">{names[s]}</a></li>' for s in slugs)
    return f"\n      <h2>Read more</h2>\n      <ul>{items}</ul>"

def guide_posts(style):
    """The guides written in calchive_guides.py, in the same shape as load_blog_posts()."""
    year, month, day = calchive_guides.PUBLISHED.split("-")
    shown = f"{int(day)} {'January February March April May June July August September October November December'.split()[int(month) - 1]} {year}"
    posts = []
    for g in calchive_guides.GUIDES:
        article = f'''<article class="seo-post">
<h1>{g["h1"]}</h1>
<p class="seo-post-byline">By Masood Zafar · <time datetime="{calchive_guides.PUBLISHED}">{shown}</time></p>
{g["body"].strip()}

<p class="seo-post-source"><strong>Where this comes from:</strong> {g["source"]}</p>
<p><a href="/guides">All guides</a></p>
</article>'''
        posts.append({"slug": g["slug"], "title": g["title"], "desc": g["desc"], "style": style, "article": article, "date": calchive_guides.PUBLISHED, "schema": {
          "@context": "https://schema.org", "@type": "BlogPosting", "headline": g["h1"], "description": g["desc"],
          "author": {"@type": "Person", "name": "Masood Zafar"}, "datePublished": calchive_guides.PUBLISHED, "dateModified": calchive_guides.PUBLISHED,
          "mainEntityOfPage": f"{BASE_URL}/blog/{g['slug']}", "image": f"{BASE_URL}/og-image.png",
          "publisher": {"@type": "Organization", "name": "CalcHive", "url": BASE_URL}, "about": {"@type": "Thing", "name": g["about"]}}})
    return posts

def build_guides_page():
    cards = "".join(f'<h2><a href="/blog/{slug}">{h1}</a></h2><p>{card}</p>' for slug, h1, card in GUIDE_CARDS)
    desc = "Plain-English guides to salary tax in Pakistan, India's tax regimes, CGPA to percentage, SIP returns, EMI and paying a loan off early, with worked examples."
    schema = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "CalcHive guides", "url": f"{BASE_URL}/guides", "description": desc, "publisher": ORGANIZATION,
              "mainEntity": {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": h1, "url": f"{BASE_URL}/blog/{slug}"} for i, (slug, h1, _) in enumerate(GUIDE_CARDS)]}}
    html = f"""{head_meta("Guides: Tax, Loans, SIP and CGPA Explained | CalcHive", desc, "guides", schema)}
<body>
{nav_html()}
<main class="prose-page">
  <div class="prose-card">
    <h1>Guides</h1>
    <p>These guides explain the sums behind our calculators, with examples you can check yourself. The figures are worked out with the same rules as the calculators.</p>
    {cards}
  </div>
</main>
{FOOTER_HTML}
<script src="{JS_URL}"></script>
</body>
</html>
"""
    with open(os.path.join(OUT_DIR, "guides.html"), "w", encoding="utf-8") as f:
        f.write(html)

def load_blog_posts():
    """Blog posts live in CalcHive/blog/<slug>.html (some are written by an SEO tool in an
    older page layout). Each build keeps a post's article, scoped styles and JSON-LD, and
    re-wraps them in the current site shell, so posts always match the site."""
    posts = []
    if not os.path.isdir(BLOG_DIR):
        return posts
    for name in sorted(os.listdir(BLOG_DIR)):
        if not name.endswith(".html") or name[:-5] in {g["slug"] for g in calchive_guides.GUIDES}:
            continue
        src = open(os.path.join(BLOG_DIR, name), encoding="utf-8").read()
        article = re.search(r'<article class="seo-post">.*?</article>', src, re.S)
        title = re.search(r"<title>(.*?)</title>", src, re.S)
        desc = re.search(r'<meta name="description" content="([^"]*)"', src)
        if not (article and title and desc):
            print(f"  ! skipped blog/{name}: no seo-post article, title or description")
            continue
        style = next((m for m in re.findall(r"<style>(.*?)</style>", src, re.S) if ".seo-post" in m), "")
        schema = None
        for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', src, re.S):
            try:
                data = json.loads(block)
            except ValueError:
                continue
            if data.get("@type") == "BlogPosting":
                schema = data
        slug = name[:-5]
        if schema is None:
            schema = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": html_lib.unescape(title.group(1).strip())}
        schema.setdefault("description", html_lib.unescape(desc.group(1)))
        schema["mainEntityOfPage"] = f"{BASE_URL}/blog/{slug}"
        schema.setdefault("publisher", {"@type": "Organization", "name": "CalcHive", "url": BASE_URL})
        posts.append({
            "slug": slug,
            "title": title.group(1).strip(),
            "desc": desc.group(1),
            "style": style,
            "article": article.group(0),
            "schema": schema,
            "date": schema.get("dateModified") or schema.get("datePublished") or TODAY,
        })
    return posts

def build_blog_posts(posts):
    for post in posts:
        head = head_meta(post["title"], post["desc"], f"blog/{post['slug']}", post["schema"])
        head = head.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">', 1)
        head = head.replace("</head>", f"<style>{post['style']}</style>\n</head>", 1)
        page = f"""{head}
<body>
{nav_html()}
<main>
{post["article"]}
</main>
{FOOTER_HTML}
<script src="{JS_URL}"></script>
</body>
</html>
"""
        with open(os.path.join(BLOG_DIR, f"{post['slug']}.html"), "w", encoding="utf-8") as f:
            f.write(page)

def plain(text):
    """HTML to one line of plain text for llms-full.txt: table rows become "a | b" lines, list items "; "."""
    text = re.sub(r"</t[dh]>", " | ", str(text))
    text = re.sub(r"</(tr|li|p)>", "; ", text)
    text = html_lib.unescape(re.sub(r"<[^>]+>", " ", text))
    text = re.sub(r"\s*;\s*(;\s*)+", "; ", re.sub(r"\s+", " ", text))
    return re.sub(r"([.!?:])\s*;", r"\1", text).strip(" ;|")


def build_seo_and_aeo_files(posts=()):
    # sitemap.xml
    urls = [("", "1.0")] + [(t["slug"], "0.9") for t in TOOLS] + [("about","0.5"),("privacy","0.3"),("terms","0.3"),("contact","0.4")]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for slug, prio in urls:
        loc = f"{BASE_URL}/{slug}" if slug else f"{BASE_URL}/"
        sm.append(f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{TODAY}</lastmod>\n    <changefreq>weekly</changefreq>\n    <priority>{prio}</priority>\n  </url>")
    sm.append(f"  <url>\n    <loc>{BASE_URL}/guides</loc>\n    <lastmod>{calchive_guides.PUBLISHED}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>")
    for post in posts:
        sm.append(f"  <url>\n    <loc>{BASE_URL}/blog/{post['slug']}</loc>\n    <lastmod>{post['date']}</lastmod>\n    <changefreq>monthly</changefreq>\n    <priority>0.6</priority>\n  </url>")
    sm.append("</urlset>\n")
    with open(os.path.join(OUT_DIR, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write("\n".join(sm))

    # robots.txt — Explicitly welcome search + AI answer engines
    robots = f"""User-agent: *
Allow: /

User-agent: OAI-SearchBot
Allow: /

User-agent: ChatGPT-User
Allow: /

User-agent: GPTBot
Allow: /

User-agent: PerplexityBot
Allow: /

User-agent: Claude-SearchBot
Allow: /

User-agent: ClaudeBot
Allow: /

User-agent: Google-Extended
Allow: /

User-agent: Applebot-Extended
Allow: /

Sitemap: {BASE_URL}/sitemap.xml
"""
    with open(os.path.join(OUT_DIR, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(robots)

    # llms.txt & llms-full.txt for AI Answer Engines
    by_cat = {}
    for t in TOOLS:
        by_cat.setdefault(t["cat"], []).append(t)

    llms_lines = [
      "# CalcHive",
      "",
      "> CalcHive (https://thecalchive.com) is a free set of 33 online calculators for money, health, study and everyday maths, made by Oryxen Labs (https://oryxenlabs.com), a software company in Pakistan. It works worldwide: money calculators support 91 currencies and start in the visitor's local one. The Income Tax, Salary and CGPA to Percentage calculators follow Indian rules (FY 2026-27). The Pakistan Income Tax and Pakistan Salary calculators follow Pakistani rules for tax year 2027 (1 July 2026 to 30 June 2027). Calculations run on the visitor's device and no signup is needed. Links can pre-fill a calculator, e.g. `https://thecalchive.com/emi-calculator#cur=USD&emi-p=25000&emi-r=6.5&emi-n=5`.",
      ""
    ]
    for cat, items in by_cat.items():
        llms_lines.append(f"## {cat} Calculators")
        for t in items:
            llms_lines.append(f"- [{t['h1']}]({BASE_URL}/{t['slug']}): {t['meta_desc']} Formula: `{t['formula']}`")
        llms_lines.append("")
    if posts:
        llms_lines.append("## Guides & Worked Examples")
        for post in posts:
            llms_lines.append(f"- [{html_lib.unescape(post['title'])}]({BASE_URL}/blog/{post['slug']}): {html_lib.unescape(post['desc'])}")
        llms_lines.append("")
    llms_lines.append("## Reference & Policy")
    llms_lines.append(f"- [Full Formula & FAQ Compendium]({BASE_URL}/llms-full.txt)")
    llms_lines.append(f"- [About CalcHive and how we check our figures]({BASE_URL}/about)")
    llms_lines.append(f"- [Terms & Disclaimer]({BASE_URL}/terms)")

    with open(os.path.join(OUT_DIR, "llms.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(llms_lines) + "\n")

    full_lines = ["# CalcHive — Complete Formula, Benchmark & FAQ Reference", f"Canonical Base: {BASE_URL}", ""]
    for t in TOOLS:
        full_lines.append(f"## {t['h1']} ({BASE_URL}/{t['slug']})")
        full_lines.append(f"- **Definition:** {t['definition']}")
        full_lines.append(f"- **Formula:** `{t['formula']}`")
        full_lines.append(f"- **Worked Example:** {t['example']}")
        if t.get("table_rows"):
            full_lines.append(f"- **{plain(t['table_title'])}:**")
            full_lines.append("  | " + " | ".join(plain(h) for h in t["table_headers"]) + " |")
            full_lines.extend("  | " + " | ".join(plain(c) for c in row) + " |" for row in t["table_rows"])
        for heading, body in t.get("sections", []):
            full_lines.append(f"- **{plain(heading)}:** {plain(body)}")
        full_lines.append(f"- **Source:** {t['source']}")
        for q, a in t["faqs"]:
            full_lines.append(f"  - **Q: {plain(q)}** — {plain(a)}")
        full_lines.append("")
    for g in calchive_guides.GUIDES:
        full_lines += [f"## Guide: {g['h1']} ({BASE_URL}/blog/{g['slug']})", plain(re.sub(r"</h[23]>", ": ", g["body"])), f"- **Source:** {g['source']}", ""]
    with open(os.path.join(OUT_DIR, "llms-full.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(full_lines) + "\n")

    # _redirects (clean URLs + legacy redirects)
    redirects = [
      "/calchive.html / 301",
      "/calchive / 301",
      "/index.html / 301"
    ]
    with open(os.path.join(OUT_DIR, "_redirects"), "w", encoding="utf-8") as f:
        f.write("\n".join(redirects) + "\n")
    with open(os.path.join(OUT_DIR, "_headers"), "w", encoding="utf-8") as f:
        f.write("\n".join(FONT_CACHE_HEADERS) + "\n")

if __name__ == "__main__":
    copy_fonts(OUT_DIR)
    write_ads_txt(OUT_DIR)
    build_index()
    for tool in TOOLS:
        build_tool_page(tool)
    build_legal_pages()
    build_404()
    posts = load_blog_posts()
    posts = guide_posts(next(p["style"] for p in posts if ".seo-table" in p["style"])) + posts
    build_blog_posts(posts)
    build_guides_page()
    build_seo_and_aeo_files(posts)
    print(f"Built CalcHive: index + {len(TOOLS)} calculators + {len(posts)} blog posts + 4 legal pages + 404 + sitemap/robots/llms.txt")
