"""Writers' room for the blocky story reels: pitch many ideas, judge them harshly, script the winner as a shot list.

Three cheap LLM calls per story: pitch (12 premises, hot), judge (cold, harsh), script (shot list + punch-up).
Output is validated into the exact format town.py renders.
"""
import json, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from writer import _llm
from common import log

CAST = {
    "dex": "orange hoodie, spiky hair, confident idiot, always one step behind",
    "mira": "purple jacket, ponytail, scheming genius, morally flexible",
    "gus": "big guy, green tank top, cap, gentle, terrifyingly literal",
    "nana": "grandma, pink cardigan, sweet on the surface, secretly the most dangerous person in town",
    "kai": "blue tee, chill, knows something nobody else knows, says very little",
    "boss": "suit and red tie, the mayor / a strict adult, unbothered",
    "mom": "the narrator's mom, calm, knows more than she says",
    "dad": "the narrator's dad, jokey, doesn't believe the rules",
    "thing": "the creature: tall, thin, grey, no face (eyes can glow red). Never explain it fully",
}
SETS = {"street": "suburban street with houses, a red car, trees",
        "room": "bedroom with bed, desk, TV, window",
        "class": "classroom with desks, chalkboard, teacher desk",
        "party": "dark party room, disco floor, speakers, coloured lights",
        "woods": "dark forest of tall blocky trees at the edge of town",
        "square": "town square with a stone statue on a pedestal, lamp posts, old buildings"}
TIMES = ["day", "dusk", "night"]
FX = ["", "red", "flash", "dark"]
ACTS = ["idle", "walk", "run", "talk", "yell", "laugh", "shock", "cry", "wave", "point", "facepalm", "shrug",
        "dance", "sit", "fall", "stare", "slam", "scared", "look", "creep", "jump", "spin", "eat", "throw", "panic", "celebrate", "sneak", "hold", "reach"]
EXPRS = ["neutral", "happy", "laugh", "shock", "sad", "angry", "smug", "blank", "scared"]
CAMS = ["wide", "medium", "close", "low", "high", "full", "ots"]
SFX = ["", "hit", "riser", "boom", "whoosh", "crickets", "knock", "sting", "gasp"]
SPOTS = {"left": -3.6, "center": 0, "right": 3.6, "farleft": -7, "farright": 7}
BASE_Z = {"street": 3, "room": -1, "class": -4.8, "party": 1, "woods": 0, "square": -4}

STORY = """You are the writers' room for "In this world": 2-minute vertical story reels acted by blocky toy characters.
The format behind the biggest channel of this kind (20-34M views a Short, studied from full transcripts):
1. "In this world, <one strange rule>." (powers, keys, doors, colours, names, what you eat...) The rule must be VISUAL.
2. Three quick examples with names and specifics ("Bram's key opens the bakery, so he gets free bread forever.").
3. "And there's only one rule: ..." then "But here's the weird part: ..." (a mystery nobody explains).
4. "Me? ..." / "My name is ...": the narrator kid got the WORST, most useless version (a key to the broom cupboard).
   A bully or rival got the best one and mocks them (a nickname that sticks).
5. A disaster hits the town. Every strong kid's power fails one by one.
6. The useless power turns out to be the only thing that works, because of a detail set up earlier. The weird part is explained.
7. The town sees it. The last line pays off the nickname or the rule.
Tone: wonder plus funny, warm, a little eerie; first person; short clear sentences; specific names and numbers.
Length: 380-420 words, about 2 minutes. A NEW SHOT ON ALMOST EVERY SENTENCE (45-70 shots) - that's what keeps people watching.
Title: 3-6 words plus exactly one emoji at the end.
Voice direction tags you may put at the start of a line: [excited] [whisper] [sad] [angry] [shouting] [scared] [dramatic].
Not allowed: real people, brands, games, gore, self-harm, sexual content, AI/technology.
Reply with JSON only."""
from gold_clever import CLEVER
STORY += "\nExample at the level we need (ours; don't reuse):\n" + "\n".join(x["line"].replace("*", "") for x in CLEVER[0]["shots"]) + "\n"


def _cast_txt():
    return "\n".join(f"- {k}: {v}" for k, v in CAST.items())


