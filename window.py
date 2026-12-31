"""spending in the window: /usage says what all cost, by what, and who used up each limit, and beside the model stands what is used of a bound."""
own = state("usage", by="limit", days=1, into=[])  # into: the rows that he went into, each as [by, key, name]
TABS = {"limit": "Limits", "session": "Sessions", "agent": "Agents", "account": "Accounts", "model": "Models", "kit": "Kits", "hour": "Hours", "feature": "Tasks"}

def tabs():
  gone = [one_[0] for one_ in own.into]
  return [by for by in TABS if not gone or by not in ("limit", "kit", "feature", *gone, *["session"] * ("agent" in gone))]
def sums():
  tasks = (look("tasks", "tasks", "") or []) if own.by == "feature" and me.kits.get("tasks", {}).get("on") else []
  return look("spending", "sums", own.by, own.days, [one[:2] for one in own.into], [[r["title"], r["at"], r["ended"]] for r in tasks if r["state"] == "done"])
def goes(by=None, days=None):
  one("Usage").at = ""
  own.update(by=by or own.by, days=days or own.days)
def enters(key_, name):
  """Show what a row is made of."""
  own.into = [*own.into, [own.by, key_, name]]
  goes(next((by for by in ("agent", "model", "account", "hour") if by in tabs()), own.by))
def limits(those):
  """The accounts as furb shows them, where a limit leads to who used it up."""
  known = {}
  for a in me.accounts:
    for limit, *_ in sorted(a["limits"], key=lambda one_: one_[1]):  # the fullest one last: it is what holds the account
      known[f"{a['of']} {a['name']} {limit}"] = known[f"{a['of']} {a['name']}"] = f"{a['name']}\t{limit}", f"{a['name']}, {limit}"
  for i in those:
    other = [("s" if name == "enter" else name, word, lambda f=f: (show_view("Accounts"), f())) for name, word, f in i.does]
    i.does = [("enter", "show who used it", lambda i=i: enters(*known[i.name])), *other] if i.name in known else [("enter", *one_[1:]) for one_ in other]
  return those

class Usage(Sheet):
  empty = "Nothing was used in that time"
  def head(self):
    got, on_ = sums() or {"first": "", "more": []}, lambda said, what, now_: (f" {said} ", "bold mark" if now_ else "dim", f"usage {what}")
    when_ = [on_("Today", "1", own.days == 1), on_("7 days", "7", own.days == 7)] if own.by != "kit" and "limit" not in [one_[0] for one_ in own.into] else []
    where = "".join(f" › {name}" for _, _, name in own.into)
    return column(text(("Usage", "bold"), *[(f"   {self.sought}", ""), ("▏", "accent")] if self.sought else [(where, "dim")], right=[*way_out(*when_), "  "], left=2, cut=True),
      text((got["first"], "bold"), ("   " * bool(got["first"]) + ". ".join(got["more"]), "dim"), left=2),
      text(*[on_("Days" if by == "hour" and own.days > 1 else TABS[by], by, by == own.by) for by in tabs()], left=1, cut=True))
  def rows(self):
    if own.by == "limit" and one("Accounts"): return limits(one("Accounts").rows())
    if not (got := sums()): return [item("", shine("Reading what each session used"))]
    heads, wide = got["heads"], me.width - 2 * edge() - 4
    size_ = [max(len(head), *[len(r[4][n]) for r in got["rows"]]) + 2 for n, head in enumerate(heads)] if got["rows"] else []
    while len(size_) > 1 and sum(size_) > wide // 2: size_.pop()
    names = min(44, wide - sum(size_) - 2, max([len(r[1]) + len(r[2]) + 2 for r in got["rows"]] or [0]))
    bar, made = wide - names - sum(size_) - 4, [item("", "", [(f"{head:>{n}}", "faint") for head, n in zip(heads, size_)])] if got["rows"] else []
    for key_, name, with_, shares, numbers in got["rows"]:
      name_ = short(name, names)
      note = short(with_, names - len(name_) - 2) if names - len(name_) - 2 >= min(6, len(with_)) else ""
      full = [round(share * bar) for share in shares] if bar >= 8 else []
      does = [("enter", "show what it is made of", lambda key_=key_, name=name: enters(key_, name))] if own.by not in ("kit", "feature") and len(tabs()) > 1 else []
      made.append(item(key_, [(name_, ""), ("  " + note, "faint"), (" " * (names - len(name_) - len(note)), "fills"), *[("━" * n, look_) for n, look_ in zip(full, ("dim", "accent"))]], [(f"{said:>{n}}", "" if head == "to pay" else "dim") for said, n, head in zip(numbers, size_, heads)], does))
    return made
  def turns(self, by): those = tabs(); goes(those[(those.index(own.by) + by) % len(those)] if own.by in those else those[0])
  def keys(self):
    those = super().keys()
    if self.sought or self.field: return those
    return [*those[:-2], ("left", "", lambda: self.turns(-1)), ("right", "by what", lambda: self.turns(1)), ("t", "today" if own.days == 7 else "7 days", lambda: goes(days=8 - own.days)), *those[-2:]]
  def ends(self):
    if self.sought or not own.into: return super().ends()
    *into, last = own.into
    own.into = into
    goes(last[0])
    self.at = last[1]

draws("usage")(lambda below: "Usage")
press("usage", tip="click to see what it cost")(lambda what: goes(days=int(what)) if what in ("1", "7") else goes(what) if what else show_view("Usage"))

@draws("model")
def bound(below):
  """What is used of the bound of this agent, beside its model."""
  (usd, tokens), (paid, took) = me.notes.get(f"spending.{view.id}") or ((0, 0), (0, 0))
  those = [(took / may, said) for took, may, said in ((paid, usd, f"${paid:,.2f} of ${usd:,.2f}"), (took, tokens, f"{took:,} of {tokens:,} tokens")) if may]
  return [*(below() or []), *[(f"   {said}", "warn" if share >= 0.8 else "dim", "budget") for share, said in sorted(those)[-1:]]]
press("budget", tip="click for another bound. Once it is spent you are asked")(lambda _: emit("edited", "/budget "))
