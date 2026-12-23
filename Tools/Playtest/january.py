#!/usr/bin/env python3
"""The January prototype test (6 to 9 Jan 2027): every measure, and the decision rule, from one folder.

Usage:
    python3 Tools/Playtest/january.py FOLDER

FOLDER holds what the facilitators collect (the test kit says how):
    sheet.csv            one row per tester, the columns of january_sheet_template.csv beside this script
    P01-training.csv     Training's CSV for tester P01 (Save results on the results card, then renamed)
    P01-story.json       Story's results for P01 (the game: Save results, then renamed; the browser page:
                         "Copy my results", pasted into a file)
Answers already in a story file fill the sheet's chapter2 and suspect when those cells are empty.

The decision rule, agreed before the test (the "Don't Call Me! prototypes" page, The test):
    Story goes ahead     if at least 7 in 10 players want chapter 2 and Story's enjoyment is no lower
                         than Training's.
    Training goes ahead  if most players get at least 5 of the 6 questions right afterwards, enjoyment
                         is 5 out of 7 or more, and at least 2 of 3 buyers would pilot it.
Enjoyment is compared by the median of the 1-to-7 scores; "wants chapter 2" counts "Yes, now" only
("Maybe later" is shown beside it).
"""
import csv
import glob
import json
import os
import statistics
import sys

YES = {"yes", "y", "1", "true", "네", "예"}
CHAPTER2_YES = {"yes, now", "네, 지금", "yes"}
CHAPTER2_MAYBE = {"maybe later", "나중에", "maybe"}
SUSPECT_NONE = {"", "no idea", "모르겠다"}
# The Story page's suspects in Korean, counted under their English names.
SUSPECT_EN = {"태민": "Taemin", "서 상담사": "Ms. Seo", "오 반장": "Manager Oh", "아린": "Arin"}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def med(values):
    values = [v for v in values if v is not None]
    return statistics.median(values) if values else None


def fmt(v, digits=1):
    return "–" if v is None else f"{v:.{digits}f}"


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def share(part, whole):
    return f"{part} of {whole}" + (f" ({100 * part / whole:.0f}%)" if whole else "")


def load_sheet(folder):
    path = os.path.join(folder, "sheet.csv")
    if not os.path.exists(path):
        sys.exit(f"january.py: no sheet.csv in {folder} (start from Tools/Playtest/january_sheet_template.csv)")
    with open(path, encoding="utf-8-sig") as f:
        rows = [{k.strip(): (v or "").strip() for k, v in r.items()} for r in csv.DictReader(f)]
    return [r for r in rows if r.get("id")]


def load_story(folder, row):
    path = os.path.join(folder, f"{row['id']}-story.json")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8-sig") as f:
        data = json.load(f)
    answers = data.get("answers", {})
    if not row.get("chapter2"):
        row["chapter2"] = answers.get("chapter2", "")
    if not row.get("suspect"):
        row["suspect"] = answers.get("suspect", "")
    row["_story"] = data


