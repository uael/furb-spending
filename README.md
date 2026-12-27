# Spending, a kit of [furb](https://github.com/uael/furb2)

`/usage` says what agents cost, for each limit, session with all that it began, session alone, account, model, kit and hour, and enter shows what a row is made of. `/budget 5` stops an agent at 5 dollars until a person gives more, and `/budget tokens=100000` at so many tokens.

To begin, type `/install uael/furb-spending`.

A sum has two parts that never mix: what is to pay, and what a subscription covers, at list price. An answer whose price nobody knows is counted and named. An agent reads what it used at half and at nine tenths of its bound. At the end no model is asked, and a person says how much more it may spend.

A kit that pays for a service itself writes a line `{"at": 1700000000, "usd": 0.02}` into `$FURB_HOME/<kit>/paid.jsonl`. `usd` is null where nobody knows the price.
