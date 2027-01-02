"""What the kit spending holds, each with its planted fault. In the folder of furb: PYTHONPATH=check uv run -q --no-project -p 3.14 python -B ../furb-spending/check.py
The plays at the end run in the real furb, once that is built: --with pyte before python"""
import json, pathlib, resource, sqlite3, time
from kit import prove

def log(w, id, *used, by="@ada", born=0, name=""):
  """The log of a session as furb writes it, with a reply for each of these."""
  path = w.folder / "home/sessions" / id / "log"
  path.parent.mkdir(parents=True, exist_ok=True)
  with sqlite3.connect(path) as db:
    db.executescript("create table if not exists log(row integer primary key, at, cause, key, by, line, kind, said); create table if not exists stands(one, said)")
    db.execute("delete from stands")
    db.execute("insert into stands values(1, ?)", [json.dumps([{"id": id, "name": name or id, "project": "project", "folder": "/x/shop", "by": by, "born": born}, {}])])
    for one in used:
      at = one.pop("at", time.time())
      db.execute("insert into log(at, cause, kind, said) values(?, 0, 'done', ?)", [at, json.dumps(["done", "reply1", {"by": "a", "model": "opus-5", "usd": 1, "plan": True, "new": 10, "out": 5, **one}, None], separators=(",", ":"))])

def ends(w, usd=0.0, **used): w.end(next(id for id in w.open if id[:5] == "reply"), {"usd": usd, "new": 100, "out": 50, "read": 9000, **used}); w.settle()

def spends(w, usd, **used):
  """One reply that cost so much."""
  if not w.replies(): w.say("Go on"); w.settle()
  before = len(w.past())
  ends(w, usd, **used)
  return w.past()[before:]

def costs(w):
  """The cost of each agent, session, account and model, where what a subscription covers is no bill"""
  log(w, "one", {"usd": 3}, {"usd": 1, "plan": False, "by": "key", "model": "glm"})
  log(w, "two", {"usd": 0.5}, {"usd": None}, by="one")
  said = w.go("await usage()")
  assert "$1.00 to pay. $3.50 covered by subscriptions, at list price. No price is known for 1 answer" in said, said
  assert "one, in shop: covered $3.00, to pay $1.00, share 89%" in said and "two, with one: covered $0.50" in said, said
  assert "one, in shop: covered $3.50, to pay $1.00, no price 1 answer, share 100%" in w.go("await usage('session')")
  assert "key: to pay $1.00" in w.go("await usage('account')") and "opus-5: covered $3.50" in w.go("await usage('model')")

def kept(w):
  """What a session cost stays in the sum when it is deleted, and a copy counts only what is its own"""
  log(w, "one", {"usd": 3})
  log(w, "copy", {"usd": 3, "at": time.time() - 50}, {"usd": 1}, born=time.time() - 9)
  assert "$4.00 covered" in w.go("await usage()")
  (w.folder / "home/sessions/one/log").unlink()
  log(w, "copy", {"usd": 1}, born=time.time() - 9)
  assert "$5.00 covered" in w.go("await usage()"), w.go("await usage()")

def limits(w):
  """Who used up a limit, since it began or a person lifted it"""
  now = time.time()
  log(w, "one", {"usd": 3, "at": now - 90, "limits": {"5 h": [0.9, now + 9000]}}, {"usd": 1, "at": now - 60, "limits": {"5 h": [0.1, now + 9000]}})
  log(w, "two", {"usd": 3, "at": now - 30, "limits": {"5 h": [0.4, now + 9000]}})
  assert "a, 5 h, two 75%, one 25%: used 40%" in w.go("await usage('limit')")

def many(w):
  """What all cost is summed in seconds, also over thousands of sessions"""
  w.put("home/spending/.keep", "")
  with sqlite3.connect(w.folder / "home/spending/replies") as db:
    db.execute("create table log(id text primary key, upto, changed, said)")
    db.execute("create table reply(log, row, at, account, model, usd, plan, tokens, primary key(log, row)) without rowid")
    db.executemany("insert into log values(?, 0, 0, ?)", [(f"s{n}", json.dumps({"id": f"s{n}", "name": f"s{n}", "project": "p", "folder": "/x", "by": "@ada"})) for n in range(5000)])
    db.executemany("insert into reply values(?, ?, ?, 'a', 'm', 1, 1, 1)", [(f"s{n % 5000}", n, time.time()) for n in range(30000)])
  took = lambda: resource.getrusage(resource.RUSAGE_CHILDREN).ru_utime  # of the processor, since the clock also counts who works beside it
  began = took()
  assert "$30,000.00 covered" in w.go("await usage()") and took() - began < 5, took() - began

def kits(w):
  """What a service of a kit cost since it began"""
  w.put("home/voice/paid.jsonl", '{"at": 1000000, "model": "x", "usd": 0.25}\n{"at": 1000009, "model": "x", "usd": null}\n')
  said = w.go("await usage('kit')")
  assert "voice, since 12 Jan: to pay $0.25, no price 1 use" in said, said

def features(w):
  """How long people wait for what they ask for, and what it takes"""
  now = time.time()
  log(w, "one", {"usd": 3, "new": 20000})
  w.go("await task('Red door', 'It is red')")
  w.go("await task('Blue door', 'It is blue')")
  w.go("await end_task('Red door', 'Red', 'touch red')")
  said = w.go("await usage('feature')")
  assert "0 min from the wish until it works. 1 thing done here. All work of this project took 20k tokens and $3.00 for each" in said and "Red door: took 0 min" in said and "Blue" not in said, said

