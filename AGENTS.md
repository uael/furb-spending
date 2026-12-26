# spending: what the replies of all sessions cost, and a bound on what one may spend

A weight is out of 100, and the strongest other way stands behind it.

| Question | Taken | Weight, and the strongest other |
|---|---|---|
| Where the numbers come from | `look.py` reads the log of each session, the newest first, and of it only the ends of replies. What it read stands in `$FURB_HOME/spending/replies`, so the next look reads only the rows after it, and a look that its time cuts gets further each time. It passes over each log whose files did not change. The furb before read 32 logs side by side, since a log waits for the disk and not for the processor: 4,000 replies took 7.3 s at a load of 265 and 2.6 s later, and 26.7 and 8.0 s with eight | 91. Nothing kept (20): it was the way until 304 logs with 17 GB took 82 s on 25 December 2026, so each look began from the first and the view stayed empty. A table by day in `crates/furb-log` (55): a step for each older log, and it knows no other session. A file that each provider writes (45): the provider of a stranger writes none |
| Whose limit is told | The share of an agent is of what furb spent on that account since the limit began | 90. Of all use of the account, beside what other programs spend there (0): Claude and ChatGPT tell a share of the whole limit alone, rounded to 1 %, so other use hides in the same step, and the transcripts of Claude Code name no account. A guess that looks like a number is worse than none |
| What a price means | What a subscription covers, what is to pay and what has no price stand apart, and a price that nobody told is never zero | 92. One sum (10): he takes a list price for a bill |
| What stands first in the view | What is to pay, alone in bold, `nothing to pay` when it is none, and after it in dim what subscriptions cover at list price | 92. The whole sum in bold (20): with a subscription it reads as a bill |
| What a feature takes, `by="feature"` | The minutes from the words of a person until a proof, from the list of the kit `tasks`, with the median first, and the tokens of all sessions of the project divided by what was finished | 84. The tokens of each task alone (55): most work is handed on by asks that name none, and one agent works on several at once, so such a number is made up. From the first edit on (40): he waits longer than that |
| What a kit cost, `by="kit"` | Since it began: what the kit wrote into `$FURB_HOME/<kit>/paid.jsonl` as `{"at", "usd"}`, with `null` for a price that nobody told. In the furb before also all of an agent that the kit began, and of each one that such an agent began | 86. The seven days of the other tabs (40): he asks what a kit cost at all. What a kit asks the agent itself, as before a compaction, counts as that agent's, and the view says so: no row of the log names who asked |

- The log of a copy begins with the whole past of its source, so a sum over logs counts those replies again for each copy: 674 dollars were 584. Only what stands after its birth, `born` in the table `stands`, is its own.
- A limit that a person lifted keeps its end while its share falls. So what was spent before a fall of more than 5 hundredths counts no more.
- What the sum lacks stands in its first line. At its end, below 30 rows, a sum of $419 in place of $1,424 was read as the whole.
- **Where the dollars go**, and not only whose they are, no program says now. On 24 December 2026, 18,113 replies of Claude for $1,588: 32 % what programs print and later replies carry, 27 % texts that stand in each past, 23 % output, half of it thought. Looked at and no cause: the limit of a compaction, since 215,000 tokens in place of 250,000 save under 2 %, and a text that stands twice in one past, $2.
- **What is kept is a truth of its own only where the log is gone**: what it read of one that was deleted or moved away stays in the sums (90), since that money was spent. To read the logs again alone (20) took $176 from a day of $3,388 when 477 agents that had ended were moved out of a session. furb writes no row a second time, so what was read once stays right.
- **A look begins no log after 6 s, whatever a disk does** (90): the session gives it 10, and one passed them at a load of 230 where the reads alone had a bound. Which step took the time is not known, and a warm look took 1 to 3 s at a load of 115. So the wait for each log has its bound too. What was not read is told in the view, which asks again after 10 s.
- In a narrow window the names have their room before the bar (88): cut at 14 letters, `garden-qa-images` and `garden-qa-imports` read alike.

## The budget: a bound on what an agent may spend

- **At its end** it asks a person with a call that comes first, so no model is asked and each window shows who can act (90). To hold an agent for another reason is `pause()`. A state `paused` in the engine (45) is a second way to stand still, with a silence of its own. To tell the model its budget in place of that (30) lets it pass it, so it is told beside the bound: at half and at nine tenths, since a line at each reply (45) costs tokens in each later request.
- **Who has a bound from another can only make it smaller** (88): since it reads how near the end is, `budget(100)` of its own would be its way out. A bound that it gave itself is its own.
- **`name` binds another agent by a program there** (86), since the kit can be off in it. A share of the window that a model reads (0) is no unit here: the kit `compact` holds each agent far below it, and one that stopped there would stand still for a night.
- **A bound in dollars and one in tokens hold side by side** (88): `budget()`, an answer and a press change the one that they name, and what was spent of the other stays. Who answers 0 to the question for more gives nothing, so the agent stands still until `/resume` or `/budget`: 0 as `no bound` (0) let an agent spend without end after a person had said no more.
- **What is used of it** stands beside the model of the agent that he talks to, and a press gives another bound:

| Option | Weight | Why |
|---|---|---|
| **A note `spending.<id>` that each window has, by the line `note` of the protocol** | taken now | It says what the kit itself counts, and a restart keeps it. In the furb before one open call to people with the state `budget`, made anew after each reply (86), since a window had no notes then. |
| The window counts the prices of the replies | 40 | It holds a part of the past alone, so its sum is too small in a long session, and it knows no bound that an agent gave itself. |
| A row among the limits in the side | 55 | Those belong to accounts, and this one to the agent that he looks at. |
