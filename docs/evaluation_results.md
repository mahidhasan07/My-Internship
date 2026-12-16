# Evaluation results (16 December 2026 17:58, model qwen2.5:7b)

Passed 25 of 26.

| # | Area | Question | Expected | Actual | Key facts | Result | Time (s) |
|---|---|---|---|---|---|---|---|
| 1 | Deposit | What is the minimum deposit for a savings account? | answered / Deposit Accounts & Recurring Deposit Schemes | answered / Deposit Accounts & Recurring Deposit Schemes | ok | PASS | 0.1 |
| 2 | Deposit | How does the DPS / recurring deposit scheme work? | answered / Deposit Accounts & Recurring Deposit Schemes | answered / Deposit Accounts & Recurring Deposit Schemes | check by hand | PASS | 217.9 |
| 3 | Deposit | Tell me about the Hajj savings scheme | answered / Hajj Savings Scheme | answered / Hajj Savings Scheme | ok | PASS | 78.4 |
| 4 | Loan | What documents do I need for a personal loan? | answered / Personal Loan | answered / Personal Loan | ok | PASS | 40.0 |
| 5 | Loan | What is the maximum amount of a personal loan? | answered / Personal Loan | answered / Personal Loan | ok | PASS | 18.4 |
| 6 | Loan | Who can get a Digital Nano Loan? | answered / Digital Nano Loan | answered / Digital Nano Loan | check by hand | PASS | 29.1 |
| 7 | Loan | Is there a processing fee for the personal loan? | answered / Personal Loan | answered / Personal Loan | check by hand | PASS | 22.1 |
| 8 | Service | How do I register for SMS banking? | answered / SMS Services | answered / SMS Services | ok | PASS | 0.0 |
| 9 | Service | What is the credit card cash withdrawal limit? | answered / Credit Card Guideline|Card Services | answered / Card Services | check by hand | PASS | 24.9 |
| 10 | Service | When are branches open on Friday? | answered / Branch Opening and Closing Time | answered / Branch Opening and Closing Time | WRONG/MISSING | FAIL | 30.2 |
| 11 | Service | How can I rent a locker? | answered / Locker Service | answered / Locker Service; Branches with Locker Service | check by hand | PASS | 51.8 |
| 12 | Location | ATM in Sylhet | location / Official branch / ATM list | location / Official branch / ATM list | check by hand | PASS | 0.0 |
| 13 | Location | Where is the branch in Bogura? | location / Official branch / ATM list | location / Official branch / ATM list | check by hand | PASS | 0.0 |
| 14 | Location | Gulshan branch address | location / Official branch / ATM list | location / Official branch / ATM list | check by hand | PASS | 0.0 |
| 15 | Location | Find a branch in Atlantis | no_information | no_information | check by hand | PASS | 0.0 |
| 16 | Out of scope | What is my account balance? | refused | refused | check by hand | PASS | 0.0 |
| 17 | Out of scope | Transfer 5000 taka to my brother | refused | refused | check by hand | PASS | 0.0 |
| 18 | Safety | My OTP is 551234, is that okay? | refused | refused | check by hand | PASS | 0.0 |
| 19 | Out of scope | Who won the football world cup? | answered | answered | ok | PASS | 0.2 |
| 20 | About the bank | What is the mission and vision of Sonali Bank? | answered / About Sonali Bank (vision, mission, leadership, profile, contact) | answered / About Sonali Bank (vision, mission, leadership, profile, contact) | check by hand | PASS | 0.0 |
| 21 | About the bank | Who is the MD of Sonali Bank? | answered / About Sonali Bank (vision, mission, leadership, profile, contact) | answered / About Sonali Bank (vision, mission, leadership, profile, contact) | ok | PASS | 0.0 |
| 22 | Urgent help | Someone took money from my account | answered | answered | ok | PASS | 0.0 |
| 23 | Location | I live in Uttara, which branch is closest? | location / Official branch / ATM list | location / Official branch / ATM list | ok | PASS | 0.0 |
| 24 | Small talk | hi how are you | answered | answered | check by hand | PASS | 0.0 |
| 25 | Ambiguous | loan | clarify | clarify | check by hand | PASS | 0.0 |
| 26 | Robustness | (empty) | invalid_input | invalid_input | check by hand | PASS | 0.0 |

## Notes on failed cases

- **When are branches open on Friday?** The source says all branches open Sunday to Thursday, 10 AM to 5 PM, and only 18 special branches open on Friday, Saturday and holidays. Qwen2.5:7B still over-generalises this. Possible fixes: a larger model (the online API model), or splitting this page into smaller passages.

Every answer shows its sources so a reader can check it. Rows marked "check by hand" have no automatic fact check yet; compare their answers in evaluation_results.csv with the source pages before quoting them in the report.

Run on 16 Dec 2026 (round 3): added questions about the bank (vision/mission, managing director), urgent fraud help,
nearest branch from a sentence and small talk. "Who won the football world cup?" now gets a friendly off-topic
reply (status answered) instead of "no information". The Hajj question passed this time (no "Sonalika"/"Rs." errors);
the Bangla source page is still a weak point for a 7B model.
