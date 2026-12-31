"""spending: says what all sessions cost and who used up a limit, and bounds what an agent may spend."""
COMMANDS = {"budget": "Stop this agent at so many dollars, or at tokens=100000, until you say that it may spend more"}
MARKS = 0.5, 0.9  # a line at each reply would cost tokens in each later one
vars(me).update({"may": None, "spent": [0, 0], "bound": False, "holds": [], "at": ["", ""]} | vars(me))  # bound: another one gave it. holds: the question for more, and what budget() gets of its answer. at: the name and the id of this session

async def usage(by="agent", days=1):
  """What all cost today, or in the last days=7, at list price, by "agent", "session", "account", "model", "kit" or "hour". by="limit" says who used up each limit, and by="feature" how long one took here from the wish until it worked."""
  done = await call("look", "tasks", "tasks", [""]) if by == "feature" and "tasks" in kits else []
  got = await call("look", __name__, "sums", [by, days, [], [[r["title"], r["at"], r["ended"]] for r in done if r["state"] == "done"]])
  rows = [f"{name}{', ' * bool(with_)}{with_}: {', '.join(f'{head} {said}' for head, said in zip(got['heads'], numbers) if said)}" for _, name, with_, _, numbers in got["rows"][:40]]
  return "\n".join(filter(None, [". ".join(filter(None, [got["first"], *got["more"]])), *rows]))

def budget(usd: float = None, tokens: int = None, name: "session" = ""):
  """Bind yourself, or the agent of that name: what it may spend from now on, in dollars or in tokens that came from no cache. It reads that at half and at nine tenths, and at the end stands still until a person gives more. 0 ends a bound, and with neither you see what is used."""
  if name not in ("", me.name): return call("furb", {"do": "run", "in": name, "code": f"budget({usd!r}, {tokens!r})\n"})
  if usd == 0 and tokens is None: tokens = 0
  if (usd, tokens) != (None, None):
    own, had = _who() == me.name, _may()
    if own and me.bound and any(was and now is not None and not 0 < now <= was - took for was, now, took in zip(had, (usd, tokens), me.spent)): raise Refused("Another one gave you this bound, so you can only make it smaller")
    me.bound = not own
    me.may = [was if now is None else now for was, now in zip(had, (usd, tokens))]
    me.spent = [took if now is None else 0 for took, now in zip(me.spent, (usd, tokens))]
    if me.holds and not _over():
      a, me.holds = calls.get(me.holds[0]), []
      if a: a.cancel()
      if "" in held: below["resume"]("")
    start(_tells)
  said = " and ".join(_used())
  return f"{me.name} spent {said}. /budget 5 or /budget tokens=100000 counts from zero, and 0 ends a bound" if said else f"{me.name} may spend without a bound. /budget 5 stops it at $5, and /budget tokens=100000 at so many tokens"

def resume(name=""):
  if str(name) or not me.holds: return below["resume"](name)
  if _who()[:1] != "@": raise Refused(f"What {me.name} may spend is spent, so only a person lets it go on")
  return budget(*_may())  # as much again

def _may(): return me.may or [settings["usd"], settings["tokens"]]
def _who():
  """Whose program this is: a reply is this agent, and any other one is of the hand that gave it."""
  return me.name if program.get()[:5] == "reply" else hand.get()
def _used():
  (usd, tokens), (paid, took) = _may(), me.spent
  return [f"${paid:,.2f} of ${usd:,.2f}"] * bool(usd) + [f"{took:,} of {tokens:,} tokens"] * bool(tokens)
def _over(): return next((n for n, (may, took) in enumerate(zip(_may(), me.spent)) if may and took >= may), None) is not None

async def _tells():
  """What is used of the bound, for each window."""
  if me.at[0] != me.name: me.at = [me.name, await call("look", __name__, "here", [])]  # a copy has another one
  await call("furb", {"do": "note", "name": f"spending.{me.at[1]}", "value": [_may(), me.spent] if any(_may()) else None})

async def _holds(why=""):
  """No model is asked until a person gives more. By his 0 it stands still, and /resume or /budget let it go on at any time."""
  if not me.holds or me.holds[0] not in calls:
    if "" not in held: pause()
    dollars = not why and 0 < _may()[0] <= me.spent[0]
    a = ask(float if dollars else int, (why or f"{me.name} spent {_used()[0 if dollars else -1]} that it may.") + f" How many {'dollars' if dollars else 'tokens'} more?", "@people")
    me.holds = [a.id, ["more", None] if dollars else [0 if why else None, "more"]]  # what budget() gets then
  a, given = calls[me.holds[0]], me.holds[1]
  try: more = await a
  except Refused: return
  if more > 0: budget(*(more if one == "more" else one for one in given))

@on("done")
def _counts(id, used=None, *_):
  if id[:5] != "reply" or not isinstance(used, dict): return
  was, may = me.spent, _may()
  me.spent = [was[0] + (used.get("usd") or 0), was[1] + sum(used.get(key) or 0 for key in ("new", "written", "out"))]
  if not any(may): return
  start(_tells)
  if _over(): start(_holds)
  elif may[0] and used.get("usd") is None and used.get("out"): start(_holds, f"{me.name} may spend ${may[0]}, but nobody knows what its model costs.")
  elif any(before < mark * one <= now for before, now, one in zip(was, me.spent, may) if one for mark in MARKS):
    tell("spending", f"You spent {' and '.join(_used())} that you may. At its end you stand still until a person gives more, so do first what matters most, and begin nothing that the rest does not pay for")

@on("begin")
def _again(*_):
  if me.holds: start(_holds)
