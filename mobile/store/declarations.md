# Store declarations (proposed answers, for approval before anything is declared)

The same answers fit both apps unless noted. They describe the public build, where AdMob shows real
ads. Ad data answers follow Google's own pages:
https://developers.google.com/admob/android/privacy/play-data-disclosure and
https://developers.google.com/admob/ios/privacy/data-disclosure

## Google Play

| Question | Answer |
|---|---|
| Privacy policy | https://wordkitapp.com/privacy, https://thecalchive.com/privacy |
| App access | Everything is available without signing in |
| Ads | Yes, contains ads |
| Advertising ID | Yes, for advertising, analytics and fraud prevention |
| Target audience | 16 and over; not designed for children |
| Government app, news app | No |
| Financial features (CalcHive) | "Other", with the text below. "None" got the app rejected on 15 December 2026 |
| Health features (CalcHive) | Yes: BMI, calories, sleep and due date. Not a medical device. WordKit: none |
| Content rating | No violence, sexual content, drugs, gambling, user chat or location sharing |
| Content rating: language | WordKit: minor profanities, rarely (the word list has a few mild swear words). CalcHive: none |

Financial features text (CalcHive), approved by the owner on 15 December 2026:

> Calculators only: loan EMI, mortgage, compound interest, investment return, debt payoff, net worth, income tax, salary and currency conversion. Results are estimates worked out on the device. The app does not offer, arrange or advertise its own loans, accounts, payments, investments or financial advice.

Data safety: collected and shared by the ad SDK, encrypted in transit, for advertising, analytics
and fraud prevention:

- Approximate location (worked out from the IP address)
- App interactions
- Crash logs and diagnostics
- Device or other IDs

Calculator inputs, letters and favourites stay on the device, so they are not declared.

## Apple

App privacy, taken from the privacy manifests of the Google SDKs inside WordKit iOS build 5. Purposes:
third-party advertising, developer advertising and analytics, except crash data (analytics only). The
consent SDK adds "app functionality" to location, performance and product interaction.

| Data | Linked to the person | Used for tracking |
|---|---|---|
| Coarse location | Yes | No |
| Device ID | Yes | Yes |
| Product interaction | Yes | No |
| Advertising data | Yes | No |
| Performance, crash and other diagnostic data | No | No |

Age rating: answer "none" to all content questions and "yes" to advertising, with one exception each:
WordKit has infrequent profanity (word list) and CalcHive has health topics. Both are 9+. Trader status waits for the company-name change on the Apple account.