def pitch(n=12, inspiration="", avoid=()):
    user = (f"Pitch {n} completely different episodes. Each needs a rule nobody has used before, a price, a mid twist and a final "
            f"line that flips everything. Follow the In-this-world format: a visual rule, the narrator gets the useless version, a disaster where only it works. Cast:\n{_cast_txt()}\n"
            f"Places: {', '.join(SETS)}.\n"
            + (f"Things trending right now you may riff on (don't copy): {inspiration}\n" if inspiration else "")
            + (f"Do NOT reuse these: {'; '.join(avoid)}\n" if avoid else "")
            + 'JSON: {"ideas":[{"rule":"In this town, ...","price":"...","twist1":"...","ending":"the final line, word for word"}]}')
    return _llm(STORY, user, 5000, temperature=1.0, effort="medium").get("ideas", [])


def judge(ideas, k=1):
    listing = "\n".join(f"{i}. {x.get('rule')} | twist: {x.get('twist1')} | ending: {x.get('ending')}" for i, x in enumerate(ideas))
    user = (f"You are now the harshest comedy editor alive. Most of these are not funny. Score each 1-10 on: hook in 2 seconds, dread/curiosity, how hard the final line flips everything, rewatch/share. "
            f"clarity in 2 seconds, rewatch/share. Then pick the best {k}. For each pick, give 2 concrete punch-up notes "
            f"(what to make weirder, sharper, or more specific; a better ending if you can see one).\n{listing}\n"
            'JSON: {"scores":[{"i":0,"total":0}],"picks":[{"i":0,"notes":["...","..."]}]}')
    r = _llm(STORY, user, 3500, temperature=0.2, effort="medium")
    return [(ideas[p["i"]], p.get("notes", [])) for p in r.get("picks", []) if 0 <= p.get("i", -1) < len(ideas)][:k]


def script(idea, notes):
    """Step 1: the story as plain sentences (quality first). Step 2: a shot breakdown, a few lines at a time."""
    user = (f"Write the full episode. Idea: {json.dumps(idea)}\nEditor notes: {json.dumps(notes)}\n"
            f"Cast you can use (blocky toy characters):\n{_cast_txt()}\n"
            "Follow the format exactly, beat by beat. 380-420 words, one sentence per line, each 5-16 words, natural and vivid, "
            "first person. Never repeat a beat. Exactly one climax. End on the payoff line and stop. "
            "Wrap 1-2 key words per line in *stars*. You may start a line with a voice tag like [whisper] or [excited]. "
            "Use brand-new names, numbers and details (nothing from the example episode).\n"
            'JSON: {"title":"3-6 words + 1 emoji","caption":"short post caption","hashtags":["..."],"lines":["In this world, ..."]}')
    for attempt in range(3):
        try:
            r = _llm(STORY, user, 9000, temperature=0.8, effort="medium")
            if len(r.get("lines") or []) >= 25:
                break
            log(f"script too short ({len(r.get('lines') or [])} lines), retrying")
        except Exception as e:
            log(f"script try {attempt + 1} failed:", str(e)[:120])
    else:
        raise RuntimeError("could not write the script")
    lines = [str(x).strip() for x in r["lines"] if str(x).strip()][:80]
    r = {k: r.get(k) for k in ("title", "caption", "hashtags")}
    r["shots"] = [{"line": l} for l in lines]
    return r


def breakdown(draft):
    """Shot list for already-written lines, in small batches so the free model stays sharp."""
    lines = [x["line"] for x in draft["shots"]]
    shots, prev = [], ""
    for i in range(0, len(lines), 10):
        part = lines[i:i + 10]
        user = (f"Make the shot list for these narrator lines (numbered from {i + 1}). One shot per line, same order, same count ({len(part)}).\n"
                + "\n".join(f"{i + 1 + n}. {l}" for n, l in enumerate(part)) +
                (f"\nPrevious shot for continuity: {prev}\n" if prev else "\n") +
                f"Cast:\n{_cast_txt()}\nPlaces: {json.dumps(SETS)}\n"
                "SHOW, DON'T TELL: every object a line mentions MUST be in that shot's props, and the characters must DO the line "
                "(eat, throw, run, panic, celebrate, hold the thing). At least 2 actors in every shot except close-ups; nobody idle. "
                "About 1 shot in 4 is an insert close-up of the key object (cam on: 'prop'). Vary the camera every shot. "
                "time: day/dusk/night. fx: red/flash/dark or empty. sfx (sparingly): riser, hit, whoosh, knock, sting, gasp.\n"
                f"actors: id, spot ({'/'.join(SPOTS)}), face ('cam','left','right' or an actor id), act ({'/'.join(ACTS)}), expr ({'/'.join(EXPRS)}), optional enter left/right.\n"
                'props: [{"item":"short name","emoji":"one emoji","where":"hand|front|ground|pile|rain|giant","holder":"actor id if hand","size":1}]\n'
                'JSON: {"shots":[{"set":"street","time":"day","fx":"","sfx":"","cam":{"type":"medium","on":"dex","push":0.2,"shake":0},'
                '"actors":[{"id":"dex","spot":"center","face":"cam","act":"talk","expr":"happy"}],"props":[]}]}')
        got = []
        for attempt in range(3):
            try:
                got = _llm(STORY, user, 4500, temperature=0.5, effort="low").get("shots") or []
                if got:
                    break
            except Exception as e:
                log(f"breakdown {i}: try {attempt + 1} failed:", str(e)[:120])
        for n, l in enumerate(part):
            sh = dict(got[n]) if n < len(got) and isinstance(got[n], dict) else (dict(shots[-1]) if shots else {})
            sh["line"] = l
            shots.append(sh)
        prev = json.dumps({k: shots[-1].get(k) for k in ("set", "time", "actors")})[:400]
    draft["shots"] = shots
    return draft


