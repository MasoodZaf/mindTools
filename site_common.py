"""Things CalcHive and WordKit share: self-hosted fonts, the publisher's details, and the
privacy and terms wording. The apps show the same pages (mobile/prepare_www.py), so every
statement here has to be true for both the website and the apps."""
import os
import shutil

ROOT = os.path.dirname(os.path.abspath(__file__))
FONT_SRC = os.path.join(ROOT, "mobile", "shared", "fonts")
COMPANY = "ORYXEN LABS (SMC-PRIVATE) LIMITED"
EMAIL = "support@oryxenlabs.com"
MAILTO = f'<a href="mailto:{EMAIL}">{EMAIL}</a>'

# Variable fonts (weights 400-700). The first file of each family covers plain English text;
# the second adds accented letters and currency signs such as the rupee.
FONTS = {
    "DM Sans": ("rP2Yp2ywxg089UriI5-g4vlH9VoD8Cmcqbu0-K6z9mXg.woff2", "rP2Yp2ywxg089UriI5-g4vlH9VoD8Cmcqbu6-K6z9mXgjU0.woff2"),
    "Space Grotesk": ("V8mDoQDjQSkFtoMM3T6r8E7mPbF4C_k3HqU.woff2", "V8mDoQDjQSkFtoMM3T6r8E7mPb94C_k3HqUtEw.woff2"),
}
LATIN = "U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD"
LATIN_EXT = "U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF"

FONT_HEAD = "\n".join(
    f'<link rel="preload" href="/fonts/{latin}" as="font" type="font/woff2" crossorigin>' for latin, _ in FONTS.values()
) + "\n<style>" + "".join(
    f"@font-face{{font-family:'{family}';font-weight:400 700;font-display:swap;src:url(/fonts/{name}) format('woff2');unicode-range:{chars}}}"
    for family, files in FONTS.items() for name, chars in zip(files, (LATIN, LATIN_EXT))
) + "</style>"

FONT_CACHE_HEADERS = ["/fonts/*", "  Cache-Control: public, max-age=31536000, immutable"]


def copy_fonts(out_dir):
    dest = os.path.join(out_dir, "fonts")
    os.makedirs(dest, exist_ok=True)
    for files in FONTS.values():
        for name in files:
            shutil.copy(os.path.join(FONT_SRC, name), dest)


# Tells ad buyers that only this Google account may sell ads on the sites (ads.txt) and in the apps (app-ads.txt).
ADS_TXT = "google.com, pub-5150877943376717, DIRECT, f08c47fec0942fa0\n"


def write_ads_txt(out_dir):
    for name in ("ads.txt", "app-ads.txt"):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            f.write(ADS_TXT)


ORG_ID = "https://oryxenlabs.com/#organization"
ORGANIZATION = {
    "@type": "Organization", "@id": ORG_ID, "name": "Oryxen Labs", "legalName": COMPANY,
    "url": "https://oryxenlabs.com", "email": EMAIL,
}
PUBLISHER = {"@type": "Organization", "@id": ORG_ID, "name": "Oryxen Labs", "url": "https://oryxenlabs.com"}


def privacy_html(name, domain, device_html, extra_html, ads_promise):
    return f"""<h1>Privacy Policy</h1>
       <p><em>Last updated: 8 December 2026</em></p>
       <p>This policy covers the {name} website (<strong>{domain}</strong>) and the {name} apps for iPhone, iPad and Android. {name} is published by {COMPANY} ("Oryxen Labs", "we"). You don't need an account, and we don't ask for your name, email address or phone number.</p>
       <h2>1. What stays on your device</h2>
       {device_html}
       <h2>2. What leaves your device</h2>
       <ul>
         {extra_html}
         <li><strong>Website visits:</strong> our hosting provider, Cloudflare, processes your IP address, browser type and the page you asked for, so it can deliver the site and keep it secure. The apps carry their screens inside the app and don't load them from our website.</li>
         <li><strong>Emails you send us:</strong> we use your address and message only to reply and fix the problem.</li>
       </ul>
       <h2>3. Advertising</h2>
       <p>{name} doesn't show ads today. We plan to add them to the website and the apps, because ads are what will keep {name} free. Once ads are running, this is how they will work:</p>
       <ul>
         <li><strong>On the website</strong> we plan to use Google AdSense. Third-party vendors, including Google, use cookies to serve ads based on your earlier visits to this and other websites. They may also use web beacons and your IP address.</li>
         <li><strong>In the apps</strong> we plan to use Google AdMob. It can collect your device's advertising ID, IP address, approximate location worked out from the IP address, how you interact with ads, and crash and performance data.</li>
         <li><strong>Your choice:</strong> in the European Economic Area, the UK and Switzerland we will ask for your consent before ads use cookies or your advertising ID. On iPhone and iPad, ads can track you across other companies' apps and websites only if you allow it when iOS asks.</li>
         <li><strong>Turning off personalised ads:</strong> use <a href="https://myadcenter.google.com" rel="noopener noreferrer" target="_blank">Google My Ad Center</a> or <a href="https://www.aboutads.info/choices" rel="noopener noreferrer" target="_blank">aboutads.info</a>. On Android you can also delete your advertising ID in Settings. You will still see ads, but they won't be based on your interests.</li>
         <li><strong>{ads_promise}</strong></li>
       </ul>
       <p>Google explains how it uses this information at <a href="https://policies.google.com/technologies/partner-sites" rel="noopener noreferrer" target="_blank">How Google uses information from sites or apps that use its services</a>.</p>
       <h2>4. Children</h2>
       <p>{name} is meant for a general audience and isn't directed at children under 13. We don't knowingly collect personal information from children. If you think a child has sent us some, email us and we will delete it.</p>
       <h2>5. Deleting your data and your rights</h2>
       <p>To delete what {name} has saved, clear this site's data in your browser, or uninstall the app. Depending on where you live, you may also have the right to see, correct or delete personal information we hold, or to object to how it is used. Email us and we will help.</p>
       <h2>6. Changes and contact</h2>
       <p>If this policy changes, we will update this page and the date at the top. Questions or requests: {MAILTO}.</p>"""


def terms_intro(name, domain):
    return f"""<p><em>Last updated: 8 December 2026</em></p>
       <p>These terms apply to the {name} website (<strong>{domain}</strong>) and the {name} apps for iPhone, iPad and Android. {name} is published by {COMPANY} ("Oryxen Labs"). By using {name}, you agree to them.</p>"""


def terms_end(name, start):
    return f"""<h2>{start}. Free Service, Advertising &amp; Availability</h2>
       <p>{name} is free to use and may show advertising. Advertisers are responsible for their own products and claims; an ad is not our recommendation. We work to keep {name} accurate and available, but it is provided "as is" and we can't promise it will always be error-free or online. Nothing in these terms limits rights you have under the consumer law of your country.</p>
       <h2>{start + 1}. Contact</h2>
       <p>Questions about these terms: {MAILTO}.</p>"""
