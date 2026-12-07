"""Made-up data of the head-band study (s-c01). Every student, problem, signal and number is invented for the game Proof, Please!

src/make_papers.py runs main(). It writes problems.csv, students.csv, sessions.csv, tables.json and the figures next to
this file, so that every table and figure in the paper comes from the same made-up data.
"""
import csv
import itertools
import re
import sys
from fractions import Fraction
from math import comb, factorial, lcm
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from common import ACCENT, DARK, SHADES, diff_ci, mean_ci, plt, save_figure, save_tables, table  # noqa: E402
from matplotlib.patches import Ellipse, FancyBboxPatch  # noqa: E402

HERE = Path(__file__).resolve().parent
TOPICS = ["Shared work", "Means and mixtures", "Per cent and prices", "Ages and numbers", "Order and logic", "Counting",
          "Areas and lengths", "Timetables"]
NAMES = ["Mira", "Tomas", "Lena", "Ravi", "Noor", "Ilse", "Kwame", "Sora", "Pablo", "Ada", "Joon", "Omar", "Edda", "Finn",
         "Talia", "Viktor", "Amina", "Luca", "Rosa", "Teo"]
WORDS = {4: "Four", 5: "Five"}

# --- the 40 students: scores on the pre-test and on the final test (both 0 to 20) -------------------------------
# assistant group: the first six are the students who usually tried a problem themselves before they asked
ASSIST_PRE = [11, 10, 12, 9, 10, 9, 4, 5, 5, 8, 7, 9, 10, 8, 10, 11, 9, 12, 13, 13]
ASSIST_POST = [15, 14, 13, 13, 12, 11, 1, 1, 2, 5, 6, 7, 7, 8, 8, 9, 10, 11, 13, 14]
ALONE_PRE = [6, 4, 8, 7, 6, 10, 9, 11, 8, 12, 10, 9, 10, 13, 11, 14, 12, 10, 13, 9]
ALONE_POST = [8, 10, 11, 12, 12, 13, 13, 14, 14, 14, 15, 15, 15, 16, 16, 16, 17, 17, 18, 14]
GAP = [12, 18, 23, 26, 28, 30, 31, 32, 33, 33, 34, 34, 35, 36, 37, 38]  # per cent by which the assistant group's signal is weaker
ALONE_SIGNAL = [40.6, 39.8, 40.3, 39.2, 40.1, 40.9, 39.6, 39.4, 40.2, 40.0, 41.1, 39.9, 39.5, 40.4, 40.2, 39.8]
MISSED = {("S07", 9), ("S28", 12)}  # student did not come (illness)
LOST = {("S12", 4), ("S25", 7), ("S33", 14)}  # head-band recording lost (sensor fault)
SOLVED_MEAN = {"assistant": 7.1, "alone": 5.2}  # problems solved per student and session


def fmt(x):
    return str(int(round(x))) if abs(x - round(x)) < 1e-9 else f"{x:.2f}".rstrip("0").rstrip(".")


def cap(s):
    return s[0].upper() + s[1:]


# --- problem bank -----------------------------------------------------------------------------------------------
LOGIC = [
    {"items": ["the Gull", "the Heron", "the Otter", "the Pike", "the Wren"], "kind": "boat",
     "intro": "{n} fishing boats came back to the harbor one after another.",
     "before": "{a} came in before {b}.", "just": "{a} came in just before {b}.", "one": "Exactly one boat came in between {a} and {b}.",
     "first": "{a} came in first.", "last": "{a} came in last.", "notfirst": "{a} did not come in first.", "notlast": "{a} did not come in last.",
     "q": "In which order did the boats come in?"},
    {"items": ["Mira", "Tomas", "Lena", "Ravi", "Noor"], "kind": "runner",
     "intro": "{n} friends ran a race along Flood Street. Nobody finished at the same time as another runner.",
     "before": "{a} finished ahead of {b}.", "just": "{a} finished just ahead of {b}.", "one": "Exactly one runner finished between {a} and {b}.",
     "first": "{a} won.", "last": "{a} finished last.", "notfirst": "{a} did not win.", "notlast": "{a} was not last.",
     "q": "In which order did they finish?"},
    {"items": ["the bread stall", "the fish stall", "the flower stall", "the book stall", "the toy stall"], "kind": "stall",
     "intro": "{n} market stalls stand in one row on the square of Arcade Harbor.",
     "before": "{a} stands somewhere to the left of {b}.", "just": "{a} stands directly to the left of {b}.",
     "one": "Exactly one stall stands between {a} and {b}.", "first": "{a} stands at the left end.", "last": "{a} stands at the right end.",
     "notfirst": "{a} does not stand at the left end.", "notlast": "{a} does not stand at the right end.",
     "q": "Name the stalls from left to right."},
    {"items": ["Ada", "Joon", "Omar", "Edda", "Finn"], "kind": "floor",
     "intro": "{n} friends each live on a different floor of a house on Lantern Hill that has exactly as many floors as there are friends.",
     "before": "{a} lives lower than {b}.", "just": "{a} lives on the floor directly below {b}.", "one": "Exactly one of the friends lives between {a} and {b}.",
     "first": "{a} lives on the lowest floor.", "last": "{a} lives on the top floor.", "notfirst": "{a} does not live on the lowest floor.",
     "notlast": "{a} does not live on the top floor.", "q": "Who lives on which floor, from the lowest to the top?"},
]
HOLDS = {"before": lambda p, a, b: p[a] < p[b], "just": lambda p, a, b: p[a] + 1 == p[b], "one": lambda p, a, b: abs(p[a] - p[b]) == 2,
         "first": lambda p, a, b: p[a] == 0, "last": lambda p, a, b: p[a] == len(p) - 1, "notfirst": lambda p, a, b: p[a] != 0,
         "notlast": lambda p, a, b: p[a] != len(p) - 1}


def logic_puzzle(rng, setting, n):
    items = setting["items"][:n]
    target = [items[i] for i in rng.permutation(n)]
    pos = {x: i for i, x in enumerate(target)}
    cands = [(k, a, b) for k in ("before", "just", "one") for a in items for b in items
             if a != b and HOLDS[k](pos, a, b) and not (k == "one" and items.index(a) > items.index(b))]
    cands += [(k, a, None) for k in ("first", "last", "notfirst", "notlast") for a in items if HOLDS[k](pos, a, None)]
    cands = [cands[i] for i in rng.permutation(len(cands))]
    perms = [dict(zip(p, range(n))) for p in itertools.permutations(items)]

    def count(clues):
        return sum(all(HOLDS[k](p, a, b) for k, a, b in clues) for p in perms)

    clues = []
    for c in cands:
        if count(clues) == 1:
            break
        if count(clues + [c]) < count(clues):
            clues.append(c)
    for c in list(clues):
        if count([x for x in clues if x != c]) == 1:
            clues.remove(c)
    text = setting["intro"].format(n=WORDS[n]) + " " + " ".join(cap(setting[k].format(a=a, b=b)) for k, a, b in clues) + " " + setting["q"]
    return text, ", ".join(cap(x) if i == 0 else x for i, x in enumerate(target)), len(clues)