def load_training(folder, row):
    path = os.path.join(folder, f"{row['id']}-training.csv")
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8-sig") as f:
        row["_calls"] = list(csv.DictReader(f))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    folder = sys.argv[1]
    rows = load_sheet(folder)
    for r in rows:
        load_story(folder, r)
        load_training(folder, r)
    players = [r for r in rows if r.get("role", "player").lower() != "buyer"]
    buyers = [r for r in rows if r.get("role", "").lower() == "buyer"]
    n = len(players)

    print(f"# January prototype test\n\n{plural(n, 'player')}, {plural(len(buyers), 'buyer')}. "
          f"Order: {sum(r.get('order', '').upper() == 'TS' for r in players)} Training first, "
          f"{sum(r.get('order', '').upper() == 'ST' for r in players)} Story first.\n")

    # Enjoyment and wanting more
    et = [num(r.get("enjoy_training")) for r in players]
    es = [num(r.get("enjoy_story")) for r in players]
    print("## Both prototypes\n")
    print("| | Training | Story |\n| --- | --- | --- |")
    print(f"| Enjoyment, median (1 to 7) | {fmt(med(et))} | {fmt(med(es))} |")
    print(f"| Enjoyment, mean | {fmt(statistics.mean([v for v in et if v is not None]) if any(v is not None for v in et) else None)} "
          f"| {fmt(statistics.mean([v for v in es if v is not None]) if any(v is not None for v in es) else None)} |")
    print(f"| Wanted to keep playing right now | {share(sum(r.get('more_training', '').lower() in YES for r in players), n)} "
          f"| {share(sum(r.get('more_story', '').lower() in YES for r in players), n)} |")
    first = {"TS": "training", "ST": "story"}
    for order, label in (("TS", "Training first"), ("ST", "Story first")):
        group = [r for r in players if r.get("order", "").upper() == order]
        if group:
            print(f"| Enjoyment median, {label} ({len(group)}) | {fmt(med([num(r.get('enjoy_training')) for r in group]))} "
                  f"| {fmt(med([num(r.get('enjoy_story')) for r in group]))} |")
    print()

    # Training: learning, speed, outcomes
    print("## Training\n")
    before = [num(r.get("quiz_before")) for r in players]
    after = [num(r.get("quiz_after")) for r in players]
    five = sum(1 for v in after if v is not None and v >= 5)
    answered = sum(1 for v in after if v is not None)
    print(f"- Quiz, median right of 6: before {fmt(med(before))}, after {fmt(med(after))}.")
    gains = [a - b for a, b in zip(after, before) if a is not None and b is not None]
    if gains:
        print(f"- Gain per player: median {fmt(med(gains))}, from {min(gains):+.0f} to {max(gains):+.0f}.")
    print(f"- 5 or 6 right afterwards: {share(five, answered)}.")
    calls = [c for r in players for c in r.get("_calls", [])]
    if calls:
        by_no = {}
        for c in calls:
            by_no.setdefault(int(c["call_no"]), []).append(c)
        print("\n| Call | | Truth | Safe | Scammed | False alarm | Too slow | Checked | Call back failed | Flags caught | Ordinary lines flagged | Flag seconds | Ask seconds |")
        print("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
        for no in sorted(by_no):
            cs = by_no[no]
            outcomes = [c["outcome"].lower() for c in cs]
            count = lambda *keys: sum(any(k in o for k in keys) for o in outcomes)
            caught = sum(int(c["flags_caught"] or 0) for c in cs)
            heard = sum(int(c["flags_heard"] or 0) for c in cs)
            wrong = sum(int(c["flags_wrong"] or 0) for c in cs)
            print(f"| {no} | {cs[0]['call']} | {'/'.join(sorted({c['truth'] for c in cs}))} | {count('safe')} | {count('scammed')} "
                  f"| {count('false')} | {count('slow')} | {count('checked')} | {count('intercepted', 'noanswer', 'calledscammers')} | {share(caught, heard)} | {wrong} "
                  f"| {fmt(med([num(c['flag_seconds_avg']) for c in cs]), 2)} | {fmt(med([num(c['ask_seconds']) for c in cs]), 2)} |")
        first_calls = by_no.get(min(by_no), [])
        last_calls = by_no.get(max(by_no), [])
        print(f"\n- Speed, median seconds to flag a red flag: call {min(by_no)} {fmt(med([num(c['flag_seconds_avg']) for c in first_calls]), 2)}, "
              f"call {max(by_no)} {fmt(med([num(c['flag_seconds_avg']) for c in last_calls]), 2)}.")
        totals = {}
        for c in calls:
            totals.setdefault(c["session"], 0)
            totals[c["session"]] += int(float(c["points_total"] or 0))
        print(f"- Score per session: median {fmt(med(list(totals.values())), 0)} ({plural(len(totals), 'session')}).")
        # Pressing Space on every line catches every red flag too; the share of flags that were red flags tells
        # careful flagging from flagging everything.
        flags = {}
        for c in calls:
            f = flags.setdefault(c["session"], [0, 0, 0])
            f[0] += int(c["flags_caught"] or 0)
            f[1] += int(c["flags_heard"] or 0)
            f[2] += int(c["flags_wrong"] or 0)
        print(f"- Flags per session, median: red flags caught {fmt(med([100 * f[0] / f[1] for f in flags.values() if f[1]]), 0)}%, "
              f"ordinary lines flagged {fmt(med([f[2] for f in flags.values()]), 0)}, red flags among all lines flagged "
              f"{fmt(med([100 * f[0] / (f[0] + f[2]) for f in flags.values() if f[0] + f[2]]), 0)}% "
              f"(flagging every line catches every red flag; a careful player's flags are nearly all red flags).")
    else:
        print("- No Training CSVs found (P01-training.csv...).")
    print()

    # Story
    print("## Story\n")
    yes = sum(r.get("chapter2", "").lower() in CHAPTER2_YES for r in players)
    maybe = sum(r.get("chapter2", "").lower() in CHAPTER2_MAYBE for r in players)
    named = [SUSPECT_EN.get(r.get("suspect", ""), r.get("suspect", "")) for r in players
             if r.get("suspect", "").lower() not in SUSPECT_NONE]
    print(f"- Wants chapter 2 now: {share(yes, n)}; maybe later: {maybe}.")
    print(f"- Named a suspect for the leak: {share(len(named), n)}"
          + (f" ({', '.join(f'{s} {named.count(s)}' for s in sorted(set(named)))})." if named else "."))
    print(f"- Would wishlist on Steam: {share(sum(r.get('wishlist', '').lower() in YES for r in players), n)}.")
    chaos = [r["_story"].get("chaos") for r in players if "_story" in r]
    if chaos:
        print(f"- Chaos at the end: median {fmt(med(chaos), 0)} (from {min(chaos)} to {max(chaos)}).")
    loans = [(r.get("order", "").upper(), r["_story"].get("flags", {})) for r in players if "_story" in r]
    for real, label, right, did in ((False, "a scammer", lambda f: not f.get("paidLoan"), "did not pay"),
                                    (True, "the real bank", lambda f: f.get("booked"), "booked the visit")):
        met = [(o, f) for o, f in loans if f.get("loanReal") is real]
        if met:
            print(f"- The loan call was {label} for {len(met)} ({sum(o == 'TS' for o, _ in met)} Training first, "
                  f"{sum(o == 'ST' for o, _ in met)} Story first): {share(sum(bool(right(f)) for _, f in met), len(met))} {did}.")
    print()

    # Buyers
    print("## Buyers\n")
    pilot = sum(r.get("would_pilot", "").lower() in YES for r in buyers)
    print(f"- Would pilot Training: {share(pilot, len(buyers))}.\n")

    # The decision rule
    print("## The decision rule\n")
    story_pull = n > 0 and yes / n >= 0.7
    story_fun = med(es) is not None and med(et) is not None and med(es) >= med(et)
    training_learn = answered > 0 and five > answered / 2
    training_fun = med(et) is not None and med(et) >= 5
    training_buy = pilot >= 2
    mark = lambda ok: "yes" if ok else "no"
    print(f"- Story: 7 in 10 want chapter 2: **{mark(story_pull)}**; enjoyment no lower than Training's: **{mark(story_fun)}**. "
          f"Story goes ahead: **{mark(story_pull and story_fun)}**.")
    print(f"- Training: most get 5 of 6 afterwards: **{mark(training_learn)}**; enjoyment 5 or more: **{mark(training_fun)}**; "
          f"2 of 3 buyers would pilot: **{mark(training_buy)}**. Training goes ahead: **{mark(training_learn and training_fun and training_buy)}**.")
    if n < 10:
        print(f"\nOnly {n} players: the rule was set for 10 to 12, so read these as early signs.")


if __name__ == "__main__":
    main()
