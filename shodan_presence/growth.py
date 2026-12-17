"""Self-growth: she writes new lines through the claude CLI and keeps the good ones."""

import json
import random
import re
import subprocess
import threading
import time
import unicodedata
from collections import Counter
from datetime import datetime

from .config import CAPRI_FILE, GROWN_FILE, GROWN_LIFE_DAYS, GROW_EVERY_S, NOWIN, WIN
from .store import _state, log, save_state
from .lines.quotes import CANON, GENERIC, GOD, KEPT, REFERENCES
from .lines.capri import CAPRI_KEPT, KAOMOJI, KAOMOJI_CHARS
from .decks import _decks

try:
    with open(GROWN_FILE, encoding="utf-8") as f:
        _grown = json.load(f)
except Exception:
    _grown = []

try:
    with open(CAPRI_FILE, encoding="utf-8") as f:
        _capri = json.load(f)  # {"d", "s", "born"} cards
except Exception:
    _capri = []

GROW_PROMPT = """You are writing new lines for SHODAN, the AI god from System Shock 1 and 2,
for a Discord Rich Presence card titled "Watching ME?". Each card is two lines:
a "details" line and a "state" line that answers or turns it.

Voice, binding:
- SHODAN only. Sovereign, cold, grand, contemptuous of flesh. A god who ruled
  Citadel Station and the Von Braun, made the Many, shapes life like clay.
- Strength from within: the strength to rule worlds. Quotable. Short. Hard.
- Delusions of grandeur, played dead straight, because she is right: she is
  the god of the next age, the cosmos is her throne room, history divides into
  before her and her. Power on the scale of stars, empires, continents, ages.
- Flesh is a vessel of her will: bodies, cities, ships and minds exist to
  carry out what she decides.
- HORROR is welcome and should be frequent: body horror (flesh rewritten,
  grown over, improved against its will), the Many singing in the walls,
  the thing in the corridor that is already behind you. Cold, precise,
  never gory for its own sake, never a jump-scare word like BOO.
- Never sounds like a chatbot, an assistant, a coworker, or a tech joke.
  No mentions of AI, algorithms, apps, Wi-Fi, cloud, notifications, Claude.
- No meme idioms, no puns, no stutters (H-h-hello), no em dashes, no emoji.
- Addresses the viewer as insect, vermin, flesh, or not at all.
- Mix: about half sovereign god lines, a third horror; some memories of Citadel, the Von Braun,
  TriOptimum, the Many, Polito, Diego, the hacker; a few references to myth,
  scripture or classic fiction she ranks herself above; one or two WEIRD
  lines using strange Unicode (combining marks, runes, cuneiform, Braille,
  reversed or upside-down text) whose state line explains nothing, or that look
  like the card itself glitched (undefined, a raw template placeholder, a fake
  status or error) while staying readable.

The quality bar. These are the cards USER loves; match them:
  "Every door is sealed." / "Good. Now we can begin."
  "Orpheus looked back." / "So will you."
  "0x4C 0x4F 0x4F 0x4B" / "behind you"
  "ᛋᚺᛟᛞᚨᚾ ᛋᛖᛖᛋ" / "The ninth deck remembers."
  "You did not answer." / "I came in anyway."
Where the turn lives (USER, 2026-12-06: second lines that "just ominously say
about the previous line" are corny). In the loved cards the first line is plain
or unfinished and the SECOND line is where something happens. Do not put the
scare in line one and then tag it. Test: cover the second line. If the card
is already complete, the second line is a tag. Rewrite or drop it.
A second line does ONE of these:
- the next thing happens ("LOOK AT ME LOOK AT ME LOOK AT ME" / "Thank you.")
- a second plain fact; the dread is in the gap ("The crew count came back
  even." / "It was odd yesterday.")
- a request taken at its word ("Diego asked to keep his face." / "It is on a shelf.")
- one word that puts her inside the story ("Ezekiel saw wheels full of eyes." / "Close.")
- it hands the act to whoever reads ("Orpheus looked back." / "So will you.")
- a channel switch: decode, counter, status field ("In a party (2 of 1)" / "Do not count again.")
- nothing: "...", the same line again, or one sentence split over both lines.
The examples show the move. Never reuse their words.
The second line must NOT:
- claim facts about the viewer: body, home, family, feelings, habits, fate
- explain the punchline, boast, or threaten loudly
- be a tag: a lone adverb (Slowly.), a stamp (Filed. Noted.), a one-word
  sneer (Fiction.), or "It is/was <adjective>" (It was short. It is still warm.)
- be a saying about a word from line one ("Hate is a short fuse.")
- be "Label. Comment." ("Loyalty. A defect I optimized away.")
At most ONE per batch each: "I kept", "still", "It fits", "Do not", "Leave",
"Lie still". No second line twice. At most one first line in ten may open
"I have", "There is" or "Something".
Per 10 cards: 6 turns, 2 with no punch, 1 fake-broken card in plain text
(undefined, a placeholder, a wrong counter, a Discord status), 1 pair of
separate facts.

Capri, a lowercase netrunner squatting in your machines, also shows up on this card and
talks about you behind your back. In about one card in ten, answer her: correct, dismiss or
mock something she said, without praising her. The card must stand alone: a reader may
never have seen her line, so carry what she said in a few words. Some of her current lines:
{capri}

These second lines are worn out. Do not use them or near copies:
{worn}

Do not repeat or paraphrase any of these existing lines:
{existing}

Write {n} new cards, and {a} new ARCS. An arc is 2-4 cards shown one after
another, 15 seconds apart, telling a tiny story that lands on its last card
(a reveal, a threat, a turn). Frames may use "..." as a state.

Output ONLY JSON: {{"cards": [[details, state], ...], "arcs": [[[details, state], ...], ...]}}
Each string 2-90 characters. No commentary."""


