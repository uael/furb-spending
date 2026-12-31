# Spending

Shows what each session, model and account costs. You see who uses up your limits, and stop an agent with /budget at a sum that you name.

<img src="window.webp" width="760" alt="The view that /usage opens: what is to pay, what the subscription covers, and one bar for each session.">

It's a kit for [furb](https://github.com/uael/furb). In a session, type:

```
/install spending
```

## See what it costs

`/usage` begins with the limits of your accounts. Press `enter` on one to see which sessions used it up.

| Key | What it does |
| --- | --- |
| `←` `→` | groups the costs by session, agent, account, model, kit, hour or task |
| `t` | today, or the last 7 days |
| `enter` | shows what a row is made of |

What you have to pay stands apart from what a subscription covers, which is counted at list price. When nobody knows the price of a reply, the view says so and doesn't count it as zero.

## Stop an agent at a sum

| Type | What it does |
| --- | --- |
| `/budget 5` | stops this agent once it has spent another $5 |
| `/budget tokens=100000` | the same in tokens |
| `/budget` | shows what it has used |
| `/budget 0` | takes the bound away |

The agent is told at half and at 90 percent. At the end it stops and asks you how much more it may spend. For a bound that every agent starts with, open `/config` and look for `Spending`.

## Limits

- It only knows what furb spent. Other programs on the same account aren't in it.
- Costs by task need the kit [tasks](https://github.com/uael/furb-tasks). They also show how long each task took, from your request until it was done.
- The cost of each reply is kept in `~/.furb/home/spending`, even after you delete the session.