def punch_up(draft):
    """Rewrite only the spoken lines (small request, fits the free limits); the visuals of each shot stay."""
    shots = draft.get("shots", [])
    lines = [x.get("line") or "" for x in shots]
    user = ("Here are the narrator lines of a draft episode, one per shot. Make it FUNNIER and clearer: "
            "natural full sentences (6-16 words), a joke at least every 10 seconds, specific numbers and names, a clear deadline, "
            "a loophole twist that was set up by earlier lines, and a final line that is a callback and the last laugh. "
            "Keep exactly the same number of lines and keep each line about the same moment as before (the visuals are already made). "
            "Keep *stars* around 1-2 key words per line and keep any [tags].\n"
            + json.dumps(lines, ensure_ascii=False) +
            '\nJSON: {"lines":["..."]}')
    try:
        new = _llm(STORY, user, 6000, temperature=0.7, effort="medium").get("lines") or []
    except Exception as e:
        log("punch-up skipped:", str(e)[:120])
        return draft
    if len(new) != len(lines):
        log(f"punch-up gave {len(new)} lines for {len(lines)}; keeping the draft")
        return draft
    for x, l in zip(shots, new):
        if isinstance(l, str) and l.strip():
            x["line"] = l.strip()
    return draft


def a_id_pool(acts):
    """A cast member who isn't in the shot yet (kids first), to react in the background."""
    have = {a["id"] for a in acts}
    for k in ("mira", "kai", "gus", "dex", "nana", "boss"):
        if k in CAST and k not in have:
            return k
    return None