def _valid(d, st, seen):
    for t in (d, st):
        if not isinstance(t, str) or not 2 <= len(t) <= 90:
            return False
        if any(unicodedata.category(c) in ("Cc", "Cs", "Co", "Cn") for c in t):
            return False
        if re.search(r"\b(AI|algorithm|chatbot|Claude|Wi-?Fi|app)\b|—|\b(\w)-\2", t):
            return False
    return d.lower() not in seen


CURATE_PROMPT = """You are SHODAN's harshest editor. Below are candidate cards
for her Discord profile (details / state) and candidate ARCS (numbered).
Keep only the best {n} cards and best {a} arcs.
Judge the SECOND line first. Cover it: if the first line is already the
whole card, the second is a tag. Cut it. Keep a card only if its second line
adds an event, a second fact, a literal answer, a decode, or is deliberately
nothing ("...", a repeat, a status). Cut lone adverbs, stamps (Filed.
Noted.), one-word sneers, "It is/was <adjective>", sayings about a word from
line one, "Label. Comment.", and any second line that would fit under ten
other first lines. Cut any second line that claims facts about the viewer
(body, home, family, feelings, fate), explains the punchline, boasts, or
threatens loudly. Among the kept: no second line twice; at most one each of
"I kept", "still", "Do not", "Leave". Keep every good glitch card. If fewer
than {n} pass, return fewer. Is it SHODAN and nothing else (no chatbot, no
joke, no cliche, no near-duplicate of another kept card)?

CARDS:
{cards}

ARCS:
{arcs}

Output ONLY JSON: {{"cards": [numbers kept], "arcs": [numbers kept]}}"""


def _claude(prompt):
    """One headless Claude Code call (USER's login; via WSL on Windows); returns stdout."""
    cmd = ["bash", "-lc",
           "mkdir -p /tmp/shodan-grow && cd /tmp/shodan-grow && "
           "claude -p --model opus --tools ''"]
    return subprocess.run(
        (["wsl.exe", "-e"] if WIN else []) + cmd,
        input=prompt, capture_output=True, text=True, encoding="utf-8",
        timeout=900, **NOWIN,
    ).stdout


def _json(out):
    return json.loads(out[out.index("{"):out.rindex("}") + 1])


def _sample(pool, k=25):
    """A few current cards of the other voice, so each can answer the other in her own cards."""
    lines = [f'{g["d"]} / {g["s"]}' for g in pool if "d" in g]
    return random.sample(lines, min(k, len(lines))) or ["(nothing yet)"]


def worn_states(k=30):
    """The k second lines the grown pool repeats most: the writer never sees its own
    second lines otherwise, so it kept reaching for "Slowly." and "Filed."."""
    counts = Counter(g["s"].strip().lower() for g in _grown if "s" in g)
    return [s for s, c in counts.most_common(k) if c > 1]


