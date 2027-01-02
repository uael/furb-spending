"""What each reply of each session cost. Their logs say it. What was read of them is kept, so a look reads only what is new, and a session that is deleted takes nothing out of a sum."""
import collections, glob, json, os, sqlite3, time, urllib.parse

HOME = os.environ["FURB_HOME"]
TABLES = """create table if not exists log(id text primary key, upto, changed, said);
create table if not exists reply(log, row, at, account, model, usd, plan, tokens, primary key(log, row)) without rowid;
create table if not exists share(account, kind, at, share, ends, primary key(account, kind, at)) without rowid;
create index if not exists times on reply(at)"""

def here(): return os.environ.get("FURB_SESSION", "")
def _changed(path): return max(os.stat(one).st_mtime for one in (path, path + "-wal") if os.path.exists(one))

def _kept(until):
  """The kept replies, up to date, each session by its id, and what is in no sum: the logs that the time did not reach, and those that nobody can read."""
  os.makedirs(HOME + "/spending", exist_ok=True)
  db = sqlite3.connect(HOME + "/spending/replies", timeout=3, isolation_level=None)
  db.executescript(TABLES)
  had, late, lost = {id: (upto, changed) for id, upto, changed in db.execute("select id, upto, changed from log")}, 0, []
  for path in sorted(glob.glob(HOME + "/sessions/*/log"), key=_changed, reverse=True):
    id, changed = path.split("/")[-2], _changed(path)
    upto, before = had.get(id, (0, None))
    if changed == before: continue
    if time.time() > until: late += 1; continue
    try: _reads(db, id, path, upto, changed)
    except (sqlite3.Error, ValueError, TypeError) as no: lost.append((id, no))
  return db, {id: json.loads(said) for id, said in db.execute("select id, said from log")}, late, lost

def _reads(db, id, path, upto, changed):
  """Take what is new in one log. A copy begins with the past of another session, and what that cost is not its own."""
  alone = "" if os.path.exists(path + "-wal") else "&immutable=1"  # the SQLite of macOS opens no log that rests to read it, since it may make no file beside it
  log = sqlite3.connect("file:%s?mode=ro%s" % (urllib.parse.quote(path), alone), uri=True, timeout=1)
  [said] = log.execute("select json_extract(said, '$[0]') from stands").fetchone()
  rows = log.execute("select row, at, said from log where kind = 'done' and row > ? and at >= ? and said like '[\"done\",\"reply%'", (upto, json.loads(said)["born"])).fetchall()
  log.close()
  with db:
    db.execute("begin immediate")
    for upto, at, row in rows:
      used = json.loads(row)[2]
      if not isinstance(used, dict): continue
      db.execute("insert or replace into reply values(?, ?, ?, ?, ?, ?, ?, ?)", (id, upto, at, used.get("by"), used.get("model"), used.get("usd"), bool(used.get("plan")), sum(used.get(key) or 0 for key in ("new", "written", "out"))))
      db.executemany("insert or replace into share values(?, ?, ?, ?, ?)", [(used.get("by"), kind, at, share, ends) for kind, (share, ends) in (used.get("limits") or {}).items() if ends])
    db.execute("insert or replace into log values(?, ?, ?, ?)", (id, upto, changed, said))

def _limits(db):
  """Each open limit as [its share, its end, since when it counts]. One whose share fell was lifted, so what was spent before that counts no more."""
  made = {}
  for account, kind, at, share, ends in db.execute("select * from share where ends > ? order by at", (time.time(),)):
    n, _, unit = kind.partition(" ")
    one = made.get((account, kind))
    if not one or abs(ends - one[1]) > 900: one = made[account, kind] = [share, ends, ends - (int(n) * (3600 if unit == "h" else 86400) if n.isdigit() else 7 * 86400)]
    elif share < one[0] - 0.05: one[2] = at
    one[0] = share
  return made

def _paid():
  """What a kit paid for itself: lines {"at", "usd"} in $FURB_HOME/<kit>/paid.jsonl, where usd is null when nobody told the price."""
  for path in glob.glob(HOME + "/*/paid.jsonl"):
    with open(path) as file: rows = [json.loads(row) for row in file if row.endswith("}\n")]
    if rows: yield path.split("/")[-2], min(one["at"] for one in rows), rows

