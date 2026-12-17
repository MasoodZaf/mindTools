#!/usr/bin/env python3
"""Refresh the currency converter's rates in CalcHive/app.js.

    python3 scripts/update_fx.py PKR=276.3 BDT=125 TWD=33.1

Most rates are the European Central Bank's daily reference rates. The ECB doesn't publish PKR, BDT or TWD,
so give those by hand (units per US dollar). AED, SAR, QAR and OMR are pegged to the dollar, NPR to the Indian rupee.
Then run build_calchive.py, and prepare the apps again: they carry their own copy of the rates.
"""
import datetime, os, re, subprocess, sys

APP_JS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "CalcHive", "app.js")
ECB = "https://www.ecb.europa.eu/stats/eurofxref/eurofxref-daily.xml"


def main():
    manual = {k: float(v) for k, v in (a.split("=") for a in sys.argv[1:])}
    if set(manual) != {"PKR", "BDT", "TWD"}:
        sys.exit(__doc__)
    xml = subprocess.run(["curl", "-fsS", "-m", "30", ECB], check=True, capture_output=True, text=True).stdout
    day = datetime.date.fromisoformat(re.search(r"time='([\d-]+)'", xml).group(1))
    eur = {c: float(r) for c, r in re.findall(r"currency='([A-Z]{3})' rate='([\d.]+)'", xml)}
    usd = {c: r / eur["USD"] for c, r in eur.items()} | {"EUR": 1 / eur["USD"], "USD": 1}
    usd |= {"AED": 3.6725, "SAR": 3.75, "QAR": 3.64, "OMR": 0.3845, "NPR": usd["INR"] * 1.6} | manual
    js = open(APP_JS, encoding="utf-8").read()
    codes = re.findall(r"([A-Z]{3}):", re.search(r"const FX_RATES = \{(.*?)\};", js).group(1))
    rates = ",".join(f"{c}:{float(f'{usd[c]:.5g}'):g}" for c in codes)
    js = re.sub(r"const FX_RATES = \{.*?\};", f"const FX_RATES = {{{rates}}};", js)
    js, n = re.subn(r"const FX_DATE = '.*?';", f"const FX_DATE = '{day.day} {day:%B %Y}';", js)
    assert n == 1, "FX_DATE not found"
    open(APP_JS, "w", encoding="utf-8").write(js)
    print(f"{len(codes)} rates for {day}")


if __name__ == "__main__":
    main()