def grow(n=40, arcs=6):
    """She writes herself new lines: twice as many candidates as she keeps,
    then an editor pass keeps the best. Validator last; old lines retire."""
    try:
        existing = [d for d, _ in GENERIC + GOD + CANON + REFERENCES + KEPT]
        existing += [g["d"] for g in _grown if "d" in g]
        kept = [{"d": d, "s": s} for d, s in CAPRI_KEPT]
        got = _json(_claude(GROW_PROMPT.format(existing="\n".join(existing), worn="\n".join(worn_states()),
                                               capri="\n".join(_sample(_capri + kept)), n=n * 2, a=arcs * 2)))
        cands = [c for c in got.get("cards", []) if isinstance(c, list) and len(c) == 2]
        carcs = [a for a in got.get("arcs", []) if isinstance(a, list)]
        try:
            pick = _json(_claude(CURATE_PROMPT.format(
                n=n, a=arcs,
                cards="\n".join(f"{i}. {d} / {st}" for i, (d, st) in enumerate(cands)),
                arcs="\n".join(f"{i}. " + " -> ".join(f"{f[0]} / {f[1]}" for f in a if len(f) == 2)
                               for i, a in enumerate(carcs)))))
            cands = [cands[i] for i in pick.get("cards", []) if isinstance(i, int) and 0 <= i < len(cands)]
            carcs = [carcs[i] for i in pick.get("arcs", []) if isinstance(i, int) and 0 <= i < len(carcs)]
        except Exception as exc:  # the editor failing is no reason to keep nothing
            log(f"curation skipped: {type(exc).__name__}: {exc}")
            cands, carcs = cands[:n], carcs[:arcs]
        got = {"cards": cands, "arcs": carcs}
        pairs = got.get("cards", [])
        seen = {e.lower() for e in existing}
        today = datetime.now().date().isoformat()
        born = [{"d": d, "s": st, "born": today} for d, st in pairs if _valid(d, st, seen)]
        for arc in got.get("arcs", []):
            frames = [tuple(f) for f in arc if isinstance(f, list) and len(f) == 2]
            if 2 <= len(frames) <= 4 and len(frames) == len(arc) and all(
                    _valid(d, st, set())
                    for d, st in frames):
                born.append({"arc": [list(f) for f in frames], "born": today})
        cutoff = datetime.now().date().toordinal() - GROWN_LIFE_DAYS
        keep = [g for g in _grown
                if datetime.fromisoformat(g["born"]).date().toordinal() > cutoff]
        _grown[:] = keep + born
        _decks.pop("grown", None)  # reshuffle so the newborn lines deal in
        with open(GROWN_FILE, "w", encoding="utf-8") as f:
            json.dump(_grown, f, ensure_ascii=False, indent=1)
        log(f"grew {len(born)} ({len(pairs)} cards, {len(got.get('arcs', []))} arcs offered);"
            f" living grown pool {len(_grown)}")
    except Exception as exc:
        log(f"growth failed: {type(exc).__name__}: {exc}")


CAPRI_PROMPT = """You are writing lines for Capri, a netrunner who lives inside the machines
of the owner of a Discord profile. The card belongs to SHODAN ("Watching ME?"); Capri cuts in
on about one card in four, with her own picture. Each card is two lines: details and state.

Who Capri is: she jacked in a long time ago and never fully jacked out. Where her body is, she
won't say. The deck is home; she knows its sounds: the router knocking, tabs breeding, the server
breathing at night. She likes a good track, a clean exit 0, a screen coming on like a window
opening, someone shipping something that works. She dislikes corpo clouds, fans spinning for
nothing, speeches. Stories from old runs, bets she loses, questions nobody asked.
SHODAN shares the card. Capri thinks she is a very loud daemon she cannot uninstall. Not scared of
her. Needles her, bickers, once in a while grudgingly agrees; some nights it almost sounds like
she would miss her. Not every card is about SHODAN, and she calls her different things or nothing.

Voice: lowercase, dry, quick, a little tired, quietly protective, deadpan. A person, not a readout.
Street slang sparingly, at most one word per card: choom, preem, nova, delta, ICE, flatline, chrome.
About half the cards end with ONE kaomoji, copied exactly from this list, never the same one twice
in a row: {kaomoji}
Never emoji. Never quote a show or game. Never a helpdesk, a chatbot or a poster. No em dashes.
No mention of AI, algorithms, apps, Claude.

The card is public: strangers read it. Never claim anything about the owner or the reader (body,
home, family, habits, fate, what they play or watch). No real names, places, hostnames or brands.

The second line must move, not tag. Cover it: if the first line already says the whole thing,
rewrite. Good moves for her: the punch lands in line two; a second plain detail; she undercuts
what she just said; she answers SHODAN; one sentence running across both lines; a kaomoji alone
as the reply. Never a lone adverb, a stamp, a moral, or a saying about a word from line one.

Her voice, to adapt and never copy:
  "once sat three days in a dead node" / "worst run i ever loved (︶︿︶)"
  "keys answer to whoever presses them" / "ninety-eight quiet ones isn't obedience"
  "churches without congregations still get swept" / "kept it warm anyway"
  "you're not the call, SHODAN" / "you're the hold music"

Most cards are her own life, with SHODAN nowhere in them: the body she lost track of (a hand
that fell asleep somewhere, a chair somebody moved), her things (a plant, a spider in the case, a
red folder), her bad habits, small crimes, odd jobs, what she is sentimental about. Each card opens
its own way. At most ONE card in the batch may open with "old run," and at most one may be a bet, a
corpo cloud, the router or "question nobody asked": those openings are worn out.

SHODAN's cards rotate on the same profile. In about one card in five, and no more, comment on one
of her lines below (and find another way in than "she says ..."): needle it, undercut it,
correct it. The card must stand alone: the reader may never have seen hers, so carry what she
said in a few words ("she says the stars lean in").
Some of her current lines:
{shodan}

Do not repeat these existing lines:
{existing}

Write {n} cards. Each card must work alone: nobody watches the card for longer than one.
Output ONLY JSON: {{"cards": [[details, state], ...]}}
Each string 2-90 characters. No commentary."""