def marks(w):
  """It reads what is left at half and at nine tenths, and at no other reply"""
  w.go("/# @ada\nbudget(10)")
  said = [spends(w, usd) for usd in (4, 2, 1, 2.5)]
  assert ["You spent" in one for one in said] == [False, True, False, True] and "$9.50 of $10.00" in said[3], said

def stops(w):
  """At its end no model is asked until a person gives more"""
  w.go("/# @ada\nbudget(1)")
  spends(w, 2)
  assert "main spent $2.00 of $1.00 that it may. How many dollars more?" in str(w.asked), w.asked
  w.say("Hello")
  w.settle()
  assert not w.replies()
  w.go("=5")
  assert w.replies() and w.heap.furb.me.may == [5, 0] and w.heap.furb.me.spent[0] == 0

def again(w):
  """A resume of a person gives as much again, and one of an agent gives nothing"""
  w.go("/# @ada\nbudget(None, 100)")
  spends(w, 2)
  w.go("/# judge\nresume()")
  w.say("Hello")
  w.settle()
  assert not w.replies()
  w.go("/# @ada\nresume()")
  assert w.replies() and w.heap.furb.me.spent[1] == 0 and not [id for id in w.open if id[:3] == "ask"]

def lifted(w):
  """A 0 ends each bound, the one in tokens too"""
  w.go("/# @ada\nbudget(None, 100)")
  assert w.heap.furb.me.may == [0, 100]
  w.go("/# @ada\nbudget(0)")
  spends(w, 2)
  assert w.heap.furb.me.may == [0, 0] and not w.asked, w.asked

def smaller(w):
  """Who has a bound from another can only make it smaller"""
  w.go("/# judge\nbudget(10)")
  assert "only make it smaller" in w.go("budget(100)") and "of $4.00" in w.go("budget(4)")

def priceless(w):
  """Where nobody knows a price it asks for tokens in place of dollars"""
  w.go("/# @ada\nbudget(5)")
  spends(w, None)
  assert "How many tokens more?" in str(w.asked)
  w.go("=5000")
  assert w.heap.furb.me.may == [0, 5000] and w.replies()

def shrinks(w):
  """The bound and what is spent of it outlive a compact, and so does the question for more"""
  w.go("/# @ada\nbudget(1)")
  spends(w, 0.6)
  w.go("forget()")
  spends(w, 0.6)
  assert "$1.20 of $1.00" in str(w.asked), w.asked

LIMIT = r"""spending window 9 | A limit leads to who used it up, and that to what it was used for
try home 'a=text say("served by a")\nlimit 3600' 'b=text say("served by b")\n'
open 70x55
type Go
key enter
see/20 served by a
type Go on
key enter
see/20 served by b
type /usage
key enter
see/20 covered by subscriptions
see/90 100%
key enter
see/20 › a, week
see main in p
see $0.01"""
COSTS = """
file ../m/cost.py def reply(ask):\\n  yield {"used": {"written": 4000, "new": 10, "out": 50, "usd": 1.25, "plan": False, "by": "key", "model": "glm"}}\\n  yield "say('It is done')" + chr(10)\\n  yield {"done": ""}\\n
$ perl -pi -e 's|model.py|cost.py|' $FURB_HOME/furb.toml
open 100x40
type Go
key enter
see/20 It is done
"""
PAYS = "spending window 9 | /usage shows the cost of each session, kit and day, what a subscription covers, and which agent uses up a limit" + COSTS + """type /usage
key enter
see/20 $1.25 to pay
key right right
see main in p
key down enter
see › main
see glm
key esc
gone › main"""
BOUND = "spending window 9 | /budget binds an agent, the window shows what is used, and the agent reads it at half and at nine tenths" + COSTS + """type /budget 3
key enter
see/20 $0.00 of $3.00
type Go on
key enter
see/20 $1.25 of $3.00
kill daemon
type Go on
key enter
see/20 $2.50 of $3.00
type Go on
key enter
see/20 How many dollars more?
holds furb log main | grep -F 'You spent $2.50 of $3.00'
wait 1
type 4
key enter
see/20 $0.00 of $4.00"""

if __name__ == "__main__":
  prove(str(pathlib.Path(__file__).resolve().parent), {
    many: ('while names[id]["by"] in names and id not in seen:', 'for _ in [n for n in names if names[id]["by"] in names]:'),
    costs: ('one[1 if plan else 2] + (usd or 0)', 'one[2] + (usd or 0)'),
    kept: ("at >= ? and said", "? is not null and said"),
    limits: ("one[2] = at", "pass"),
    kits: ('one["usd"] is None', "False"),
    marks: ("any(before < mark", "any(0 < mark"),
    stops: ('if "" not in held: pause()', ""),
    again: ('if _who()[:1] != "@"', "if False"),
    lifted: ("if usd == 0 and tokens is None: tokens = 0", ""),
    smaller: ("me.bound = not own", "me.bound = False"),
    priceless: ('used.get("usd") is None', "False"),
    shrinks: ('"spent": [0, 0]', '"spend": [0, 0]'),
  })
  tasks = pathlib.Path(__file__).resolve().parents[1] / "furb-tasks"
  if tasks.exists(): prove(f"{pathlib.Path(__file__).resolve().parent} {tasks}", {features: ('for r in done if r["state"] == "done"', "for r in done")})
  from play import prove as shows
  shows(str(pathlib.Path(__file__).resolve().parent), {
    "worth-it.limit": (LIMIT, ("own.into = [*own.into, [own.by, key_, name]]", "own.into = []")),
    "worth-it.cost": (PAYS, ("one[1 if plan else 2], one[3], one[4] =", "one[1], one[3], one[4] =")),
    "worth-it.budget": (BOUND, ("may and took >= may", "may and took > 9 * may")),
  })
