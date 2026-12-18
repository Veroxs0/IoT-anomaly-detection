# Open decisions, explained simply

This note is for the team. It says what is still undecided and how to talk about it, in plain language.

## 1. When and how do we present? — still TBC

We do not have a confirmed defence date or a confirmed format (online or in person), and we have not agreed who presents which part. Nothing has been invented. **Action:** the team must confirm these before submission. Until then, say "to be confirmed".

## 2. Which "attack we have never seen" should we lead with? — recommended: Recon

We tested attacks the model was not trained on. The results were very uneven:

- **Recon:** caught about 64 out of 100 when unseen — a good, honest headline.
- **Spoofing:** about 58 out of 100 — a reasonable second example.
- **BruteForce:** about 25 out of 100 — but only 122 rows, too few to trust.
- **Web-based:** about 76 out of 100 — but only 252 rows, also too small.
- **DDoS and DoS:** 100 out of 100 — but similar "flood" attacks were still in training, so this is not a fair unseen test.

Simple rule: **lead with Recon**, mention Spoofing second, and explain why the others are not headline claims.

## 3. Which model is "our model"? — V13 HGB first, no-IAT second

V13 HistGradientBoosting (HGB) with all 46 features is the official, protocol-chosen result. It catches about 90% of attacks on average while falsely alarming on about 1% of benign flows.

Later we built a version **without** the `IAT` feature. It has fewer false alarms, but catches fewer attacks (about 82%). Because it was made **after** the protocol, it is only a **robustness experiment**, not the model we selected.

Simple rule: say "our selected model is V13 HGB". Then say "a later no-IAT experiment reduced false alarms but lowered recall". Never swap the two around.

## 4. Do we flash the ESP32? — no, it stays unflashed

On 12 December 2026 the team decided **not** to flash the real ESP32 board. So every edge number is from a **simulator on a laptop**, not from real hardware. The Raspberry Pi numbers are assumed slowdowns, not measurements.

Simple rule: say "simulated ESP32" and "modelled Raspberry Pi". Do not say "we ran it on the device". If the team changes its mind, that is a new decision, not a detail to quietly ignore.

## 5. Why are there three different recall numbers?

All three are correct; they answer different questions:

- **90.5% (0.905)** — the average across attack types. This is the headline.
- **95.2%** — the share of individual attack flows caught (15,312 out of 16,092).
- **87.7%** — the simple average of the seven family detection rates shown on the dashboard card.

Simple rule: use **0.905** as the headline and say which number you mean every time.

## 6. Can the sealed reserve be used for the demo? — still undecided

The sealed reserve is 8,828 validation rows that were never scored. It is the cleanest "unseen data" we have, but using it consumes it. The team has not decided. Work on extending the dashboard for unseen data is out of scope here.

## 7. Business case rule

Only sourced costs are used: IBM's USD 4.99M global breach benchmark, the U.S. BLS analyst wage (USD 62.11/hour), Raspberry Pi's official list prices, and AWS's published VM rate. Anything we cannot source — mainly **how many minutes an analyst spends per alert** — is left as a blank for the customer to fill in. The old illustrative "1 false positive, 10 false negatives" figures are not used.