def make_bank(rng):
    bank = {t: [] for t in TOPICS}

    def add(topic, text, answer, hard):
        if text not in [p["text"] for p in bank[topic]]:
            bank[topic].append({"topic": topic, "text": text, "answer": answer, "hard": hard})

    def name(k=1):
        return [NAMES[i] for i in rng.choice(len(NAMES), k, replace=False)]

    # shared work
    for a, b in [(3, 6), (4, 12), (6, 12), (10, 15), (12, 24), (2, 6), (5, 20), (6, 30), (8, 24), (9, 18), (20, 30)]:
        add("Shared work", f"Pump A can empty the flooded cellar of a shop on Flood Street in {a} hours. Pump B needs {b} hours. "
            f"How many hours do they need if both pumps work together?", f"{fmt(a * b / (a + b))} hours", 0)
        n1, n2 = name(2)
        add("Shared work", f"{n1} can paint the fence of the harbor school alone in {a} hours, and {n2} can paint it alone in {b} hours. "
            f"They start together and work at the same speed as when alone. How long does the job take?", f"{fmt(a * b / (a + b))} hours", 0)
    for a, b, c in [(2, 3, 6), (4, 6, 12), (6, 10, 15), (10, 15, 30), (6, 9, 18), (8, 12, 24), (12, 18, 36)]:
        add("Shared work", f"Three ovens of a bakery bake one large order of rolls in {a}, {b} and {c} hours when each oven works alone. "
            f"How long does the order take if all three ovens bake at the same time?", hours(Fraction(1) / (Fraction(1, a) + Fraction(1, b) + Fraction(1, c))), 1)
    for a, b in [(3, 6), (4, 12), (2, 6), (6, 12), (4, 6), (3, 4), (6, 10), (10, 15)]:
        add("Shared work", f"A rain tank fills through one pipe in {a} hours. A leak at the bottom would empty the full tank in {b} hours. "
            f"How many hours does the empty tank need to fill if the leak stays open?", f"{fmt(a * b / (b - a))} hours", 1)
    # means and mixtures
    while len(bank["Means and mixtures"]) < 30:
        kind = len(bank["Means and mixtures"]) % 4
        if kind == 0:
            n1, n2 = int(rng.choice([10, 12, 15, 20, 24, 25, 30])), int(rng.choice([10, 15, 20, 25, 30]))
            m1, m2 = int(rng.integers(55, 80)), int(rng.integers(55, 85))
            r = (n1 * m1 + n2 * m2) / (n1 + n2)
            if abs(r * 10 - round(r * 10)) < 1e-9 and n1 != n2 and abs(m1 - m2) >= 4:
                add("Means and mixtures", f"A class of {n1} students has a mean mark of {m1} in a test. A second class of {n2} students has a mean "
                    f"mark of {m2} in the same test. What is the mean mark of all {n1 + n2} students?", fmt(r), 0)
        elif kind == 1:
            x, y = int(rng.choice([2, 3, 4, 5, 6])), int(rng.choice([1, 2, 3, 4]))
            p1, p2 = int(rng.choice([5, 8, 10, 12, 15])), int(rng.choice([20, 25, 30, 40]))
            r = (x * p1 + y * p2) / (x + y)
            if abs(r * 10 - round(r * 10)) < 1e-9:
                add("Means and mixtures", f"A cafe mixes {x} litres of juice that contains {p1}% sugar with {y} litres of syrup water that contains "
                    f"{p2}% sugar. What per cent sugar does the mixture contain?", f"{fmt(r)}%", 1)
        elif kind == 2:
            k, m = int(rng.integers(3, 7)), int(rng.integers(60, 78))
            m2 = m + int(rng.integers(2, 5))
            need = m2 * (k + 1) - m * k
            if need <= 100:
                n1, = name()
                add("Means and mixtures", f"After {k} tests, {n1}'s mean mark is {m}. Which mark does {n1} need in the next test to raise the mean "
                    f"to {m2}?", str(need), 1)
        else:
            vals = [int(v) for v in rng.integers(4, 30, 4)]
            m = int(rng.integers(12, 25))
            fifth = 5 * m - sum(vals)
            if 0 < fifth < 60:
                add("Means and mixtures", f"The mean of five numbers is {m}. Four of the numbers are {vals[0]}, {vals[1]}, {vals[2]} and {vals[3]}. "
                    f"What is the fifth number?", str(fifth), 0)
    # per cent and prices
    while len(bank["Per cent and prices"]) < 30:
        kind = len(bank["Per cent and prices"]) % 4
        if kind == 0:
            p, a, b = int(rng.choice([80, 120, 150, 200, 240, 400])), int(rng.choice([10, 20, 25, 50])), int(rng.choice([10, 20, 25]))
            add("Per cent and prices", f"A coat costs {p} crowns. Its price rises by {a}%, and later the new price falls by {b}%. "
                f"What does the coat cost now?", f"{fmt(p * (1 + a / 100) * (1 - b / 100))} crowns", 1)
        elif kind == 1:
            d, q = int(rng.choice([10, 20, 25, 40])), int(rng.choice([36, 45, 60, 72, 90, 120, 150, 180, 240]))
            before = q / (1 - d / 100)
            if abs(before - round(before)) < 1e-9:
                add("Per cent and prices", f"After a discount of {d}%, a second-hand bike costs {q} crowns. What did it cost before the discount?",
                    f"{fmt(before)} crowns", 1)
        elif kind == 2:
            x = int(rng.choice([200, 250, 400, 500, 800, 1200]))
            y = x + int(rng.choice([10, 20, 30, 50, 60, 100, 150, 200]))
            r = 100 * (y - x) / x
            if abs(r * 10 - round(r * 10)) < 1e-9:
                add("Per cent and prices", f"A market stall sold goods for {x} crowns in May and for {y} crowns in June. By what per cent did its "
                    f"sales rise?", f"{fmt(r)}%", 0)
        else:
            t, base = int(rng.choice([5, 10, 20, 25])), int(rng.choice([20, 40, 60, 80, 120, 160]))
            add("Per cent and prices", f"A tax of {t}% is added to the price of a lamp. With the tax, the lamp costs {fmt(base * (1 + t / 100))} crowns. "
                f"What is the price without the tax?", f"{base} crowns", 1)
    # ages and numbers
    for k, m, n in [(3, 2, 8), (4, 3, 5), (5, 3, 6), (3, 2, 10), (4, 2, 6), (5, 2, 9), (4, 3, 10), (6, 4, 5), (7, 4, 6)]:
        b = n * (m - 1) / (k - m)
        if b == int(b):
            n1, n2 = name(2)
            add("Ages and numbers", f"{n1} is {k} times as old as {n2}. In {n} years, {n1} will be {m} times as old as {n2}. How old is {n2} now?",
                f"{int(b)} years", 1)
    for s in [48, 57, 75, 93, 102, 126, 144, 33]:
        add("Ages and numbers", f"Three whole numbers that follow each other add up to {s}. What is the largest of them?", str(s // 3 + 1), 0)
    for s, d in [(50, 12), (64, 18), (91, 27), (120, 34), (75, 21), (88, 40)]:
        add("Ages and numbers", f"Two numbers add up to {s}, and their difference is {d}. What is the larger number?", fmt((s + d) / 2), 0)
    for d, n, s in [(4, 3, 40), (6, 2, 46), (3, 5, 51), (8, 4, 60), (5, 6, 61)]:
        b = (s - d - 2 * n) / 2
        n1, n2 = name(2)
        add("Ages and numbers", f"{n1} is {d} years older than {n2}. In {n} years, their ages will add up to {s}. How old is {n2} now?", f"{fmt(b)} years", 1)
    # order and logic
    for i in range(24):
        setting, n = LOGIC[i % 4], 4 if i % 3 == 0 else 5
        text, answer, k = logic_puzzle(rng, setting, n)
        add("Order and logic", text, answer, (n == 5) + (k >= 5))
    # counting
    for n in [8, 10, 12, 15, 20, 25]:
        add("Counting", f"At a club meeting, each of the {n} members shakes hands once with every other member. How many handshakes are there?",
            str(n * (n - 1) // 2), 0)
    for n in [4, 5, 6]:
        n1, n2 = name(2)
        add("Counting", f"{n} friends stand in a row for a photo. {n1} and {n2} want to stand next to each other. In how many different orders can "
            f"the {n} friends stand?", str(2 * factorial(n - 1)), 1)
    for k in [2, 3, 4]:
        add("Counting", f"The code of a bike lock has {k} digits from 0 to 9, and no digit may appear twice. How many different codes are there?",
            str(factorial(10) // factorial(10 - k)), 1)
    for n, k in [(6, 2), (8, 3), (10, 2), (7, 3), (9, 4)]:
        add("Counting", f"A class of {n} students must choose {k} of its students for the sports day team. In how many ways can the team be chosen?",
            str(comb(n, k)), 1)
    for a, b in [(2, 3), (3, 3), (2, 4), (4, 3), (3, 5)]:
        add("Counting", f"A courier on Tin Roof walks from one corner of a grid of streets to the opposite corner. The trip is {a} blocks east and {b} "
            f"blocks north, and every block must bring the courier closer. How many different shortest routes are there?", str(comb(a + b, a)), 2)
    # areas and lengths
    for a, b, w in [(8, 5, 1), (10, 6, 1), (12, 7, 2), (6, 4, 0.5), (9, 9, 1), (15, 10, 2)]:
        add("Areas and lengths", f"A garden is a rectangle of {fmt(a)} m by {fmt(b)} m. A path {fmt(w)} m wide runs around the outside of the garden. "
            f"What is the area of the path?", f"{fmt((a + 2 * w) * (b + 2 * w) - a * b)} square metres", 1)
    for a, b in [(7, 5), (9, 3), (11, 5), (10, 6), (13, 7)]:
        add("Areas and lengths", f"A square has the same perimeter as a rectangle of {a} m by {b} m. What is the area of the square?",
            f"{fmt(((a + b) / 2) ** 2)} square metres", 1)
    for t, a, b in [(20, 4, 3), (25, 5, 4), (50, 6, 4), (40, 8, 6), (30, 3, 3)]:
        add("Areas and lengths", f"How many square tiles of {t} cm by {t} cm are needed to cover a floor of {a} m by {b} m without cutting any tile?",
            str(int(a * 100 / t) * int(b * 100 / t)), 0)
    for a, h, c in [(6, 8, 10), (5, 12, 13), (8, 15, 17), (9, 12, 15), (7, 24, 25), (3, 4, 5)]:
        add("Areas and lengths", f"A ladder {c} m long leans against a wall. Its foot stands {a} m away from the wall on flat ground. How high up the "
            f"wall does the ladder reach?", f"{h} m", 1)
    # timetables
    for a, b in [(6, 8), (10, 15), (12, 18), (8, 20), (9, 12), (14, 21), (4, 10), (15, 25)]:
        add("Timetables", f"Tram line 1 leaves the Old Mill stop every {a} minutes and line 2 every {b} minutes. Both leave together at 7:00. "
            f"At what time do they next leave together?", f"7:{lcm(a, b):02d}" if lcm(a, b) < 60 else f"8:{lcm(a, b) - 60:02d}", 0)
    for t, w, h0, h1 in [(25, 5, 6, 10), (35, 10, 6, 12), (40, 5, 7, 13), (20, 10, 6, 9), (50, 10, 5, 13)]:
        period = 2 * (t + w)
        add("Timetables", f"A ferry needs {t} minutes to cross the harbor and waits {w} minutes at each side before it goes back. It first leaves the "
            f"city side at {h0}:00. How many times does it leave the city side before {h1}:00?", str((60 * (h1 - h0) - 1) // period + 1), 2)
    for d, v1, v2 in [(12, 14, 10), (30, 16, 20), (20, 12, 18), (9, 15, 12), (24, 15, 17)]:
        add("Timetables", f"Two cyclists start at the same moment {d} km apart and ride towards each other, one at {v1} km/h and the other at {v2} km/h. "
            f"After how many minutes do they meet?", f"{fmt(60 * d / (v1 + v2))} minutes", 1)
    for h, m, dur, late in [(8, 40, 35, 7), (13, 15, 50, 12), (16, 55, 25, 9), (6, 30, 95, 18)]:
        total = h * 60 + m + dur + late
        add("Timetables", f"A train leaves at {h}:{m:02d}. The trip should take {dur} minutes, but the train arrives {late} minutes late. "
            f"At what time does it arrive?", f"{total // 60}:{total % 60:02d}", 0)

    base = {"Shared work": 0.58, "Means and mixtures": 0.62, "Per cent and prices": 0.57, "Ages and numbers": 0.60, "Order and logic": 0.60,
            "Counting": 0.55, "Areas and lengths": 0.62, "Timetables": 0.58}
    problems = []
    for t in TOPICS:
        chosen = [bank[t][i] for i in sorted(rng.choice(len(bank[t]), 21, replace=False))]
        assert len(chosen) == 21, (t, len(bank[t]))
        for p in chosen:
            p["pilot"] = float(np.clip(base[t] - 0.09 * p["hard"] + rng.normal(0, 0.07), 0.2, 0.93))
        problems += chosen
    return problems


# --- worked solutions (for the appendix), read back from the problem texts ----------------------------------------
def frac(x):
    x = Fraction(x).limit_denominator(1000)
    return str(x.numerator) if x.denominator == 1 else f"{x.numerator}/{x.denominator}"


def hours(x):
    return "1 hour" if x == 1 else f"{fmt(float(x))} hours"


def solution(p):
    s, n = p["text"], lambda *g: [int(v) for v in g]
    if m := re.match(r"Pump A can empty .* in (\d+) hours\. Pump B needs (\d+) hours", s):
        a, b = n(*m.groups())
        r = Fraction(1, a) + Fraction(1, b)
        return f"Pump A empties 1/{a} of the cellar per hour and pump B 1/{b}. Together they empty {frac(r)} per hour, so they need {hours(1 / r)}."
    if m := re.match(r"(\w+) can paint .* alone in (\d+) hours, and (\w+) can paint it alone in (\d+) hours", s):
        a, b = int(m.group(2)), int(m.group(4))
        r = Fraction(1, a) + Fraction(1, b)
        return f"{m.group(1)} paints 1/{a} of the fence per hour and {m.group(3)} 1/{b}. Together they paint {frac(r)} per hour, so the job takes {hours(1 / r)}."
    if m := re.match(r"Three ovens .* in (\d+), (\d+) and (\d+) hours", s):
        a, b, c = n(*m.groups())
        r = Fraction(1, a) + Fraction(1, b) + Fraction(1, c)
        return f"Per hour the ovens bake 1/{a} + 1/{b} + 1/{c} = {frac(r)} of the order, so the order takes {hours(1 / r)}."
    if m := re.match(r"A rain tank fills through one pipe in (\d+) hours\. A leak .* in (\d+) hours", s):
        a, b = n(*m.groups())
        r = Fraction(1, a) - Fraction(1, b)
        return f"Per hour the pipe fills 1/{a} of the tank and the leak empties 1/{b}, so the tank gains {frac(r)} per hour and is full after {hours(1 / r)}."
    if m := re.match(r"A class of (\d+) students has a mean mark of (\d+) .* A second class of (\d+) students has a mean mark of (\d+)", s):
        n1, m1, n2, m2 = n(*m.groups())
        return f"All marks add up to {n1} x {m1} + {n2} x {m2} = {n1 * m1 + n2 * m2}. Divided by {n1 + n2} students, the mean is {fmt((n1 * m1 + n2 * m2) / (n1 + n2))}."
    if m := re.match(r"A cafe mixes (\d+) litres of juice that contains (\d+)% sugar with (\d+) litres of syrup water that contains (\d+)%", s):
        x, p1, y, p2 = n(*m.groups())
        sug = x * p1 / 100 + y * p2 / 100
        return f"The mixture holds {fmt(x * p1 / 100)} + {fmt(y * p2 / 100)} = {fmt(sug)} litres of sugar in {x + y} litres, which is {fmt(100 * sug / (x + y))}%."
    if m := re.match(r"After (\d+) tests, (\w+)'s mean mark is (\d+)\. .* to (\d+)\?", s):
        k, mm, m2 = int(m.group(1)), int(m.group(3)), int(m.group(4))
        return f"The {k} marks add up to {k} x {mm} = {k * mm}. For a mean of {m2} after {k + 1} tests they must add up to {(k + 1) * m2}, so the next mark must be {(k + 1) * m2 - k * mm}."
    if m := re.match(r"The mean of five numbers is (\d+)\. Four of the numbers are (\d+), (\d+), (\d+) and (\d+)", s):
        mm, *v = n(*m.groups())
        return f"The five numbers add up to 5 x {mm} = {5 * mm}. The four known numbers add up to {sum(v)}, so the fifth is {5 * mm - sum(v)}."
    if m := re.match(r"A coat costs (\d+) crowns\. Its price rises by (\d+)%, and later the new price falls by (\d+)%", s):
        pr, a, b = n(*m.groups())
        q = pr * (1 + a / 100)
        return f"After the rise the coat costs {pr} x {fmt(1 + a / 100)} = {fmt(q)} crowns. After the fall it costs {fmt(q)} x {fmt(1 - b / 100)} = {fmt(q * (1 - b / 100))} crowns."
    if m := re.match(r"After a discount of (\d+)%, a second-hand bike costs (\d+) crowns", s):
        d, q = n(*m.groups())
        return f"The new price is {100 - d}% of the old price, so the old price is {q} / {fmt(1 - d / 100)} = {fmt(q / (1 - d / 100))} crowns."
    if m := re.match(r"A market stall sold goods for (\d+) crowns in May and for (\d+) crowns in June", s):
        x, y = n(*m.groups())
        return f"Sales rose by {y} - {x} = {y - x} crowns, which is {y - x} / {x} = {fmt(100 * (y - x) / x)}% of the sales in May."
    if m := re.match(r"A tax of (\d+)% is added .* costs ([\d.]+) crowns", s):
        tx, f = int(m.group(1)), float(m.group(2))
        return f"The price with tax is {100 + tx}% of the price without it, so the price without tax is {fmt(f)} / {fmt(1 + tx / 100)} = {fmt(f / (1 + tx / 100))} crowns."
    if m := re.match(r"(\w+) is (\d+) times as old as (\w+)\. In (\d+) years, \w+ will be (\d+) times", s):
        k, yrs, mm = int(m.group(2)), int(m.group(4)), int(m.group(5))
        x = yrs * (mm - 1) / (k - mm)
        step = f"x = {yrs * (mm - 1)}" if k - mm == 1 else f"{k - mm}x = {yrs * (mm - 1)} and x = {fmt(x)}"
        return (f"Call the age of {m.group(3)} now x, so that {m.group(1)} is {k}x. In {yrs} years: {k}x + {yrs} = {mm}(x + {yrs}), so "
                f"{step}. Check: {fmt(k * x + yrs)} = {mm} x {fmt(x + yrs)}.")
    if m := re.match(r"Three whole numbers that follow each other add up to (\d+)", s):
        v = int(m.group(1))
        return f"If the middle number is x, the three numbers add up to 3x = {v}, so x = {v // 3} and the largest is {v // 3 + 1}."
    if m := re.match(r"Two numbers add up to (\d+), and their difference is (\d+)", s):
        a, b = n(*m.groups())
        return f"Adding the sum and the difference gives twice the larger number: {a} + {b} = {a + b}, so the larger number is {fmt((a + b) / 2)}."
    if m := re.match(r"(\w+) is (\d+) years older than (\w+)\. In (\d+) years, their ages will add up to (\d+)", s):
        d, yrs, tot = int(m.group(2)), int(m.group(4)), int(m.group(5))
        return (f"Call the age of {m.group(3)} now x; {m.group(1)} is x + {d}. In {yrs} years the ages add up to 2x + {d} + {2 * yrs} = {tot}, "
                f"so 2x = {tot - d - 2 * yrs} and x = {fmt((tot - d - 2 * yrs) / 2)}.")
    if p["topic"] == "Order and logic":
        k = 4 if s.startswith("Four") else 5
        return f"Of the {factorial(k)} possible orders, only one fits all the clues: {p['answer'][0].lower() + p['answer'][1:] if p['answer'].startswith('The ') else p['answer']}. A good start is the clue that fixes one end of the order."
    if m := re.match(r"At a club meeting, each of the (\d+) members", s):
        v = int(m.group(1))
        return f"Each of the {v} members shakes {v - 1} hands, but this counts every handshake twice: {v} x {v - 1} / 2 = {v * (v - 1) // 2}."
    if m := re.match(r"(\d+) friends stand in a row .*? (\w+) and (\w+) want", s):
        v = int(m.group(1))
        return (f"Treat {m.group(2)} and {m.group(3)} as one block. The {v - 1} blocks can stand in {factorial(v - 1)} orders, and the two friends "
                f"can swap places inside the block, so there are 2 x {factorial(v - 1)} = {2 * factorial(v - 1)} orders.")
    if m := re.match(r"The code of a bike lock has (\d+) digits", s):
        k = int(m.group(1))
        f = " x ".join(str(10 - i) for i in range(k))
        return f"There are 10 choices for the first digit, 9 for the second, and so on: {f} = {factorial(10) // factorial(10 - k)}."
    if m := re.match(r"A class of (\d+) students must choose (\d+)", s):
        a, b = n(*m.groups())
        return f"The number of ways to choose {b} of {a} students, in any order, is {a}! / ({b}! x {a - b}!) = {comb(a, b)}."
    if m := re.search(r"The trip is (\d+) blocks east and (\d+) blocks north", s):
        a, b = n(*m.groups())
        return f"Every shortest route is a list of {a} east blocks and {b} north blocks in some order. Choosing which {a} of the {a + b} blocks go east gives {comb(a + b, a)} routes."
    if m := re.match(r"A garden is a rectangle of ([\d.]+) m by ([\d.]+) m\. A path ([\d.]+) m wide", s):
        a, b, w = (float(v) for v in m.groups())
        big = (a + 2 * w) * (b + 2 * w)
        return f"Garden and path together measure {fmt(a + 2 * w)} m by {fmt(b + 2 * w)} m = {fmt(big)} square metres. Minus the garden, {fmt(a * b)} square metres, the path covers {fmt(big - a * b)} square metres."
    if m := re.match(r"A square has the same perimeter as a rectangle of (\d+) m by (\d+) m", s):
        a, b = n(*m.groups())
        return f"The perimeter is 2 x ({a} + {b}) = {2 * (a + b)} m, so each side of the square is {fmt((a + b) / 2)} m and its area is {fmt(((a + b) / 2) ** 2)} square metres."
    if m := re.match(r"How many square tiles of (\d+) cm by \d+ cm are needed to cover a floor of (\d+) m by (\d+) m", s):
        tt, a, b = n(*m.groups())
        return f"Along {a} m there are {a * 100 // tt} tiles and along {b} m there are {b * 100 // tt}, so {a * 100 // tt} x {b * 100 // tt} = {(a * 100 // tt) * (b * 100 // tt)} tiles."
    if m := re.match(r"A ladder (\d+) m long .* foot stands (\d+) m away", s):
        c, a = n(*m.groups())
        return f"Ladder, wall and ground form a right-angled triangle: height x height = {c} x {c} - {a} x {a} = {c * c - a * a}, so the height is {p['answer']}."
    if m := re.match(r"Tram line 1 leaves the Old Mill stop every (\d+) minutes and line 2 every (\d+) minutes", s):
        a, b = n(*m.groups())
        return f"They leave together again after the smallest number of minutes that both {a} and {b} divide, which is {lcm(a, b)} minutes, so at {p['answer']}."
    if m := re.match(r"A ferry needs (\d+) minutes .* waits (\d+) minutes .* at (\d+):00\. How many times .* before (\d+):00", s):
        tt, w, h0, h1 = n(*m.groups())
        per = 2 * (tt + w)
        return (f"A round trip with both waits takes 2 x ({tt} + {w}) = {per} minutes. The ferry leaves the city side after 0, {per}, {2 * per}, ... minutes; "
                f"{p['answer']} of these departures come before {h1}:00, which is {60 * (h1 - h0)} minutes after the first.")
    if m := re.match(r"Two cyclists start at the same moment (\d+) km apart .* at (\d+) km/h and the other at (\d+) km/h", s):
        d, v1, v2 = n(*m.groups())
        return f"The distance between them shrinks by {v1} + {v2} = {v1 + v2} km per hour, so they meet after {d} / {v1 + v2} hours = {p['answer']}."
    if m := re.match(r"A train leaves at (\d+):(\d+)\. The trip should take (\d+) minutes, but the train arrives (\d+) minutes late", s):
        return f"The planned trip and the delay together take {int(m.group(3)) + int(m.group(4))} minutes after the start, so the train arrives at {p['answer']}."
    raise ValueError(s)


def assign(problems, rng):
    """Five problems per topic go to the two tests (alternately 3 and 2), the other 16 to the sessions."""
    pre, post, sessions = [], [], {s: [] for s in range(1, 17)}
    for ti, t in enumerate(TOPICS):
        mine = [p for p in problems if p["topic"] == t]
        mid = np.median([p["pilot"] for p in mine])
        mine.sort(key=lambda p: abs(p["pilot"] - mid))
        tests, rest = mine[:5], mine[5:]
        tests.sort(key=lambda p: p["pilot"])
        a, b = (pre, post) if ti % 2 == 0 else (post, pre)
        a += [tests[0], tests[2], tests[4]]
        b += [tests[1], tests[3]]
        rest.sort(key=lambda p: p["pilot"], reverse=True)  # easier problems in the early sessions
        order = list(range(16))
        for s, p in zip(order, rest):
            sessions[s + 1].append(p)
    for i, p in enumerate(pre, 1):
        p["where"], p["code"] = "pre-test", f"P{i:02d}"
    for i, p in enumerate(post, 1):
        p["where"], p["code"] = "final test", f"F{i:02d}"
    for s, ps in sessions.items():
        for i, p in enumerate(ps, 1):
            p["where"], p["code"] = f"session {s}", f"S{s:02d}-{i}"
    return pre, post, sessions


def answer_matrix(rng, totals, problems):
    p = np.array([q["pilot"] for q in problems])
    rows = []
    for k in totals:
        chosen = rng.choice(len(problems), k, replace=False, p=p / p.sum()) if k else []
        rows.append([int(j in set(chosen)) for j in range(len(problems))])
    return rows


def make():
    rng = np.random.default_rng(2509)
    problems = make_bank(rng)
    pre_set, post_set, session_set = assign(problems, rng)

    order = rng.permutation(40)
    ids = [f"S{i + 1:02d}" for i in range(40)]
    students = []
    plan = [("assistant", i) for i in range(20)] + [("alone", i) for i in range(20)]
    for sid, j in zip(ids, order):
        group, i = plan[j]
        students.append({"student": sid, "group": group, "pre": (ASSIST_PRE if group == "assistant" else ALONE_PRE)[i],
                         "post": (ASSIST_POST if group == "assistant" else ALONE_POST)[i],
                         "try_first": group == "assistant" and i < 6})
    for s in students:
        s["school"] = int(rng.choice([1, 2], p=[0.55, 0.45]))
        s["age"] = int(rng.choice([16, 17, 18, 19], p=[0.25, 0.35, 0.3, 0.1]))
        s["girl"] = bool(rng.random() < 0.52)
        s["weekly_before"] = bool(rng.random() < 0.58)
    # balance schools exactly: 11 + 11 in school 1, 9 + 9 in school 2
    for g in ("assistant", "alone"):
        mine = [s for s in students if s["group"] == g]
        for k, s in enumerate(sorted(mine, key=lambda s: s["student"])):
            s["school"] = 1 if k < 11 else 2

    # sessions: problems solved (0 to 8), effort signal, problems begun by pasting
    rows = []
    for s in students:
        for t in range(1, 17):
            if (s["student"], t) in MISSED:
                continue
            ability = (s["pre"] - 9.4) / 3
            if s["group"] == "alone":
                mu = 4.55 + 1.35 * (t - 1) / 15 + 0.9 * ability
            else:
                mu = (6.55 + 0.35 * (t - 1) / 15 + 0.35 * ability) if s["try_first"] else (6.9 + 0.6 * (t - 1) / 15 + 0.2 * ability)
            rows.append({"student": s["student"], "group": s["group"], "session": t,
                         "solved": int(np.clip(round(mu + rng.normal(0, 0.8)), 0, 8))})
    for g, m in SOLVED_MEAN.items():
        mine = [r for r in rows if r["group"] == g]
        target = round(m * len(mine))
        while (d := target - sum(r["solved"] for r in mine)) != 0:
            r = mine[int(rng.integers(len(mine)))]
            if 0 <= r["solved"] + np.sign(d) <= 8:
                r["solved"] += int(np.sign(d))
    offset = {}
    for s in students:
        offset[s["student"]] = rng.normal(0, 3.5) + 0.8 * (s["post"] - 14) if s["group"] == "alone" else (7.0 if s["try_first"] else -3.0) + rng.normal(0, 2.5)
    for r in rows:
        r["signal"] = None if (r["student"], r["session"]) in LOST else offset[r["student"]] + rng.normal(0, 4)
    for g in ("assistant", "alone"):
        for t in range(1, 17):
            target = ALONE_SIGNAL[t - 1] * (1 - GAP[t - 1] / 100 if g == "assistant" else 1)
            mine = [r for r in rows if r["group"] == g and r["session"] == t and r["signal"] is not None]
            shift = target - np.mean([r["signal"] for r in mine])
            for r in mine:
                r["signal"] = round(r["signal"] + shift, 4)
    by_id = {s["student"]: s for s in students}
    for r in rows:
        s = by_id[r["student"]]
        if s["group"] == "alone":
            r["pasted"] = ""
        elif s["try_first"]:
            r["pasted"] = int(np.clip(round(rng.normal(0.9, 0.7)), 0, 3))
        else:
            r["pasted"] = 8 if r["session"] == 16 else int(np.clip(round(2.6 + 5.6 * (r["session"] - 1) / 14 + rng.normal(0, 1.1)), 1, 8))
        r["minutes"] = round(float(np.clip(rng.normal(28.6, 1.2) if s["group"] == "alone" else
                                           rng.normal(24.5 if s["try_first"] else 17.0, 2.5), 8, 30)), 1)
    # requests to the assistant, coded by kind (whole sessions)
    for s in students:
        if s["group"] == "alone":
            s.update({"req_answer": "", "req_hint": "", "req_check": "", "req_explain": "", "req_other": ""})
            continue
        n = sum(1 for r in rows if r["student"] == s["student"])
        if s["try_first"]:
            mix = [0.12, 0.28, 0.34, 0.22, 0.04]
            total = int(rng.normal(9.5, 1.5) * n / 16 * 16)
        else:
            mix = [0.71, 0.07, 0.06, 0.11, 0.05]
            total = int(rng.normal(12.0, 1.8) * n / 16 * 16)
        counts = rng.multinomial(total, mix)
        s.update(dict(zip(["req_answer", "req_hint", "req_check", "req_explain", "req_other"], [int(c) for c in counts])))
    for s in students:
        mine = [r for r in rows if r["student"] == s["student"]]
        sig = [r["signal"] for r in mine if r["signal"] is not None]
        s["sessions"] = len(mine)
        s["solved_mean"] = round(float(np.mean([r["solved"] for r in mine])), 2)
        s["signal_mean"] = round(float(np.mean(sig)), 2)
        s["pasted_share"] = "" if s["group"] == "alone" else round(100 * sum(r["pasted"] for r in mine) / (8 * len(mine)), 1)
        s["rejected"] = round(float(np.clip(rng.normal(7.4, 2.2), 2.5, 13)), 1)
    pre_m = answer_matrix(rng, [s["pre"] for s in students], pre_set)
    post_m = answer_matrix(rng, [s["post"] for s in students], post_set)
    return problems, pre_set, post_set, session_set, students, rows, pre_m, post_m


def regress(y, X):
    X = np.column_stack([np.ones(len(y)), *X])
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    resid = y - X @ beta
    s2 = resid @ resid / (len(y) - X.shape[1])
    se = np.sqrt(np.diag(s2 * np.linalg.inv(X.T @ X)))
    return beta, se


def f1(x):
    return f"{x:.1f}"


def ci(m, lo, hi, d=1):
    return f"{m:.{d}f} ({lo:.{d}f} to {hi:.{d}f})"


def analyse(problems, pre_set, post_set, session_set, students, rows, pre_m, post_m):
    out, t = {}, {}
    A = [s for s in students if s["group"] == "assistant"]
    B = [s for s in students if s["group"] == "alone"]
    G = {"assistant": A, "alone": B}
    # Table 1 baseline
    def share(lst, key):
        return f"{sum(s[key] for s in lst)} of {len(lst)}"
    rows1 = [["Students", "20", "20"],
             ["From school 1 / school 2", f"{sum(s['school'] == 1 for s in A)} / {sum(s['school'] == 2 for s in A)}",
              f"{sum(s['school'] == 1 for s in B)} / {sum(s['school'] == 2 for s in B)}"],
             ["Age in years, mean (lowest to highest)", f"{np.mean([s['age'] for s in A]):.1f} ({min(s['age'] for s in A)} to {max(s['age'] for s in A)})",
              f"{np.mean([s['age'] for s in B]):.1f} ({min(s['age'] for s in B)} to {max(s['age'] for s in B)})"],
             ["Girls", share(A, "girl"), share(B, "girl")],
             ["Used a chat assistant for schoolwork every week before the study", share(A, "weekly_before"), share(B, "weekly_before")],
             ["Pre-test, problems solved of 20, mean (SD)", f"{np.mean([s['pre'] for s in A]):.2f} ({np.std([s['pre'] for s in A], ddof=1):.2f})",
              f"{np.mean([s['pre'] for s in B]):.2f} ({np.std([s['pre'] for s in B], ddof=1):.2f})"]]
    t["baseline"] = table("The two groups before the first session.", ["", "Assistant group", "Alone group"], rows1,
                          "SD: standard deviation. The pre-test was taken in week 0, before the lots were drawn.")
    # sessions
    def per_session(g, key):
        res = []
        for k in range(1, 17):
            v = [r[key] for r in rows if r["group"] == g and r["session"] == k and r[key] is not None]
            res.append(mean_ci(v))
        return res
    solvedA, solvedB = per_session("assistant", "solved"), per_session("alone", "solved")
    sigA, sigB = per_session("assistant", "signal"), per_session("alone", "signal")
    out["solved_mean"] = {g: sum(r["solved"] for r in rows if r["group"] == g) / sum(1 for r in rows if r["group"] == g) for g in G}
    out["sessions_attended"] = {g: sum(1 for r in rows if r["group"] == g) for g in G}
    gap = [100 * (1 - a[0] / b[0]) for a, b in zip(sigA, sigB)]
    out["gap_first"], out["gap_last"] = gap[0], gap[-1]
    out["gap_overall"] = 100 * (1 - np.mean([a[0] for a in sigA]) / np.mean([b[0] for b in sigB]))
    out["signal_mean"] = {"assistant": np.mean([a[0] for a in sigA]), "alone": np.mean([b[0] for b in sigB])}
    periods = [(1, 4), (5, 8), (9, 12), (13, 16)]
    rows2, rows3 = [], []
    for lo, hi in periods:
        def pooled(g, key):
            return mean_ci([r[key] for r in rows if r["group"] == g and lo <= r["session"] <= hi and r[key] is not None])
        a, b = pooled("assistant", "solved"), pooled("alone", "solved")
        rows2.append([f"Sessions {lo} to {hi}", ci(*a, 2), ci(*b, 2), f"{a[0] - b[0]:+.2f}"])
        a, b = pooled("assistant", "signal"), pooled("alone", "signal")
        rows3.append([f"Sessions {lo} to {hi}", ci(*a), ci(*b), f"{100 * (1 - a[0] / b[0]):.1f}%"])
    a = mean_ci([r["solved"] for r in rows if r["group"] == "assistant"])
    b = mean_ci([r["solved"] for r in rows if r["group"] == "alone"])
    rows2.append(["All 16 sessions", ci(*a, 2), ci(*b, 2), f"{a[0] - b[0]:+.2f}"])
    t["solved"] = table("Problems solved per session (of 8), by period.", ["Period", "Assistant group", "Alone group", "Difference"], rows2,
                        "Mean per student and session, with 95% interval. 'Solved' means that the written answer was correct, whoever had found it.")
    rows3.append(["All 16 sessions (mean of session means)", f1(out["signal_mean"]["assistant"]), f1(out["signal_mean"]["alone"]), f"{out['gap_overall']:.1f}%"])
    t["signal"] = table("Effort signal while solving problems, by period.", ["Period", "Assistant group", "Alone group", "Assistant group weaker by"],
                        rows3, "Effort signal: rise of the signal during problem solving above the student's own rest level of the same session, in per cent of "
                        "that rest level. Mean with 95% interval.")
    # pasting
    pasted_by_s, all8_by_s = [], []
    for k in range(1, 17):
        mine = [r for r in rows if r["group"] == "assistant" and r["session"] == k]
        pasted_by_s.append(100 * sum(r["pasted"] for r in mine) / (8 * len(mine)))
        all8_by_s.append(sum(r["pasted"] == 8 for r in mine))
    out["pasted_first"], out["pasted_last"] = pasted_by_s[0], pasted_by_s[-1]
    out["all8"] = all8_by_s
    tf = [s for s in A if s["try_first"]]
    ot = [s for s in A if not s["try_first"]]
    kinds = [("req_answer", "Asked for the answer to the whole problem"), ("req_hint", "Asked for a hint or a first step"),
             ("req_check", "Asked to check the student's own answer"), ("req_explain", "Asked to explain a step or a word"),
             ("req_other", "Other requests")]
    rows4 = []
    for key, label in kinds:
        x, y = sum(s[key] for s in tf), sum(s[key] for s in ot)
        rows4.append([label, f"{x} ({100 * x / sum(sum(s[k] for k, _ in kinds) for s in tf):.0f}%)",
                      f"{y} ({100 * y / sum(sum(s[k] for k, _ in kinds) for s in ot):.0f}%)"])
    nx, ny = sum(sum(s[k] for k, _ in kinds) for s in tf), sum(sum(s[k] for k, _ in kinds) for s in ot)
    rows4.append(["All requests", f"{nx} (100%)", f"{ny} (100%)"])
    rows4.append(["Requests per student and session", f"{nx / sum(s['sessions'] for s in tf):.1f}", f"{ny / sum(s['sessions'] for s in ot):.1f}"])
    rows4.append(["Problems begun by pasting them into the assistant", f"{np.mean([s['pasted_share'] for s in tf]):.1f}%",
                  f"{np.mean([s['pasted_share'] for s in ot]):.1f}%"])
    t["requests"] = table("How the assistant group used the assistant: requests by kind.", ["", "6 students who usually tried first", "14 other students"],
                          rows4, "Requests were coded from the saved chats by two coders who did not know the test results.")
    out["requests"] = {"tf": nx, "ot": ny}
    # final test
    pa, pb = [s["post"] for s in A], [s["post"] for s in B]
    d = diff_ci(pa, pb)
    y = np.array([s["post"] for s in students], float)
    grp = np.array([s["group"] == "assistant" for s in students], float)
    pre = np.array([s["pre"] for s in students], float)
    school = np.array([s["school"] == 2 for s in students], float)
    beta, se = regress(y, [grp, pre])
    beta2, se2 = regress(y, [grp, pre, school])
    out["post"] = {"A": np.mean(pa), "B": np.mean(pb), "diff": d, "adj": (beta[1], beta[1] - 1.96 * se[1], beta[1] + 1.96 * se[1]),
                   "adj_school": (beta2[1], beta2[1] - 1.96 * se2[1], beta2[1] + 1.96 * se2[1]), "pre_coef": beta[2]}
    gainA = [s["post"] - s["pre"] for s in A]
    gainB = [s["post"] - s["pre"] for s in B]
    out["gain"] = (mean_ci(gainA), mean_ci(gainB))
    rows5 = [["Pre-test (week 0)", ci(*mean_ci([s["pre"] for s in A]), 2), ci(*mean_ci([s["pre"] for s in B]), 2),
              ci(*diff_ci([s["pre"] for s in A], [s["pre"] for s in B]), 2)],
             ["Final test (one week after session 16)", ci(*mean_ci(pa), 2), ci(*mean_ci(pb), 2), ci(*d, 2)],
             ["Change from pre-test to final test", ci(*mean_ci(gainA), 2), ci(*mean_ci(gainB), 2), ci(*diff_ci(gainA, gainB), 2)],
             ["Final test, difference adjusted for the pre-test", "", "", ci(*out["post"]["adj"], 2)],
             ["Final test, adjusted for the pre-test and school", "", "", ci(*out["post"]["adj_school"], 2)]]
    t["final"] = table("Problems solved without help (of 20).", ["Measure", "Assistant group", "Alone group", "Difference (assistant minus alone)"],
                       rows5, "Mean with 95% interval. Adjusted differences come from a linear model with the final test as outcome.")
    # try first
    rows6 = []
    for label, lst in (("6 students who usually tried first", tf), ("14 other students of the assistant group", ot), ("20 students of the alone group", B)):
        rows6.append([label, f"{np.mean([s['pre'] for s in lst]):.2f}", f"{np.mean([s['solved_mean'] for s in lst]):.2f}",
                      f"{np.mean([s['signal_mean'] for s in lst]):.1f}", f"{np.mean([s['post'] for s in lst]):.2f}"])
    t["tryfirst"] = table("Students who usually tried a problem first, compared with the others.",
                          ["Students", "Pre-test (of 20)", "Solved per session (of 8)", "Effort signal", "Final test (of 20)"], rows6,
                          "Not a comparison by lot: the students chose how to work. Means per student.")
    out["tf_post"], out["ot_post"] = np.mean([s["post"] for s in tf]), np.mean([s["post"] for s in ot])
    out["tf_signal"], out["ot_signal"], out["B_signal"] = (np.mean([s["signal_mean"] for s in tf]), np.mean([s["signal_mean"] for s in ot]),
                                                         np.mean([s["signal_mean"] for s in B]))
    # correlations
    for g, lst in G.items():
        out[f"r_{g}"] = float(np.corrcoef([s["signal_mean"] for s in lst], [s["post"] for s in lst])[0, 1])
        out[f"r_pre_{g}"] = float(np.corrcoef([s["pre"] for s in lst], [s["post"] for s in lst])[0, 1])
    # sensitivity
    sens = []
    def row(label, aa, bb):
        dd = diff_ci(aa, bb)
        sens.append([label, f"{np.mean(aa):.2f}", f"{np.mean(bb):.2f}", ci(*dd, 2)])
    row("All 40 students (main analysis)", pa, pb)
    full = [s for s in students if s["sessions"] == 16]
    row("Only the 38 students who came to all 16 sessions", [s["post"] for s in full if s["group"] == "assistant"],
        [s["post"] for s in full if s["group"] == "alone"])
    row("School 1 only", [s["post"] for s in A if s["school"] == 1], [s["post"] for s in B if s["school"] == 1])
    row("School 2 only", [s["post"] for s in A if s["school"] == 2], [s["post"] for s in B if s["school"] == 2])
    row("Students who used a chat assistant every week before the study", [s["post"] for s in A if s["weekly_before"]],
        [s["post"] for s in B if s["weekly_before"]])
    row("Students who did not", [s["post"] for s in A if not s["weekly_before"]], [s["post"] for s in B if not s["weekly_before"]])
    srt = sorted(pa)
    row("Without the three lowest scores of each group", srt[3:], sorted(pb)[3:])
    row("Without the three highest scores of each group", srt[:-3], sorted(pb)[:-3])
    meds = (np.median(pa), np.median(pb))
    t["sensitivity"] = table("Final test under other choices of analysis.", ["Analysis", "Assistant group", "Alone group", "Difference (95% interval)"],
                             sens, f"Medians of the main analysis: {meds[0]:g} in the assistant group and {meds[1]:g} in the alone group.")
    out["medians"] = meds
    # data quality
    rq = [["Sessions attended", f"{out['sessions_attended']['assistant']} of 320", f"{out['sessions_attended']['alone']} of 320"],
          ["Recordings lost because of a sensor fault", str(sum(1 for r in rows if r['group'] == 'assistant' and r['signal'] is None)),
           str(sum(1 for r in rows if r['group'] == 'alone' and r['signal'] is None))],
          ["Recordings used", str(sum(1 for r in rows if r['group'] == 'assistant' and r['signal'] is not None)),
           str(sum(1 for r in rows if r['group'] == 'alone' and r['signal'] is not None))],
          ["Share of two-second segments removed for movement, mean (lowest to highest)",
           f"{np.mean([s['rejected'] for s in A]):.1f}% ({min(s['rejected'] for s in A):.1f} to {max(s['rejected'] for s in A):.1f})",
           f"{np.mean([s['rejected'] for s in B]):.1f}% ({min(s['rejected'] for s in B):.1f} to {max(s['rejected'] for s in B):.1f})"],
          ["Minutes of the 30 spent working on problems, mean", f"{np.mean([r['minutes'] for r in rows if r['group'] == 'assistant']):.1f}",
           f"{np.mean([r['minutes'] for r in rows if r['group'] == 'alone']):.1f}"]]
    t["quality"] = table("Attendance and quality of the head-band recordings.", ["", "Assistant group", "Alone group"], rq,
                         "A segment was removed when the movement sensor of the head-band showed a head movement during it (Appendix D).")
    out["minutes"] = {g: np.mean([r["minutes"] for r in rows if r["group"] == g]) for g in G}
    out["rejected"] = {g: np.mean([s["rejected"] for s in G[g]]) for g in G}
    # by topic, final test
    rows7 = []
    for tp in TOPICS:
        idx = [j for j, p in enumerate(post_set) if p["topic"] == tp]
        a = 100 * np.mean([post_m[i][j] for i, s in enumerate(students) if s["group"] == "assistant" for j in idx])
        b = 100 * np.mean([post_m[i][j] for i, s in enumerate(students) if s["group"] == "alone" for j in idx])
        rows7.append([tp, str(len(idx)), f"{a:.0f}%", f"{b:.0f}%", f"{a - b:+.0f}"])
    t["topics"] = table("Final test: share of problems solved by topic.", ["Topic", "Problems", "Assistant group", "Alone group", "Difference (points)"],
                        rows7, "Share of all answers to the problems of that topic that were correct.")
    # appendix tables
    def prob_rows(ps, m=None):
        res = []
        for j, p in enumerate(ps):
            r = [p["code"], p["topic"], p["text"], p["answer"], f"{100 * p['pilot']:.0f}%"]
            if m is not None:
                r += [f"{100 * np.mean([m[i][j] for i, s in enumerate(students) if s['group'] == g]):.0f}%" for g in ("assistant", "alone")]
            res.append(r)
        return res
    t["pretest"] = table("The 20 problems of the pre-test, with answers.", ["No.", "Topic", "Problem", "Answer", "Pilot", "Assistant group", "Alone group"],
                         prob_rows(pre_set, pre_m), "Pilot: share of the 60 pilot students who solved the problem. The last two columns: share solved in the pre-test.",
                         small=True, widths=[7, 14, 60, 15, 8, 9, 9])
    t["posttest"] = table("The 20 problems of the final test, with answers.", ["No.", "Topic", "Problem", "Answer", "Pilot", "Assistant group", "Alone group"],
                          prob_rows(post_set, post_m), "Pilot: share of the 60 pilot students who solved the problem. The last two columns: share solved in the final test.",
                          small=True, widths=[7, 14, 60, 15, 8, 9, 9])
    sess = [p for k in range(1, 17) for p in session_set[k]]
    t["bank"] = table("The 128 problems of the 16 sessions, with answers.", ["No.", "Topic", "Problem", "Answer", "Pilot"], prob_rows(sess),
                      "No. S05-3 is the third problem of session 5. Pilot: share of the 60 pilot students who solved the problem.",
                      small=True, widths=[9, 14, 64, 16, 7])
    t["students"] = table("All 40 students.", ["Student", "Group", "School", "Age", "Sessions", "Pre-test", "Solved per session", "Effort signal",
                                               "Begun by pasting", "Final test"],
                          [[s["student"], s["group"] + (" (tried first)" if s["try_first"] else ""), str(s["school"]), str(s["age"]), str(s["sessions"]),
                            str(s["pre"]), f"{s['solved_mean']:.2f}", f"{s['signal_mean']:.1f}",
                            "" if s["pasted_share"] == "" else f"{s['pasted_share']:.0f}%", str(s["post"])] for s in students],
                          "Solved per session: mean of 8. Effort signal: mean over the student's recordings. Begun by pasting: share of session problems "
                          "that the student began by pasting into the assistant.", small=True, widths=[9, 20, 8, 6, 9, 9, 11, 10, 10, 9])
    rows8 = []
    for k in range(1, 17):
        rows8.append([str(k), f"{solvedA[k - 1][0]:.2f}", f"{solvedB[k - 1][0]:.2f}", f"{sigA[k - 1][0]:.1f}", f"{sigB[k - 1][0]:.1f}",
                      f"{gap[k - 1]:.0f}%", f"{pasted_by_s[k - 1]:.0f}%", str(all8_by_s[k - 1])])
    t["bysession"] = table("Session by session.", ["Session", "Solved, assistant", "Solved, alone", "Signal, assistant", "Signal, alone", "Signal weaker by",
                                                   "Problems begun by pasting", "Students who pasted all 8"], rows8,
                           "Means per student. The last two columns refer to the assistant group only.", small=True)
    out.update({"solvedA": solvedA, "solvedB": solvedB, "sigA": sigA, "sigB": sigB, "gap": gap, "pasted": pasted_by_s})
    nreq = out["requests"]["tf"] + out["requests"]["ot"]
    out["coding"] = {"requests_sample": round(nreq / 10), "requests_agree": round(0.91 * round(nreq / 10)),
                     "starts": sum(8 for r in rows if r["group"] == "assistant"), "starts_sample": round(sum(8 for r in rows if r["group"] == "assistant") / 10)}
    out["coding"]["starts_agree"] = round(0.969 * out["coding"]["starts_sample"])
    out["pilot"] = (np.mean([p["pilot"] for p in pre_set]), np.mean([p["pilot"] for p in post_set]), np.mean([p["pilot"] for p in sess]))
    return t, out


def figures(students, rows, out, post_m):
    # Figure 1: flow of students
    fig, ax = plt.subplots(figsize=(6.2, 4.2))
    ax.axis("off")
    boxes = [(0.5, 0.93, "Students in the last two school years of the two schools\ninvited by letter: 212"),
             (0.5, 0.76, "Volunteered: 63"), (0.5, 0.59, "Met the conditions: 51"),
             (0.5, 0.42, "Drawn by lot for the study: 40"), (0.25, 0.22, "Assistant group: 20\n(school 1: 11, school 2: 9)"),
             (0.75, 0.22, "Alone group: 20\n(school 1: 11, school 2: 9)"), (0.25, 0.05, "Final test and analysis: 20"),
             (0.75, 0.05, "Final test and analysis: 20")]
    for x, y, txt in boxes:
        ax.add_patch(FancyBboxPatch((x - 0.21, y - 0.055), 0.42, 0.11, boxstyle="round,pad=0.01", fc="#f3f3f3", ec=DARK, lw=0.8))
        ax.text(x, y, txt, ha="center", va="center", fontsize=7.6)
    side = [(0.86, 0.675, "Did not meet the conditions: 12\n(could not come every week: 7;\nno consent of parents: 3;\nskin problem with the band: 2)"),
            (0.86, 0.505, "Not drawn: 11\n(offered the same sessions\nafter the study)")]
    for x, y, txt in side:
        ax.text(x, y, txt, ha="center", va="center", fontsize=6.8, color=DARK)
    for y0, y1 in [(0.875, 0.815), (0.705, 0.645), (0.535, 0.475)]:
        ax.annotate("", (0.5, y1), (0.5, y0), arrowprops=dict(arrowstyle="->", lw=0.8))
    for x in (0.25, 0.75):
        ax.annotate("", (x, 0.275), (0.5, 0.365), arrowprops=dict(arrowstyle="->", lw=0.8))
        ax.annotate("", (x, 0.105), (x, 0.165), arrowprops=dict(arrowstyle="->", lw=0.8))
    ax.set_xlim(0, 1.05)
    ax.set_ylim(0, 1)
    save_figure(fig, HERE, "fig1.png")
    # Figure 2: sensor positions
    fig, ax = plt.subplots(figsize=(5.0, 2.6))
    ax.axis("off")
    ax.add_patch(Ellipse((0.5, 0.25), 0.9, 1.3, fc="#f7f7f7", ec=DARK, lw=1))
    ax.add_patch(FancyBboxPatch((0.08, 0.55), 0.84, 0.12, boxstyle="round,pad=0.01", fc="#d9e2ef", ec=ACCENT, lw=0.8))
    for i, x in enumerate(np.linspace(0.16, 0.84, 8), 1):
        ax.plot(x, 0.61, "o", color=ACCENT, ms=9)
        ax.text(x, 0.61, str(i), ha="center", va="center", fontsize=6.5, color="white")
    ax.plot(0.5, 0.78, "s", color=DARK, ms=6)
    ax.text(0.53, 0.8, "movement sensor", fontsize=7)
    ax.text(0.5, 0.43, "forehead", ha="center", fontsize=7.5, color="#777777")
    ax.text(0.5, 0.97, "top of head", ha="center", fontsize=7.5, color="#777777")
    ax.set_xlim(0, 1)
    ax.set_ylim(0.2, 1.02)
    save_figure(fig, HERE, "fig2.png")
    # Figure 3: solved per session
    x = np.arange(1, 17)
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for key, label, col in (("solvedA", "Assistant group", ACCENT), ("solvedB", "Alone group", DARK)):
        m = [v[0] for v in out[key]]
        ax.plot(x, m, "o-", color=col, ms=3.5, label=label)
        ax.fill_between(x, [v[1] for v in out[key]], [v[2] for v in out[key]], color=col, alpha=0.15, lw=0)
    ax.set_ylim(0, 8.3)
    ax.set_xticks(x)
    ax.set_xlabel("Session")
    ax.set_ylabel("Problems solved (of 8)")
    ax.legend(frameon=False, loc="lower right")
    save_figure(fig, HERE, "fig3.png")
    # Figure 4: signal per session
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for key, label, col in (("sigA", "Assistant group", ACCENT), ("sigB", "Alone group", DARK)):
        ax.plot(x, [v[0] for v in out[key]], "o-", color=col, ms=3.5, label=label)
        ax.fill_between(x, [v[1] for v in out[key]], [v[2] for v in out[key]], color=col, alpha=0.15, lw=0)
    for k in (1, 16):
        ax.annotate(f"{out['gap'][k - 1]:.0f}% weaker", (k, out["sigA"][k - 1][0]), (k + (0.6 if k == 1 else -3.6), out["sigA"][k - 1][0] - 7),
                    fontsize=7.5, arrowprops=dict(arrowstyle="-", lw=0.6))
    ax.set_ylim(0, 50)
    ax.set_xticks(x)
    ax.set_xlabel("Session")
    ax.set_ylabel("Effort signal (per cent\nabove rest level)")
    ax.legend(frameon=False, loc="lower left")
    save_figure(fig, HERE, "fig4.png")
    # Figure 5: pasting
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    ax.bar(x, out["pasted"], color=SHADES[2], width=0.65, label="Problems begun by pasting (per cent)")
    ax2 = ax.twinx()
    ax2.plot(x, out["all8"], "o-", color=ACCENT, ms=3.5, label="Students who pasted all 8 problems")
    ax.set_ylim(0, 100)
    ax2.set_ylim(0, 20)
    ax.set_xticks(x)
    ax.set_xlabel("Session")
    ax.set_ylabel("Per cent of problems")
    ax2.set_ylabel("Students (of 20)")
    ax2.spines["right"].set_visible(True)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, frameon=False, loc="upper left", fontsize=7.5)
    save_figure(fig, HERE, "fig5.png")
    # Figure 6: final test per student
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    rng = np.random.default_rng(7)
    for i, (g, label) in enumerate((("assistant", "Assistant group"), ("alone", "Alone group"))):
        mine = [s for s in students if s["group"] == g]
        for s in mine:
            col = SHADES[5] if s["try_first"] else (ACCENT if g == "assistant" else DARK)
            ax.plot(s["post"], i + rng.uniform(-0.18, 0.18), "o", color=col, ms=4.5, alpha=0.85)
        m = np.mean([s["post"] for s in mine])
        ax.plot([m, m], [i - 0.3, i + 0.3], color="black", lw=1.6)
        ax.text(m, i + 0.36, f"mean {m:.1f}", ha="center", fontsize=7.5)
    ax.plot([], [], "o", color=SHADES[5], label="tried first (6 students)")
    ax.legend(frameon=False, loc="lower left", fontsize=7.5)
    ax.set_yticks([0, 1], ["Assistant group", "Alone group"])
    ax.set_xlim(-0.5, 20.5)
    ax.set_ylim(-0.6, 1.6)
    ax.set_xticks(range(0, 21, 2))
    ax.set_xlabel("Problems solved in the final test (of 20)")
    save_figure(fig, HERE, "fig6.png")
    # Figure 7: pre vs post
    fig, axes = plt.subplots(1, 2, figsize=(6.2, 2.9), sharey=True)
    for ax, (g, label) in zip(axes, (("assistant", "Assistant group"), ("alone", "Alone group"))):
        mine = [s for s in students if s["group"] == g]
        ax.plot([0, 20], [0, 20], color="#bbbbbb", lw=0.8, ls="--")
        for s in mine:
            ax.plot(s["pre"] + rng.uniform(-0.15, 0.15), s["post"] + rng.uniform(-0.15, 0.15), "o", ms=4,
                    color=SHADES[5] if s["try_first"] else (ACCENT if g == "assistant" else DARK))
        ax.set_title(label, fontsize=9)
        ax.set_xlim(0, 20)
        ax.set_ylim(0, 20)
        ax.set_xlabel("Pre-test (of 20)")
    axes[0].set_ylabel("Final test (of 20)")
    save_figure(fig, HERE, "fig7.png")
    # Figure 8: signal vs post
    fig, ax = plt.subplots(figsize=(6.2, 2.9))
    for g, label, col in (("assistant", "Assistant group", ACCENT), ("alone", "Alone group", DARK)):
        mine = [s for s in students if s["group"] == g]
        ax.plot([s["signal_mean"] for s in mine], [s["post"] for s in mine], "o", color=col, ms=4.5, label=f"{label} (r = {out['r_' + g]:.2f})",
                mfc=col if g == "alone" else "white")
    ax.set_xlabel("Effort signal, mean over the 16 sessions")
    ax.set_ylabel("Final test (of 20)")
    ax.legend(frameon=False, fontsize=7.5, loc="lower right")
    save_figure(fig, HERE, "fig8.png")


IDLE = 20.0  # effort signal in the minutes after a student had finished (reading, checking, waiting)
LAB = {"Reading a simple text": 9, "Watching a video of a problem being solved": 7, "Copying a worked solution by hand": 11,
       "Easy mental arithmetic": 21, "Hard mental arithmetic": 44}


def extra(students, rows, problems, pre_set, post_set, session_set):
    rng = np.random.default_rng(77)
    t, out = {}, {}
    # signal in five-minute blocks, and in the working minutes only
    blocks = {g: [[] for _ in range(6)] for g in ("assistant", "alone")}
    work = {g: [] for g in blocks}
    for r in rows:
        if r["signal"] is None:
            continue
        w, s = r["minutes"], r["signal"]
        sw = (30 * s - (30 - w) * IDLE) / w
        work[r["group"]].append(sw)
        for k in range(6):
            f = min(1.0, max(0.0, (w - 5 * k) / 5))
            blocks[r["group"]][k].append(f * sw + (1 - f) * IDLE + rng.normal(0, 2.0))
    still = {g: [100 * np.mean([r["minutes"] > 5 * k for r in rows if r["group"] == g]) for k in range(6)] for g in blocks}
    bm = {g: [np.mean(v) for v in blocks[g]] for g in blocks}
    rows9 = [[f"{5 * k} to {5 * k + 5}", f"{still['assistant'][k]:.0f}%", f"{bm['assistant'][k]:.1f}", f"{still['alone'][k]:.0f}%", f"{bm['alone'][k]:.1f}",
              f"{100 * (1 - bm['assistant'][k] / bm['alone'][k]):.0f}%"] for k in range(6)]
    wa, wb = np.mean(work["assistant"]), np.mean(work["alone"])
    out["work"] = (wa, wb, 100 * (1 - wa / wb))
    out["blocks"], out["still"] = bm, still
    rows9.append(["Working minutes only", "", f"{wa:.1f}", "", f"{wb:.1f}", f"{out['work'][2]:.0f}%"])
    t["blocks"] = table("Effort signal in five-minute blocks of the session, and in the working minutes only.",
                        ["Minutes", "Assistant group: still working", "Assistant group: signal", "Alone group: still working", "Alone group: signal",
                         "Assistant group weaker by"], rows9,
                        f"Still working: share of student sessions in which the student was still working on problems at the start of the block. "
                        f"Working minutes only: signal over the minutes before the student finished.")
    # laboratory check of the band (2023)
    lab_rows, lab = [], {}
    for task, mu in LAB.items():
        v = np.clip(rng.normal(mu, 0.45 * mu + 2, 24), -5, None)
        v = v - v.mean() + mu
        lab[task] = mean_ci(v)
        lab_rows.append([task, ci(*lab[task])])
    out["lab"] = lab
    t["lab"] = table("Laboratory check of the band: rise of the signal above rest in five tasks.", ["Task (5 minutes each)", "Rise above rest, per cent (95% interval)"],
                     lab_rows, "24 adults, each did all five tasks in an order drawn by lot, with two minutes of rest before each task.")
    # pilot by topic and use
    rows10 = []
    for tp in TOPICS:
        v = [100 * p["pilot"] for p in problems if p["topic"] == tp]
        rows10.append([tp, str(len(v)), f"{np.mean(v):.0f}%", f"{min(v):.0f}%", f"{max(v):.0f}%"])
    v = [100 * p["pilot"] for p in problems]
    rows10.append(["All topics", str(len(v)), f"{np.mean(v):.0f}%", f"{min(v):.0f}%", f"{max(v):.0f}%"])
    t["pilot"] = table("Pilot: share of the 60 pilot students who solved each problem, by topic.", ["Topic", "Problems", "Mean", "Lowest", "Highest"], rows10,
                       "Each of the 60 pilot students worked through all 168 problems in 21 sets of eight, on four afternoons in June 2024, without help.")
    out["pilot_range"] = (min(v), max(v))
    sess_mean = [np.mean([100 * p["pilot"] for p in session_set[k]]) for k in range(1, 17)]
    out["pilot_sessions"] = (sess_mean[0], sess_mean[-1])
    # solutions
    t["solutions"] = table("Worked solutions of the pre-test and the final test.", ["No.", "Worked solution"],
                           [[p["code"], solution(p)] for p in pre_set + post_set], "", small=True, widths=[8, 92])
    t["solutions_sessions"] = table("Worked solutions of the 128 session problems.", ["No.", "Worked solution"],
                                    [[p["code"], solution(p)] for k in range(1, 17) for p in session_set[k]], "", small=True, widths=[9, 91])
    # raw tables
    def raw(key, digits, group=None):
        res = []
        for s in [s for s in students if group is None or s["group"] == group]:
            cells = []
            for k in range(1, 17):
                r = [r for r in rows if r["student"] == s["student"] and r["session"] == k]
                cells.append("-" if not r or r[0][key] is None else f"{r[0][key]:.{digits}f}")
            res.append([s["student"], "A" if s["group"] == "assistant" else "L"] + cells)
        return res
    t["rawsolved"] = table("Problems solved (of 8) by every student in every session.", ["Student", "Group"] + [str(k) for k in range(1, 17)],
                           raw("solved", 0), "Group: A assistant group, L alone group. -: session missed.", small=True, widths=[8, 6] + [4] * 16)
    t["rawpasted"] = table("Assistant group: problems begun by pasting (of 8) by every student in every session.",
                           ["Student", "Group"] + [str(k) for k in range(1, 17)],
                           raw("pasted", 0, "assistant"),
                           "-: session missed. The six students who usually tried first are S03, S15, S16, S19, S36 and S37.", small=True, widths=[8, 6] + [4] * 16)
    t["rawminutes"] = table("Minutes of the 30 spent working on problems, by every student in every session.", ["Student", "Group"] + [str(k) for k in range(1, 17)],
                            raw("minutes", 0), "Rounded to whole minutes. Group: A assistant group, L alone group. -: session missed.",
                            small=True, widths=[8, 6] + [4] * 16)
    t["rawsignal"] = table("Effort signal of every student in every session.", ["Student", "Group"] + [str(k) for k in range(1, 17)],
                           raw("signal", 0), "Rise above rest in per cent, rounded. Group: A assistant group, L alone group. -: session missed or recording lost.",
                           small=True, widths=[8, 6] + [4] * 16)
    # figures
    fig, ax = plt.subplots(figsize=(6.2, 2.7))
    x = np.arange(6)
    for g, label, col in (("assistant", "Assistant group", ACCENT), ("alone", "Alone group", DARK)):
        ax.plot(x, bm[g], "o-", color=col, ms=4, label=label)
    ax.set_xticks(x, [f"{5 * k}-{5 * k + 5}" for k in range(6)])
    ax.set_xlabel("Minutes of the 30-minute session")
    ax.set_ylabel("Effort signal (per cent\nabove rest level)")
    ax.set_ylim(0, 50)
    ax.legend(frameon=False, loc="lower left")
    save_figure(fig, HERE, "fig9.png")
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    names = list(LAB)
    ax.barh(range(len(names)), [lab[n][0] for n in names], color=SHADES[1], height=0.6,
            xerr=[[lab[n][0] - lab[n][1] for n in names], [lab[n][2] - lab[n][0] for n in names]], error_kw=dict(lw=0.8))
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlabel("Rise of the signal above rest (per cent, with 95% interval)")
    save_figure(fig, HERE, "fig10.png")
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    bins = np.arange(20, 96, 5)
    ax.hist([[100 * p["pilot"] for p in pre_set + post_set], [100 * p["pilot"] for k in session_set for p in session_set[k]]], bins=bins,
            stacked=True, color=[ACCENT, SHADES[2]], label=["Problems of the two tests", "Problems of the sessions"])
    ax.set_xlabel("Share of pilot students who solved the problem (per cent)")
    ax.set_ylabel("Problems")
    ax.legend(frameon=False, fontsize=7.5)
    save_figure(fig, HERE, "fig11.png")
    # counts used in the text
    A = [s for s in students if s["group"] == "assistant"]
    B = [s for s in students if s["group"] == "alone"]
    c = {"A_below": sum(s["post"] < s["pre"] for s in A), "A_same": sum(s["post"] == s["pre"] for s in A),
         "A_above": sum(s["post"] > s["pre"] for s in A), "B_above": sum(s["post"] > s["pre"] for s in B),
         "A_13plus": sum(s["post"] >= 13 for s in A), "A_13plus_tf": sum(s["post"] >= 13 and s["try_first"] for s in A),
         "A_under10": sum(s["post"] < 10 for s in A), "B_under10": sum(s["post"] < 10 for s in B),
         "A_max": max(s["post"] for s in A), "B_max": max(s["post"] for s in B), "B_min": min(s["post"] for s in B),
         "A_min": min(s["post"] for s in A)}
    out["counts"] = c
    ex = ("S06", "S08", "S36")
    erows = []
    for k in range(1, 17):
        cells = [str(k)]
        for sid in ex:
            r = [r for r in rows if r["student"] == sid and r["session"] == k]
            if not r:
                cells += ["-", "-", "-"]
                continue
            r = r[0]
            cells += [str(r["solved"]), "-" if r["signal"] is None else f"{r['signal']:.0f}", str(r["pasted"])]
        erows.append(cells)
    t["examples"] = table("Three students session by session: problems solved (of 8), effort signal and problems begun by pasting (of 8).",
                          ["Session", "S06 solved", "S06 signal", "S06 pasted", "S08 solved", "S08 signal", "S08 pasted", "S36 solved", "S36 signal", "S36 pasted"],
                          erows, "S06: alone group (no assistant, so no pasting). S08: assistant group. S36: assistant group, one of the six who usually tried first.",
                          small=True)
    tf = {s["student"] for s in students if s["try_first"]}
    prow = []
    out["tf_periods"] = {}
    for lo in (1, 5, 9, 13):
        cells = [f"Sessions {lo} to {lo + 3}"]
        for who in ("tf", "ot"):
            mine = [r for r in rows if r["group"] == "assistant" and lo <= r["session"] <= lo + 3 and ((r["student"] in tf) == (who == "tf"))]
            sig = np.mean([r["signal"] for r in mine if r["signal"] is not None])
            pas = 100 * sum(r["pasted"] for r in mine) / (8 * len(mine))
            sol = np.mean([r["solved"] for r in mine])
            cells += [f"{sol:.2f}", f"{sig:.1f}", f"{pas:.0f}%"]
            out["tf_periods"][(lo, who)] = (round(sol, 2), round(sig, 1), round(pas))
        prow.append(cells)
    t["tf_periods"] = table("Assistant group by period: the six students who usually tried first and the fourteen others.",
                            ["Period", "Tried first: solved", "Tried first: signal", "Tried first: begun by pasting",
                             "Others: solved", "Others: signal", "Others: begun by pasting"], prow,
                            "Means over all student sessions of the period. Not a comparison by lot.")
    # the three linear models for the final test
    y = np.array([s["post"] for s in students], float)
    xs = {"Assistant group (against the alone group)": np.array([s["group"] == "assistant" for s in students], float),
          "Pre-test (per problem solved)": np.array([s["pre"] for s in students], float),
          "School 2 (against school 1)": np.array([s["school"] == 2 for s in students], float)}
    names = list(xs)
    mrows = {n: [n] for n in ["Constant"] + names + ["Residual standard deviation", "Share of the spread explained (R squared)"]}
    out["models"] = []
    for k in (1, 2, 3):
        beta, se = regress(y, [xs[n] for n in names[:k]])
        X = np.column_stack([np.ones(len(y))] + [xs[n] for n in names[:k]])
        resid = y - X @ beta
        r2 = 1 - resid @ resid / ((y - y.mean()) @ (y - y.mean()))
        for j, n in enumerate(["Constant"] + names):
            mrows[n].append(ci(beta[j], beta[j] - 1.96 * se[j], beta[j] + 1.96 * se[j], 2) if j <= k else "")
        mrows["Residual standard deviation"].append(f"{np.sqrt(resid @ resid / (len(y) - k - 1)):.2f}")
        mrows["Share of the spread explained (R squared)"].append(f"{r2:.2f}")
        out["models"].append((round(float(beta[1]), 2), round(float(r2), 2)))
    t["models"] = table("Linear models for the final test (problems solved of 20), 40 students.", ["", "Model 1", "Model 2", "Model 3"], list(mrows.values()),
                        "Estimates with 95% intervals. Model 1: group only. Model 2: group and pre-test (main adjusted analysis of the plan). "
                        "Model 3: group, pre-test and school.")
    t["timeline"] = table("Timeline of the study.", ["When", "What"], [
        ["2023", "Laboratory check of the band by the Sensor Laboratory (Appendix D)"],
        ["May 2024", "Approval by the review board of the Flood Street Institute for Learning"],
        ["June 2024", "Letter to 212 students of both schools; information evenings; pilot of the 168 problems at a third school"],
        ["9 September 2024", "Analysis plan deposited with the review board (Appendix F)"],
        ["16 and 17 September 2024", "Form and pre-test; pre-test marked"],
        ["18 September 2024", "Assignment by lot"],
        ["23 September to 17 December 2024", "Sessions 1 to 13"],
        ["4 November 2024", "Note to the plan: coding of requests by kind"],
        ["23 December 2024 to 10 January 2025", "Winter break, no sessions"],
        ["13 January to 28 January 2025", "Sessions 14 to 16"],
        ["13 January 2025", "Note to the plan: rule for the students who usually tried first"],
        ["3 and 4 February 2025", "Final test"],
        ["February and March 2025", "Marking, processing of the recordings, coding, analysis"],
        ["14 April 2025", "Paper sent to the journal"]],
        "Sessions took place on Mondays in school 1 and on Tuesdays in school 2.", widths=[32, 68])
    out["examples_minutes"] = {sid: np.mean([r["minutes"] for r in rows if r["student"] == sid]) for sid in ex}
    out["examples_first_all8"] = {sid: next((r["session"] for r in sorted(rows, key=lambda r: r["session"])
                                             if r["student"] == sid and r["pasted"] == 8), None) for sid in ex[1:]}
    return t, out


def main():
    problems, pre_set, post_set, session_set, students, rows, pre_m, post_m = make()
    for name, data in (("problems.csv", problems), ("students.csv", students), ("sessions.csv", rows)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]))
            w.writeheader()
            w.writerows(data)
    t, out = analyse(problems, pre_set, post_set, session_set, students, rows, pre_m, post_m)
    t2, out2 = extra(students, rows, problems, pre_set, post_set, session_set)
    t.update(t2)
    out.update(out2)
    for k in ("pretest", "posttest"):
        a = [int(r[5][:-1]) for r in t[k]["rows"]]
        b = [int(r[6][:-1]) for r in t[k]["rows"]]
        out["items_" + k] = {"alone_higher": sum(y > x for x, y in zip(a, b)), "assistant_higher": sum(x > y for x, y in zip(a, b)),
                             "equal": sum(x == y for x, y in zip(a, b))}
    save_tables(HERE, t)
    figures(students, rows, out, post_m)
    return t, out


if __name__ == "__main__":
    t, out = main()
    for name in ("baseline", "solved", "signal", "requests", "final", "tryfirst", "sensitivity", "quality", "topics", "bysession"):
        print(f"\n== {name}: {t[name]['caption']}")
        print(" | ".join(t[name]["header"]))
        for r in t[name]["rows"]:
            print(" | ".join(r))
        print("note:", t[name]["note"])
    for k, v in out.items():
        if k not in ("solvedA", "solvedB", "sigA", "sigB"):
            print(k, v)
    for name in ("blocks", "lab", "pilot"):
        print("\n== " + name)
        for r in t[name]["rows"]:
            print(" | ".join(r))