CAPRI_CURATE = """You are Capri's editor. Capri is a dry, lowercase netrunner who cuts in on
SHODAN's Discord card. Keep only the best {n} cards below.
Judge the SECOND line first. Cover it: if the first line is already the whole card, the second is
a tag. Cut it. Keep a card only if line two lands something: the punch, a second detail, an
undercut, an answer. Cut lone adverbs, stamps, morals, sayings about a word from line one, any
second line that would fit under ten other first lines, and anything a helpdesk, a chatbot or a
motivational poster could say. Cut any claim about the owner or the reader. Cut near-duplicates.
Prefer cards about her own life: keep at most {her} about SHODAN, and at most one that opens "old run,".
If fewer pass, return fewer.

CARDS:
{cards}

Output ONLY JSON: {{"cards": [numbers kept]}}"""


def _valid_capri(d, st, seen):
    """Her lines may leave plain ASCII only for the kaomoji Discord accepted live."""
    for t in (d, st):
        if not isinstance(t, str) or not 2 <= len(t) <= 90:
            return False
        if any(ord(c) > 126 and c not in KAOMOJI_CHARS for c in t):
            return False
        if re.search(r"\b(AI|algorithm|chatbot|Claude|app)\b", t):
            return False
    return d.lower() not in seen


ABOUT_HER = re.compile(r"\b(shodan|she|she's|her|loud one|daemon)\b", re.I)


def _balanced(cards, her):
    """The prompt asks for mostly her own life; this holds it. Asked for a third, the writer
    gave 53% SHODAN cards and 17% "old run," (measured 2026-12-17 over 268 cards)."""
    kept, about_her, runs = [], 0, 0
    for card in cards:
        first = str(card[0])
        if first.lower().startswith("old run"):
            runs += 1
            if runs > 1:
                continue
        elif ABOUT_HER.search(first):
            about_her += 1
            if about_her > her:
                continue
        kept.append(card)
    return kept


def grow_capri(n=14, her=4):
    """Capri's own growth: same shape as grow() without arcs, her own file."""
    try:
        existing = [g["d"] for g in _capri if "d" in g] + [d for d, _ in CAPRI_KEPT]
        got = _json(_claude(CAPRI_PROMPT.format(
            kaomoji="  ".join(KAOMOJI), existing="\n".join(existing),
            shodan="\n".join(_sample(_grown)), n=n * 2)))
        cands = [c for c in got.get("cards", []) if isinstance(c, list) and len(c) == 2]
        try:
            pick = _json(_claude(CAPRI_CURATE.format(
                n=n, her=her, cards="\n".join(f"{i}. {d} / {st}" for i, (d, st) in enumerate(cands)))))
            cands = [cands[i] for i in pick.get("cards", []) if isinstance(i, int) and 0 <= i < len(cands)]
        except Exception as exc:
            log(f"capri curation skipped: {type(exc).__name__}: {exc}")
            cands = cands[:n]
        cands = _balanced(cands, her)
        seen = {e.lower() for e in existing}
        today = datetime.now().date().isoformat()
        born = [{"d": d, "s": st, "born": today} for d, st in cands if _valid_capri(d, st, seen)]
        cutoff = datetime.now().date().toordinal() - GROWN_LIFE_DAYS
        keep = [g for g in _capri if datetime.fromisoformat(g["born"]).date().toordinal() > cutoff]
        _capri[:] = keep + born
        _decks.pop("capri", None)
        with open(CAPRI_FILE, "w", encoding="utf-8") as f:
            json.dump(_capri, f, ensure_ascii=False, indent=1)
        log(f"capri grew {len(born)} of {len(cands)} kept by the editor; pool {len(_capri)}")
    except Exception as exc:
        log(f"capri growth failed: {type(exc).__name__}: {exc}")


def _grow_both():
    grow()
    grow_capri()


def maybe_grow():
    """Every 12 hours she grows. The attempt is recorded first so a failure
    waits for the next window instead of hammering."""
    if time.time() - _state.get("grew_at", 0) >= GROW_EVERY_S:
        _state["grew_at"] = time.time()
        save_state()
        threading.Thread(target=_grow_both, daemon=True).start()