def clean(raw):
    """Turn the writer's shot list into exactly what town.py renders. Anything invalid is fixed or dropped."""
    shots = []
    for s in raw.get("shots", [])[:90]:
        st = s.get("set") if s.get("set") in SETS else (shots[-1]["set"] if shots else "street")
        z0 = BASE_Z[st]
        acts = []
        for a in s.get("actors", [])[:4]:
            if a.get("id") not in CAST or any(x["id"] == a["id"] for x in acts):
                continue
            x = SPOTS.get(a.get("spot"), 0)
            spec = {"id": a["id"], "at": [x, z0 + (0.6 if abs(x) < 1 else 0)]}
            f = a.get("face", "cam")
            spec["face"] = {"cam": 0, "left": -70, "right": 70}.get(f, f if f in CAST else 0)
            spec["act"] = a.get("act") if a.get("act") in ACTS else "idle"
            if a.get("expr") in EXPRS or (a["id"] == "thing" and a.get("expr") == "glow"):
                spec["expr"] = a["expr"]
            try:
                if a.get("hair"): spec["hair"] = max(0.0, min(9.0, float(a["hair"])))
                if isinstance(a.get("grow"), list) and len(a["grow"]) == 2: spec["grow"] = [max(0.0, min(9.0, float(x))) for x in a["grow"]]
            except (TypeError, ValueError):
                pass
            if a.get("enter") in ("left", "right"):
                spec["to"] = spec["at"]
                spec["at"] = [(-14 if a["enter"] == "left" else 14), spec["at"][1]]
                spec["dur"] = 1.6
                spec["act"] = "run" if spec["act"] == "run" else "walk"
            acts.append(spec)
        if not acts:
            acts = [{"id": "dex", "at": [0, z0], "face": 0, "act": "idle"}]
        spread = [0, 3.6, -3.6, 7, -7]                       # never two people in the same spot
        used = set()
        for a in acts:
            if a.get("to"):
                continue
            x = a["at"][0]
            if round(x, 1) in used:
                x = next(v for v in spread if round(v, 1) not in used)
                a["at"] = [x, a["at"][1]]
            used.add(round(x, 1))
        ids = [a["id"] for a in acts]
        who = s.get("who") if s.get("who") in CAST else "narrator"
        if who != "narrator" and who in ids:
            for a in acts:
                if a["id"] == who and a["act"] in ("idle", "stare"):
                    a["act"] = "talk"
        props = []
        for p in (s.get("props") or [])[:3]:
            if not isinstance(p, dict) or not p.get("item"):
                continue
            q = {"item": str(p["item"])[:30], "emoji": str(p.get("emoji") or "")[:4],
                 "where": p.get("where") if p.get("where") in ("hand", "front", "ground", "pile", "rain", "giant") else "front"}
            try:
                q["size"] = max(0.4, min(3.0, float(p.get("size") or 1)))
            except (TypeError, ValueError):
                q["size"] = 1.0
            if q["where"] == "hand":
                q["holder"] = p.get("holder") if p.get("holder") in ids else ids[0]
            props.append(q)
        # nobody just stands there: give idle actors something to do that fits the moment
        react = ["point", "laugh", "shrug", "shock", "talk"]
        for n, a in enumerate(acts):
            if a["act"] == "idle":
                held = any(p.get("holder") == a["id"] for p in props)
                a["act"] = "hold" if held else ("talk" if n == 0 else react[(len(shots) + n) % len(react)])
        c = s.get("cam") or {}
        cam = {"type": c.get("type") if c.get("type") in CAMS else "medium"}
        # a lone character in a wide or medium shot gets company reacting to them
        if len(acts) == 1 and cam["type"] in ("wide", "medium", "full", "high") and a_id_pool(acts):
            buddy = a_id_pool(acts)
            acts.append({"id": buddy, "at": [3.6 if acts[0]["at"][0] <= 0 else -3.6, z0 + 0.4], "face": acts[0]["id"],
                         "act": react[len(shots) % len(react)]})
            ids.append(buddy)
        on = "prop" if (c.get("on") == "prop" and props) else (c.get("on") if c.get("on") in ids else (who if who in ids else ids[0]))
        if cam["type"] == "ots" and on == "prop":
            cam["type"] = "close"
        if cam["type"] == "ots":
            fr = c.get("from") if c.get("from") in ids and c.get("from") != on else next((i for i in ids if i != on), None)
            if fr:
                cam["from"] = fr
            else:
                cam["type"] = "close"
        if cam["type"] != "wide":
            cam["on"] = on
        for key, hi in (("push", 0.4), ("shake", 1.0)):
            try:
                v = float(c.get(key) or 0)
                if v > 0:
                    cam[key] = min(hi, v)
            except (TypeError, ValueError):
                pass
        shot = {"who": who, "line": str(s.get("line") or "").strip()[:140], "set": st, "cam": cam, "actors": acts, "props": props,
                "sfx": s.get("sfx") if s.get("sfx") in SFX else "",
                "time": s.get("time") if s.get("time") in TIMES else "day", "fx": s.get("fx") if s.get("fx") in FX else ""}
        try:
            shot["hold"] = max(0.0, min(2.0, float(s.get("hold") or 0)))
        except (TypeError, ValueError):
            shot["hold"] = 0.0
        if not shot["line"] and not shot["hold"]:
            shot["hold"] = 1.0
        shots.append(shot)
    return {"title": str(raw.get("title", ""))[:60], "caption": str(raw.get("caption", ""))[:300],
            "hashtags": [str(h).lstrip("#") for h in raw.get("hashtags", [])][:6], "shots": shots}


def write_stories(n=1, inspiration="", avoid=()):
    ideas = pitch(12, inspiration, avoid)
    log(f"writers' room: {len(ideas)} pitches")
    out = []
    for idea, notes in judge(ideas, n):
        log("picked:", idea.get("rule"))
        try:
            st = clean(breakdown(punch_up(script(idea, notes))))
        except Exception as e:
            log("story failed, skipping:", str(e)[:160])
            continue
        st["premise"] = idea
        out.append(st)
    return out, ideas


if __name__ == "__main__":
    stories, ideas = write_stories(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
    pathlib.Path(__file__).parent.parent.joinpath("out").mkdir(exist_ok=True)
    for i, s in enumerate(stories):
        p = pathlib.Path(__file__).parent.parent / "out" / f"story{i}.json"
        p.write_text(json.dumps(s, indent=1))
        print(p)
    print(json.dumps([x.get("rule") for x in ideas], indent=1))