def _day(at, form="%d %b"): return time.strftime(form, time.localtime(at))
def _when(at): return _day(at, "%H:%M" if _day(at) == _day(time.time()) else "%a %H:%M")
def _money(usd): return "" if not usd else "$%s" % format(usd, ",.2f") if usd >= 0.005 else "< $0.01"
def _many(n, one): return "%d %s%s" % (n, one, "" if n == 1 else "s")
def _size(n): return "%.1fM" % (n / 1e6) if n >= 1e6 else "%.0fk" % (n / 1e3)
def _lasted(s): return "%d min" % (s / 60) if s < 5400 else "%d h %d min" % divmod(s // 60, 60) if s < 172800 else "%d days" % (s / 86400)

def sums(by, days=1, into=(), done=()):
  """What all cost by one thing, as rows [its key, its name, what goes with it, [share that a subscription covers, share to pay], its numbers], the largest first.
  into holds what each reply must have, as [["model", "opus"]]. done are the tasks that ended, as [title, asked at, done at]."""
  db, names, late, lost = _kept(time.time() + 6)
  today = time.mktime(time.localtime()[:3] + (0, 0, 0, 0, 0, -1))
  since, limits = today - 86400 * (days - 1), _limits(db)
  tail = lambda id: names[id]["folder"].rstrip("/").rpartition("/")[2]
  def root(id):
    seen = set()
    while names[id]["by"] in names and id not in seen:  # a step for each parent, not for each session: this runs for each reply
      seen.add(id); id = names[id]["by"]
    return id
  for key, one in into:
    if key == "limit": since = limits.get(tuple(one.split("\t")), [0, 0, since])[2]
  def keys(log, at, account, model):
    hour = time.localtime(at)[:4 if days == 1 else 3]
    return {"agent": log, "session": root(log), "account": account or "unknown", "model": model or "unknown", "hour": str(time.mktime(hour + (0,) * (8 - len(hour)) + (-1,)))}
  sum_, all_ = collections.defaultdict(lambda: [0, 0, 0, 0, 0]), [0, 0, 0, 0, 0]  # replies, covered, to pay, with no price, tokens
  for log, _, at, account, model, usd, plan, tokens in db.execute("select * from reply where at >= ?", (since,)):
    key = keys(log, at, account, model)
    if any(one.split("\t")[0] != key["account"] if of == "limit" else one != key[of] for of, one in into): continue
    for one in all_, sum_[key.get(by)]:
      one[0], one[1 if plan else 2], one[3], one[4] = one[0] + 1, one[1 if plan else 2] + (usd or 0), one[3] + (usd is None), one[4] + tokens
  first, more, rows = "", [], []
  if by == "feature": first, more, rows = _features(done, since, db, names)
  else:
    if by == "kit":
      sum_, all_ = {}, [0, 0, 0, 0, 0]
      for kit, at, paid in _paid(): sum_[kit] = [len(paid), 0, sum(one["usd"] or 0 for one in paid), sum(one["usd"] is None for one in paid), at]
      for one in sum_.values(): all_ = [a + b for a, b in zip(all_, one)]
      more = ["Each kit since it began. What it lets an agent do counts as that agent's"] * bool(sum_)
    (_, covered, pays, unknown, _), one_ = all_, "use" if by == "kit" else "answer"
    first = _money(pays) + " to pay" if pays else "nothing to pay" if sum_ else "nothing was used"
    more = [_money(covered) + " covered by subscriptions, at list price"] * bool(covered) + ["No price is known for %s" % _many(unknown, one_)] * bool(unknown) + more
    if by == "limit":
      sum_ = {}
      for (account, kind), (share, ends, begun) in sorted(limits.items()):
        who = [(names[log]["name"], usd) for log, usd in db.execute("select log, sum(usd) from reply where account = ? and at >= ? group by log having sum(usd) > 0 order by 2 desc", (account, begun)) if log in names]
        said = ["%s %.0f%%" % (name, 100 * usd / sum(usd for _, usd in who)) for name, usd in who[:3]]
        rows.append(["%s\t%s" % (account, kind), "%s, %s" % (account, kind), ", ".join(said), [share, 0], ["%.0f%%" % (100 * share), _when(ends)]])
    whole, most = covered + pays or 1, max([a + b for _, a, b, *_ in sum_.values()] or [0]) or 1
    for key, (n, a, b, no, at) in sorted(sum_.items(), key=lambda one: -float(one[0]) if by == "hour" else -one[1][1] - one[1][2]):
      name, with_ = key, ""
      if by == "agent": name, with_ = names[key]["name"], "with " + names[root(key)]["name"] if root(key) != key else "in " + tail(key)
      if by == "session": name, with_ = names[key]["name"], "in " + tail(key)
      if by == "hour": name = _day(float(key), "%H:00" if days == 1 else "%a %d %b")
      if by == "kit": with_ = "since " + _day(at)
      rows.append([key, name, with_, [a / most, b / most], [_money(a), _money(b), _many(no, one_) if no else "", "%.0f%%" % (100 * (a + b) / whole) if a + b else ""]])
  heads = {"limit": ["used", "new at"], "feature": ["took"]}.get(by, ["covered", "to pay", "no price", "share"])
  there = [n for n in range(len(heads)) if any(row[4][n] for row in rows)]
  for row in rows: row[4] = [row[4][n] for n in there]
  if late: more.append("%s not read yet" % _many(late, "session"))
  if lost: more.append("The log of %s cannot be read" % ", ".join("%s (%s)" % (names[id]["name"] if id in names else id, no) for id, no in lost[:3]))
  return {"first": first, "more": more, "heads": [heads[n] for n in there], "rows": rows[:200], "late": late}

def _features(done, since, db, names):
  """How long people waited for what they asked for, and what all sessions of this project took meanwhile."""
  rows = sorted([ended - at, title] for title, at, ended in done if ended >= since)
  if not rows: return "", ["Nothing that a person asked for was finished in that time"], []
  here = os.path.basename(os.environ.get("FURB_PROJECT", ""))
  tokens, usd = [sum(column) for column in zip((0, 0), *[(one[1], one[2] or 0) for one in db.execute("select log, tokens, usd from reply where at >= ?", (since,)) if one[0] in names and names[one[0]]["project"] == here])]
  middle = (rows[(len(rows) - 1) // 2][0] + rows[len(rows) // 2][0]) / 2
  more = "%s done here. All work of this project took %s tokens%s for each" % (_many(len(rows), "thing"), _size(tokens / len(rows)), " and " + _money(usd / len(rows)) if usd else "")
  return _lasted(middle) + " from the wish until it works", [more], [[title, title, "", [took / (rows[-1][0] or 1), 0], [_lasted(took)]] for took, title in rows[::-1]]
