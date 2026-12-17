# Evaluation results (17 December 2026 12:12, model qwen2.5:7b)

Passed 25 of 26.

| # | Area | Question | Expected | Actual | Key facts | Result | Time (s) |
|---|---|---|---|---|---|---|---|
| 1 | Deposit | What is the minimum deposit for a savings account? | answered / Deposit Accounts & Recurring Deposit Schemes | answered / Deposit Accounts & Recurring Deposit Schemes | ok | PASS | 0.1 |
| 2 | Deposit | How does the DPS / recurring deposit scheme work? | answered / Deposit Accounts & Recurring Deposit Schemes | answered / Deposit Accounts & Recurring Deposit Schemes | check by hand | PASS | 0.0 |
| 3 | Deposit | Tell me about the Hajj savings scheme | answered / Hajj Savings Scheme | answered / Hajj Savings Scheme | ok | PASS | 0.0 |
| 4 | Loan | What documents do I need for a personal loan? | answered / Personal Loan | answered / Personal Loan | ok | PASS | 0.0 |
| 5 | Loan | What is the maximum amount of a personal loan? | answered / Personal Loan | answered / Personal Loan | ok | PASS | 0.0 |
| 6 | Loan | Who can get a Digital Nano Loan? | answered / Digital Nano Loan | answered / Digital Nano Loan | check by hand | PASS | 18.2 |
| 7 | Loan | Is there a processing fee for the personal loan? | answered / Personal Loan | answered / Personal Loan | check by hand | PASS | 0.0 |
| 8 | Service | How do I register for SMS banking? | answered / SMS Services | answered / SMS Services | ok | PASS | 0.0 |
| 9 | Service | What is the credit card cash withdrawal limit? | answered / Credit Card Guideline|Card Services | answered / Card Services | check by hand | PASS | 4.8 |
| 10 | Service | When are branches open on Friday? | answered / Branch Opening and Closing Time | answered / Branch Opening and Closing Time | WRONG/MISSING | FAIL | 5.9 |
| 11 | Service | How can I rent a locker? | answered / Locker Service | answered / Locker Service; Branches with Locker Service | check by hand | PASS | 22.7 |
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

**Note on the one failure (Friday hours):** the documents only list Sunday–Thursday banking hours, and the local model says branches follow the same hours on Friday instead of saying they are closed. Guide and learned-memory answers returned in under a second; only questions that need the local model took longer (60-second cap).
