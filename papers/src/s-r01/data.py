"""Made-up data of the Shop Week Trial (s-r01). Every shop, job and number here is invented for the game Proof, Please!

src/make_papers.py runs this file. It writes jobs.csv, results.csv, tables.json and the figures next to it,
so that every table and figure in the paper comes from the same made-up data.
"""
import csv
import json
from math import sqrt
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
AGENTS = "ABCDEF"
TYPES = {"W": "Writing", "T": "Tables and numbers", "P": "Planning", "M": "Several files"}
SHOPS = {"B1": ("Bakery 1", 9), "B2": ("Bakery 2", 7), "B3": ("Bakery 3", 12), "K1": ("Bike shop 1", 5), "K2": ("Bike shop 2", 4),
         "P1": ("Print shop", 6), "O1": ("Book shop 1", 5), "O2": ("Book shop 2", 3), "F1": ("Florist", 4), "H1": ("Boat hire", 8),
         "T1": ("Tailor", 2), "D1": ("Pet shop", 4)}
JOBS = """
B1|W|Sign for the door: closed on Monday for repairs
B1|W|Reply to a customer who asks whether the rye bread contains nuts
B1|T|Price list for the spring cakes
B1|P|Weekly flour order from two suppliers
B1|P|Shift plan for six staff, with one person on holiday
B1|T|Cash book for the week
B1|T|Allergy table for 24 products
B1|M|Order form for a wedding cake, filled in from a phone note
B1|M|Menu card with photos for the cafe corner
B1|W|Advert text for the local paper
B1|P|Plan for the oven cleaning day
B1|T|Invoice for a cafe that buys bread every day
B1|T|List of products that sold out before noon, with the reason
B1|M|Letter to the landlord about the broken window, with photos and a repair quote
B1|M|Holiday opening times for the shop page and the window
B2|W|Reply to a complaint about a burnt loaf
B2|T|Price labels for the new rolls
B2|P|Plan for delivering bread to three schools
B2|P|Shift plan with two new trainees
B2|T|Stock count of packaging
B2|P|Order of butter and eggs for a holiday week
B2|T|Recipe card scaled from 20 to 140 pieces
B2|W|Card for the shop's tenth birthday party
B2|T|Monthly sales table from the till printouts
B2|M|Form for the food safety check, with temperature records
B2|P|Booking list for a baking course
B2|M|Photo post for the shop page about a new cake
B2|T|Cost of each cake from the ingredient prices
B2|W|Reminder to a customer who pays late
B2|P|Plan for the summer staff party
B3|W|Short text for the bread of the week
B3|P|Weekly order of flour and seeds
B3|T|Price list after the flour price rose
B3|P|Shift plan for the night bakers
B3|T|Table of waste per day
B3|W|Sign about the new card machine
B3|M|Catering offer for an office breakfast for 40 people
B3|T|Bank transfer list for suppliers
B3|P|Plan for a stall at the harbor market
B3|M|Updated product list for the delivery service
B3|W|Reply to a job applicant
B3|T|Hours sheet for the payroll office
B3|P|Repair booking for the dough mixer
B3|M|Spring festival orders from 60 handwritten slips
B3|M|Energy bills of two years compared, from 24 scanned bills
K1|W|Reply to a customer who asks when the repair will be done
K1|T|Price list for repairs
K1|P|Repair schedule for the week, 34 bikes
K1|P|Order of spare parts from three catalogues
K1|T|Stock list of tyres and tubes
K1|M|Advert for second-hand bikes with photos
K1|P|Rental bookings for a school trip
K1|T|Invoice for a repair with parts and hours
K1|M|Guarantee papers for a new e-bike, from the maker's form and the sales slip
K1|T|Monthly table of sales and repair hours
K1|W|Text for a flyer about a bike safety course
K1|P|Plan for the spring opening hours and staff
K1|M|Insurance claim for a stolen rental bike
K1|T|Table of used bikes bought and sold
K1|M|Return form for a faulty battery to the maker
K2|W|Sign: workshop closed this afternoon
K2|T|Repair price estimate from a photo note
K2|P|Workshop plan for two mechanics
K2|P|Order of parts for 12 waiting repairs
K2|T|Stock count of bells, lights and locks
K2|W|Reply to a bad review on the shop page
K2|T|Table of rental income per bike
K2|P|Plan for a bike check day at a school
K2|T|Price tags for 30 used bikes
K2|M|New page for the shop site with service prices
K2|P|Booking list for the repair course
K2|W|Letter to customers about a recall of a part
K2|T|Cash book for the week
K2|M|Tax form for the quarter, with receipts
K2|P|Shift plan for the summer
P1|T|Price offer for 500 wedding cards
P1|M|Check list for a customer's flyer before printing
P1|P|Print schedule for the week, 27 orders
P1|P|Paper order for the month
P1|W|Reply to a customer whose colours look wrong
P1|M|Layout of a club newsletter from a text file and 12 photos
P1|T|Invoice for a school that printed reports
P1|T|Table of ink use per machine
P1|P|Plan for the machine service visit
P1|W|Text for the shop window about fast printing
P1|M|Menu card for a cafe from a handwritten draft
P1|T|Monthly sales table by customer
P1|M|Poster for a concert, from a phone photo and a text
P1|P|Staff plan for a large print order before the city vote
P1|M|Delivery notes for 9 offices, with addresses from e-mails
O1|W|Short review text for the book table
O1|P|Order of school books for a class list
O1|T|Stock list for the travel books
O1|W|Reply to a customer who wants a book that is out of print
O1|P|Plan for a reading evening with a writer
O1|T|Price stickers after a publisher changed its prices
O1|T|Monthly sales table by subject
O1|M|Newsletter with eight new books and their covers
O1|T|Returns list to two publishers
O1|P|Shift plan for the Saturday staff
O1|T|Table of customer orders that are late
O1|M|Poster for the children's reading hour
O1|W|Letter to a school about a book order
O1|M|Inventory of the second-hand shelf from photos of the shelves
O1|P|Plan for the window display
O2|W|Reply about a damaged parcel
O2|P|Stock order for the next month
O2|T|Price list for gift wrapping and delivery
O2|P|Event plan for a poetry night
O2|T|Sales table for the last quarter
O2|W|Reading list for a book club
O2|M|Shop page update with opening times and events
O2|T|Table of books that did not sell in a year
O2|P|Shift plan with a student helper
O2|T|Invoice for a library
O2|W|Text for the shop's social page
O2|M|Tax receipts sorted for the accountant
O2|P|Order of book bags with the shop sign printed on them
O2|T|Cash book for the week
O2|P|Plan for moving the shelves
F1|W|Card texts for 14 bouquets
F1|P|Order of flowers from the market for the week
F1|T|Price list for wedding flowers
F1|P|Delivery route for 18 deliveries
F1|M|Offer for the flowers of a funeral
F1|T|Table of flowers thrown away
F1|P|Plan for the shop during a staff illness
F1|W|Reply to a customer who wants a refund
F1|T|Invoice for a hotel with weekly flowers
F1|M|Photo post of a new bouquet
F1|P|Plan for the orders before Mothers' Day
F1|T|Stock list of vases and ribbons
F1|T|Price signs for the outside display
F1|P|Booking list for a flower course
F1|M|Wedding order summary from e-mails and a sketch
H1|P|Booking plan for 40 boats on a busy weekend
H1|T|Price list for the new season
H1|W|Reply to a customer who asks about bad weather
H1|M|Safety sheet for renters, from the old sheet and the new harbor rules
H1|P|Repair plan for five boats
H1|T|Table of fuel use per boat
H1|P|Staff plan for the summer
H1|T|Invoice for a company outing
H1|W|Sign about life jackets
H1|M|Insurance form for a damaged boat
H1|T|Monthly bookings table
H1|P|Plan for a school group visit
H1|W|Text for the booking page
H1|T|Deposit list of renters
H1|M|Harbor permit renewal with five attachments
T1|W|Reply to a customer about a late suit
T1|T|Price list for repairs
T1|P|Work plan for 22 orders
T1|P|Order of cloth and thread
T1|M|Measurement sheet for a suit from a phone note and a sketch
T1|T|Invoice for a theatre with costumes
T1|W|Sign for the holiday break
T1|P|Plan for a wedding party with seven suits
T1|T|Table of hours per order
T1|M|Offer for school uniforms with a size table
T1|T|Customer card list updated
T1|P|Plan for a sewing course
T1|T|Monthly cash book
T1|M|Photo post of a finished dress
T1|M|Letter to a supplier about a wrong delivery, with the delivery note and photos
D1|W|Reply to a question about rabbit food
D1|P|Order of animal food for the month
D1|T|Price labels for 40 products
D1|P|Feeding plan for the shop's fish and birds
D1|T|Stock list of food that expires soon
D1|P|Plan for the vet visit day
D1|P|Shift plan with weekend cover
D1|T|Invoice for an animal shelter
D1|W|Sign about the new opening hours
D1|T|Table of sales per animal group
D1|M|Care sheet for new hamster owners, from notes
D1|P|Booking list for dog washing
D1|T|Returns list to a supplier
D1|M|Advert with photos of a new aquarium
D1|M|Animal health records for the city check
"""
ACCEPTED = {"B1-01": "ABC", "B1-02": "ABD", "K2-01": "AD", "H1-09": "A", "D1-09": "A", "T1-07": "A", "B3-01": "B", "F1-01": "C",
            "B2-08": "D", "H1-03": "E", "F1-13": "BC", "D1-03": "E"}
FIXED_MINUTES = {"B1-01": 6, "B1-02": 9, "K2-01": 5, "H1-09": 8, "D1-09": 6, "T1-07": 5, "B3-01": 12, "F1-01": 28, "B2-08": 14,
                 "H1-03": 11, "F1-13": 22, "D1-03": 26, "K2-14": 540}
TYPE_MINUTES = {"W": 558, "T": 2030, "P": 3224, "M": 3198}  # sum of worker minutes per job type
WORKER_REJECTED = ["K2-14", "B3-14", "P1-06", "H1-15", "O2-12", "B2-10", "F1-15", "H1-01", "P1-03"]
# failed attempts per job type: incomplete, misread, broken file, made up facts, stopped
FAILURES = {"W": (40, 88, 10, 28, 5), "T": (150, 105, 70, 12, 8), "P": (140, 112, 45, 6, 9), "M": (105, 45, 77, 2, 5)}
REASONS = ("incomplete", "misread", "broken file", "made up facts", "stopped")
AGENT_MINUTES = dict(zip(AGENTS, (21, 17, 26, 12, 31, 9)))  # median minutes an agent worked on a job
AGENT_COST = dict(zip(AGENTS, (2.40, 1.10, 3.80, 0.70, 4.90, 0.30)))  # median cost per job in crowns
SECOND_SAMPLE_FIXED = ["B1-01", "K2-01", "F1-13", "B3-01", "H1-03"]
SECOND_FLIPS = {("K2-01", "D"): False, ("F1-13", "C"): False, ("H1-03", "E"): False, ("B3-01", "A"): True, ("F1-13", "A"): True, ("B1-01", "E"): True}
WAGE = 18.0  # crowns per hour for a shop worker


def wilson(k, n, z=1.96):
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * k / n, 100 * max(0.0, c - h), 100 * min(1.0, c + h)


def pct(k, n):
    m, lo, hi = wilson(k, n)
    return f"{m:.1f} ({lo:.1f} to {hi:.1f})"


def spread(rng, n, total, sigma):
    """n whole minutes, at least 3 each, that add up to total."""
    x = rng.lognormal(0, sigma, n)
    x = np.maximum(3, np.round(x / x.sum() * total)).astype(int)
    x[np.argmax(x)] += total - x.sum()
    return [int(v) for v in x]


def make():
    rng = np.random.default_rng(2024)
    jobs, count = [], {}
    for line in JOBS.strip().splitlines():
        shop, kind, title = line.split("|")
        count[shop] = count.get(shop, 0) + 1
        jobs.append({"job": f"{shop}-{count[shop]:02d}", "shop": shop, "type": kind, "title": title})
    assert len(jobs) == 180 and all(n == 15 for n in count.values())
    assert {k: sum(j["type"] == k for j in jobs) for k in TYPES} == {"W": 31, "T": 58, "P": 52, "M": 39}
    for kind, total in TYPE_MINUTES.items():
        free = [j for j in jobs if j["type"] == kind and j["job"] not in FIXED_MINUTES]
        rest = total - sum(FIXED_MINUTES[j["job"]] for j in jobs if j["type"] == kind and j["job"] in FIXED_MINUTES)
        for j, m in zip(free, spread(rng, len(free), rest, {"W": 0.5, "T": 0.6, "P": 0.6, "M": 0.5}[kind])):
            j["minutes"] = m
    for j in jobs:
        j["minutes"] = FIXED_MINUTES.get(j["job"], j.get("minutes"))
        j["worker_accepted"] = j["job"] not in WORKER_REJECTED
        j["accepted_by"] = ACCEPTED.get(j["job"], "")
    assert all(j["minutes"] <= 30 for j in jobs if j["accepted_by"]) and max(j["minutes"] for j in jobs) == 540

    results = []
    for kind, counts in FAILURES.items():
        failed = [(j, a) for j in jobs if j["type"] == kind for a in AGENTS if a not in j["accepted_by"]]
        reasons = [r for r, n in zip(REASONS, counts) for _ in range(n)]
        assert len(failed) == len(reasons), kind
        for (j, a), r in zip(failed, rng.permutation(reasons)):
            results.append({"job": j["job"], "agent": a, "accepted": False, "reason": str(r)})
        results += [{"job": j["job"], "agent": a, "accepted": True, "reason": ""} for j in jobs if j["type"] == kind for a in j["accepted_by"]]
    for r in results:
        stopped = r["reason"] == "stopped"
        r["agent_minutes"] = 1440 if stopped and rng.random() < 0.6 else int(max(1, round(AGENT_MINUTES[r["agent"]] * rng.lognormal(0, 0.7))))
        r["cost"] = round(AGENT_COST[r["agent"]] * float(rng.lognormal(0, 0.5)), 2)
    results.sort(key=lambda r: (r["job"], r["agent"]))
    assert len(results) == 1080

    no_accept = [j["job"] for j in jobs if not j["accepted_by"]]
    sample = SECOND_SAMPLE_FIXED + sorted(rng.choice(no_accept, 31, replace=False).tolist())
    for r in results:
        if r["job"] in sample:
            r["second"] = SECOND_FLIPS.get((r["job"], r["agent"]), r["accepted"])
        else:
            r["second"] = ""
    for j in jobs:
        j["second_judge"] = j["job"] in sample
    return jobs, results


def tables(jobs, results):
    t = {}
    by = {j["job"]: j for j in jobs}
    rows = []
    for code, (name, staff) in SHOPS.items():
        mine = [j for j in jobs if j["shop"] == code]
        rows.append([name, str(staff), *[str(sum(j["type"] == k for j in mine)) for k in TYPES], f"{np.mean([j['minutes'] for j in mine]):.0f}"])
    rows.append(["All twelve shops", str(sum(s for _, s in SHOPS.values())), *[str(sum(j["type"] == k for j in jobs)) for k in TYPES],
                 f"{np.mean([j['minutes'] for j in jobs]):.0f}"])
    t["shops"] = {"caption": "The twelve shops and their 180 desk jobs.",
                  "header": ["Shop", "Staff", "Writing", "Tables", "Planning", "Several files", "Mean minutes"],
                  "rows": rows, "note": "Staff: people who worked in the shop in the trial week. Mean minutes: the time the shop worker needed for a job, from the job diary."}

    rows = [["Shop worker (reference)", f"{sum(j['worker_accepted'] for j in jobs)} of 180", pct(sum(j["worker_accepted"] for j in jobs), 180)]]
    for a in AGENTS:
        k = sum(r["accepted"] for r in results if r["agent"] == a)
        rows.append([f"Agent {a}", f"{k} of 180", pct(k, 180)])
    anyk = sum(1 for j in jobs if j["accepted_by"])
    rows.append(["Any of the six agents", f"{anyk} of 180", pct(anyk, 180)])
    t["agents"] = {"caption": "Jobs that the shop owner would use without fixing, by who made the result.",
                   "header": ["Result made by", "Accepted", "Per cent (95% interval)"], "rows": rows,
                   "note": "The owners judged all seven results of a job side by side without knowing who had made them. Intervals: Wilson score method."}

    rows = []
    for k, name in TYPES.items():
        mine = [j for j in jobs if j["type"] == k]
        cells = [str(sum(a in j["accepted_by"] for j in mine)) for a in AGENTS]
        anyk = sum(1 for j in mine if j["accepted_by"])
        rows.append([name, str(len(mine)), *cells, f"{anyk} ({100 * anyk / len(mine):.1f}%)"])
    rows.append(["All jobs", "180", *[str(sum(r["accepted"] for r in results if r["agent"] == a)) for a in AGENTS],
                 f"{sum(1 for j in jobs if j['accepted_by'])} ({100 * sum(1 for j in jobs if j['accepted_by']) / 180:.1f}%)"])
    t["types"] = {"caption": "Accepted results by job type and agent.", "header": ["Job type", "Jobs", *AGENTS, "Any agent"], "rows": rows,
                  "note": "Cells give the number of jobs of that type for which the agent's result was accepted."}

    rows = []
    for k, name in TYPES.items():
        failed = [r for r in results if not r["accepted"] and by[r["job"]]["type"] == k]
        c = [sum(r["reason"] == x for r in failed) for x in REASONS]
        rows.append([name, str(len(failed)), *[f"{n} ({100 * n / len(failed):.0f}%)" for n in (c[0], c[1], c[2], c[3] + c[4])]])
    failed = [r for r in results if not r["accepted"]]
    c = [sum(r["reason"] == x for r in failed) for x in REASONS]
    rows.append(["All types", str(len(failed)), *[f"{n} ({100 * n / len(failed):.1f}%)" for n in (c[0], c[1], c[2], c[3] + c[4])]])
    t["failures"] = {"caption": "Why results were not accepted: the main reason, by job type.",
                     "header": ["Job type", "Results not accepted", "Not complete", "Misread the request", "File broken", "Other"], "rows": rows,
                     "note": f"Other: the agent made up facts that the shop had not given ({c[3]}) or the run ended without a result ({c[4]})."}

    rows = []
    for a in AGENTS:
        mine = [r for r in results if r["agent"] == a]
        k = sum(r["accepted"] for r in mine)
        cost = sum(r["cost"] for r in mine)
        stop = sum(r["reason"] == "stopped" for r in mine)
        rows.append([f"Agent {a}", f"{np.median([r['agent_minutes'] for r in mine]):.0f}", f"{np.median([r['cost'] for r in mine]):.2f}",
                     f"{cost:.0f}", f"{cost / k:.0f}" if k else "no job accepted", str(stop)])
    worker = sum(j["minutes"] for j in jobs) / 60 * WAGE
    rows.append(["Shop workers", f"{np.median([j['minutes'] for j in jobs]):.0f}", f"{np.median([j['minutes'] for j in jobs]) / 60 * WAGE:.2f}",
                 f"{worker:.0f}", f"{worker / sum(j['worker_accepted'] for j in jobs):.0f}", "0"])
    t["cost"] = {"caption": "Working time and cost of the agents and the shop workers.",
                 "header": ["Who", "Median minutes per job", "Median cost per job (crowns)", "Cost of all 180 jobs", "Cost per accepted job", "Runs ended without result"],
                 "rows": rows, "note": f"Agent cost: what the maker charged for the run; for the two open systems (D and F), the rent of the computers that ran them. Worker cost: the worker's minutes at {WAGE:.0f} crowns per hour, the mean wage in the twelve shops."}

    second = [r for r in results if r["second"] != ""]
    a = sum(r["accepted"] and r["second"] for r in second)
    b = sum(r["accepted"] and not r["second"] for r in second)
    c = sum(not r["accepted"] and r["second"] for r in second)
    d = sum(not r["accepted"] and not r["second"] for r in second)
    n = a + b + c + d
    po, p1, p2 = (a + d) / n, (a + b) / n, (a + c) / n
    pe = p1 * p2 + (1 - p1) * (1 - p2)
    t["judges"] = {"caption": "Owner and second judge on the same agent results.",
                   "header": ["", "Second judge: accept", "Second judge: not accept", "Total"],
                   "rows": [["Owner: accept", str(a), str(b), str(a + b)], ["Owner: not accept", str(c), str(d), str(c + d)],
                            ["Total", str(a + c), str(b + d), str(n)]],
                   "note": f"Agreement {a + d} of {n} ({100 * po:.1f}%); Cohen's kappa {(po - pe) / (1 - pe):.2f}. The sample is {n // 6} jobs with all six agent results each."}

    t["jobs"] = {"caption": "All 180 jobs of the trial.", "header": ["Job", "Shop", "What the shop asked for", "Type", "Minutes", "Worker", "Agents accepted"],
                 "rows": [[j["job"], SHOPS[j["shop"]][0], j["title"], j["type"], str(j["minutes"]), "yes" if j["worker_accepted"] else "no",
                           j["accepted_by"] or "none"] for j in jobs],
                 "note": "Type: W writing, T tables and numbers, P planning, M several files. Minutes: the shop worker's time. Worker: whether the owner accepted the worker's own result.",
                 "small": True, "widths": [13, 22, 75, 9, 14, 13, 18]}
    return t


def figures(jobs, results):
    plt.rcParams.update({"font.family": "serif", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
    dark, accent = "#333333", "#1f4e79"

    names = ["Shop worker", *[f"Agent {a}" for a in AGENTS]]
    ks = [sum(j["worker_accepted"] for j in jobs), *[sum(r["accepted"] for r in results if r["agent"] == a) for a in AGENTS]]
    fig, ax = plt.subplots(figsize=(6.2, 2.8))
    for i, k in enumerate(ks):
        m, lo, hi = wilson(k, 180)
        ax.plot([lo, hi], [i, i], color=dark, lw=1.2)
        ax.plot(m, i, "o", color=accent if i else dark, ms=6)
        ax.text(hi + 1.5, i, f"{m:.1f}%", va="center", fontsize=8)
    ax.set_yticks(range(len(names)), names)
    ax.invert_yaxis()
    ax.set_xlim(0, 105)
    ax.set_xlabel("Jobs accepted by the shop owner (per cent, with 95% interval)")
    fig.tight_layout()
    fig.savefig(HERE / "fig1.png", dpi=200)
    plt.close(fig)

    bins = [(0, 15, "up to 15"), (16, 30, "16 to 30"), (31, 60, "31 to 60"), (61, 120, "61 to 120"), (121, 10_000, "more than 120")]
    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    for i, (lo, hi, label) in enumerate(bins):
        mine = [j for j in jobs if lo <= j["minutes"] <= hi]
        k = sum(1 for j in mine if j["accepted_by"])
        ax.bar(i, 100 * k / len(mine), color=accent, width=0.6)
        ax.text(i, 100 * k / len(mine) + 1, f"{k} of {len(mine)}", ha="center", fontsize=8)
    ax.set_xticks(range(len(bins)), [b[2] for b in bins])
    ax.set_xlabel("Minutes the shop worker needed for the job")
    ax.set_ylabel("Jobs done by at least\none agent (per cent)")
    ax.set_ylim(0, 30)
    fig.tight_layout()
    fig.savefig(HERE / "fig2.png", dpi=200)
    plt.close(fig)

    by = {j["job"]: j for j in jobs}
    labels = ["Not complete", "Misread the request", "File broken", "Other"]
    shades = ["#1f4e79", "#5b84b1", "#a9c1dc", "#d9d9d9"]
    fig, ax = plt.subplots(figsize=(6.2, 2.4))
    for i, (k, name) in enumerate(TYPES.items()):
        failed = [r for r in results if not r["accepted"] and by[r["job"]]["type"] == k]
        c = [sum(r["reason"] == x for r in failed) for x in REASONS]
        parts, left = [c[0], c[1], c[2], c[3] + c[4]], 0
        for p, shade, lab in zip(parts, shades, labels):
            share = 100 * p / len(failed)
            ax.barh(i, share, left=left, color=shade, label=lab if i == 0 else None, height=0.6)
            if share >= 8:
                ax.text(left + share / 2, i, f"{share:.0f}%", ha="center", va="center", fontsize=7.5, color="white" if shade in shades[:2] else dark)
            left += share
    ax.set_yticks(range(len(TYPES)), list(TYPES.values()))
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of results that were not accepted (per cent)")
    ax.legend(ncol=4, fontsize=7.5, loc="upper center", bbox_to_anchor=(0.45, -0.32), frameon=False)
    fig.tight_layout()
    fig.savefig(HERE / "fig3.png", dpi=200)
    plt.close(fig)


def extend(jobs, results):
    """Fields added for the long version of the paper. They use their own random numbers, so the earlier numbers stay the same."""
    rng = np.random.default_rng(2025)
    req = dict((line.split("|")[0], line.split("|")[1:]) for line in (HERE / "requests.txt").read_text(encoding="utf-8").strip().splitlines())
    assert set(req) == {j["job"] for j in jobs}
    by = {}
    for j in jobs:
        j["request"], j["files"] = req[j["job"]]
        items = j["files"].split("; ")
        j["n_files"] = len(items)
        j["untidy"] = any("handwriting" in f or "(scan)" in f for f in items)
        by[j["job"]] = j
    assert all(j["n_files"] >= 3 for j in jobs if j["type"] == "M")
    assert all(j["n_files"] <= 2 and not j["untidy"] for j in jobs if j["accepted_by"])
    rate = {"W": 0.35, "T": 0.15, "P": 0.08, "M": 0.04}
    steps = dict(zip(AGENTS, (38, 30, 55, 22, 70, 15)))
    for r in results:
        r["worth_fixing"] = (not r["accepted"]) and r["reason"] != "stopped" and bool(rng.random() < rate[by[r["job"]]["type"]])
        factor = 0.6 if r["accepted"] else 4.0 if r["agent_minutes"] == 1440 else 1.0
        r["steps"] = int(max(3, round(steps[r["agent"]] * factor * rng.lognormal(0, 0.6))))


CODES = {"incomplete": "N", "misread": "R", "broken file": "B", "made up facts": "X", "stopped": "S"}
FILE_GROUPS = [("1 file", 1, 1), ("2 files", 2, 2), ("3 files", 3, 3), ("4 or more files", 4, 99)]


def more_tables(jobs, results):
    t, by = {}, {j["job"]: j for j in jobs}
    rows = []
    for code, (name, _) in SHOPS.items():
        mine = [j for j in jobs if j["shop"] == code]
        res = [r for r in results if by[r["job"]]["shop"] == code]
        failed = [r for r in res if not r["accepted"]]
        rows.append([name, "15", str(sum(1 for j in mine if j["accepted_by"])), str(sum(r["accepted"] for r in res)),
                     str(sum(j["worker_accepted"] for j in mine)), f"{sum(r['worth_fixing'] for r in failed)} of {len(failed)}"])
    failed = [r for r in results if not r["accepted"]]
    rows.append(["All twelve shops", "180", str(sum(1 for j in jobs if j["accepted_by"])), str(sum(r["accepted"] for r in results)),
                 str(sum(j["worker_accepted"] for j in jobs)), f"{sum(r['worth_fixing'] for r in failed)} of {len(failed)}"])
    t["byshop"] = {"caption": "Results by shop.", "header": ["Shop", "Jobs", "Jobs done by an agent", "Agent results accepted (of 90)",
                                                              "Worker results accepted", "Failed agent results worth fixing"],
                   "rows": rows, "note": "Worth fixing: the owner said that fixing the result would take less time than doing the job anew (Section 2.5)."}

    rows = []
    groups = [(label, [j for j in jobs if lo <= j["n_files"] <= hi]) for label, lo, hi in FILE_GROUPS]
    groups += [("With handwriting or a scan", [j for j in jobs if j["untidy"]]), ("Without handwriting or a scan", [j for j in jobs if not j["untidy"]])]
    for label, mine in groups:
        ids = {j["job"] for j in mine}
        f = [r for r in results if r["job"] in ids and not r["accepted"]]
        broken = sum(r["reason"] == "broken file" for r in f)
        rows.append([label, str(len(mine)), f"{sum(1 for j in mine if j['accepted_by'])} ({100 * sum(1 for j in mine if j['accepted_by']) / len(mine):.1f}%)",
                     str(len(f)), f"{broken} ({100 * broken / len(f):.0f}%)"])
    t["files"] = {"caption": "Results by the files that came with the job.", "header": ["Files in the folder", "Jobs", "Done by an agent",
                                                                                          "Agent results not accepted", "Of these, file broken"],
                  "rows": rows, "note": "Handwriting or a scan: at least one file was a photo of handwriting or a scanned paper."}

    rows = []
    for a in AGENTS:
        mine = [r for r in results if r["agent"] == a]
        acc, rej = [r for r in mine if r["accepted"]], [r for r in mine if not r["accepted"]]
        med = lambda rs, k: f"{np.median([r[k] for r in rs]):.0f}" if rs else "none accepted"
        rows.append([f"Agent {a}", med(acc, "steps"), med(rej, "steps"), med(acc, "agent_minutes"), med(rej, "agent_minutes"), str(max(r["steps"] for r in mine))])
    t["steps"] = {"caption": "Steps and minutes per run, for accepted and other results.", "header": ["Agent", "Median steps, accepted", "Median steps, not accepted",
                  "Median minutes, accepted", "Median minutes, not accepted", "Most steps in one run"], "rows": rows,
                  "note": "A step is one action of the agent in the run log: opening a file, typing, a click, a search or saving."}

    rows = []
    for k, name in TYPES.items():
        f = [r for r in results if not r["accepted"] and by[r["job"]]["type"] == k and r["reason"] != "stopped"]
        n = sum(r["worth_fixing"] for r in f)
        rows.append([name, str(len(f)), f"{n} ({100 * n / len(f):.1f}%)"])
    for reason in REASONS[:4]:
        f = [r for r in results if r["reason"] == reason]
        n = sum(r["worth_fixing"] for r in f)
        rows.append([f"Reason: {reason}", str(len(f)), f"{n} ({100 * n / len(f):.1f}%)"])
    f = [r for r in results if not r["accepted"] and r["reason"] != "stopped"]
    rows.append(["All results with a file", str(len(f)), f"{sum(r['worth_fixing'] for r in f)} ({100 * sum(r['worth_fixing'] for r in f) / len(f):.1f}%)"])
    t["fixing"] = {"caption": "Results that were not accepted but that the owner judged worth fixing.", "header": ["Group", "Results not accepted", "Worth fixing"],
                   "rows": rows, "note": "Runs that ended without a result are left out, because there was nothing to fix."}

    sample = sorted({r["job"] for r in results if r["second"] != ""})
    keep = [j["job"] for j in jobs if j["worker_accepted"]]
    rows = []
    for a in AGENTS:
        mine = {r["job"]: r for r in results if r["agent"] == a}
        main_k = sum(r["accepted"] for r in mine.values())
        second_k = sum(mine[j]["second"] is True for j in sample)
        keep_k = sum(mine[j]["accepted"] for j in keep)
        fix_k = sum(r["accepted"] or r["worth_fixing"] for r in mine.values())
        rows.append([f"Agent {a}", f"{main_k} of 180 ({100 * main_k / 180:.1f}%)", f"{second_k} of {len(sample)} ({100 * second_k / len(sample):.1f}%)",
                     f"{keep_k} of {len(keep)} ({100 * keep_k / len(keep):.1f}%)", f"{fix_k} of 180 ({100 * fix_k / 180:.1f}%)"])
    t["robust"] = {"caption": "The main measure under other choices.", "header": ["Agent", "Main measure", "Second judges only (sample)",
                   "Without jobs where the worker failed", "Accepted or worth fixing"], "rows": rows,
                   "note": "Second judges only: the 36 sample jobs judged by a guild member instead of the owner. Without jobs where the worker failed: the 9 jobs whose worker result the owner did not accept are left out."}

    for code, (name, _) in SHOPS.items():
        rows = []
        for j in [j for j in jobs if j["shop"] == code]:
            cells = []
            for a in AGENTS:
                r = next(r for r in results if r["job"] == j["job"] and r["agent"] == a)
                cells.append("yes" if r["accepted"] else CODES[r["reason"]] + ("*" if r["worth_fixing"] else ""))
            rows.append([j["job"], j["title"], j["type"], "yes" if j["worker_accepted"] else "no", *cells])
        t[f"shop_{code}"] = {"caption": f"{name}: every result.", "header": ["Job", "What the shop asked for", "Type", "Worker", *AGENTS], "rows": rows,
                             "note": "yes: accepted. N: not complete. R: misread the request. B: file broken. X: made-up facts. S: ended without a result. *: worth fixing.",
                             "small": True, "widths": [11, 60, 8, 11, 8, 8, 8, 8, 8, 8]}
    for a in AGENTS:
        mine = [r for r in results if r["agent"] == a]
        rows = []
        for reason in REASONS:
            cells = [sum(r["reason"] == reason and by[r["job"]]["type"] == k for r in mine) for k in TYPES]
            rows.append([{"incomplete": "Not complete", "misread": "Misread the request", "broken file": "File broken", "made up facts": "Made-up facts",
                          "stopped": "Ended without a result"}[reason], *map(str, cells), str(sum(cells))])
        acc = [sum(r["accepted"] and by[r["job"]]["type"] == k for r in mine) for k in TYPES]
        rows.append(["Accepted", *map(str, acc), str(sum(acc))])
        rows.append(["Worth fixing (of not accepted)", *[str(sum(r["worth_fixing"] and by[r["job"]]["type"] == k for r in mine)) for k in TYPES],
                     str(sum(r["worth_fixing"] for r in mine))])
        t[f"agent_{a}"] = {"caption": f"Agent {a}: results by job type.", "header": ["Result", "Writing", "Tables", "Planning", "Several files", "All"],
                           "rows": rows, "note": ""}
    rows = []
    for k, name in TYPES.items():
        n = sum(j["type"] == k for j in jobs)
        for a in AGENTS:
            kk = sum(r["accepted"] for r in results if r["agent"] == a and by[r["job"]]["type"] == k)
            rows.append([name if a == "A" else "", f"Agent {a}", f"{kk} of {n}", pct(kk, n)])
    t["typeagent"] = {"caption": "Accepted results by job type and agent, with 95% intervals.", "header": ["Job type", "Agent", "Accepted", "Per cent (95% interval)"],
                      "rows": rows, "note": "Intervals: Wilson score method. With so few accepted results, the intervals are wide."}

    def matrix(name, labels, m, caption, who):
        n = sum(map(sum, m))
        po = sum(m[i][i] for i in range(len(m))) / n
        pe = sum(sum(m[i]) * sum(r[i] for r in m) for i in range(len(m))) / n / n
        rows = [[labels[i], *map(str, m[i]), str(sum(m[i]))] for i in range(len(m))]
        rows.append(["Total", *[str(sum(r[i] for r in m)) for i in range(len(m))], str(n)])
        t[name] = {"caption": caption, "header": [f"{who[0]} (rows), {who[1]} (columns)", *labels, "Total"], "rows": rows,
                   "note": f"Agreement {sum(m[i][i] for i in range(len(m)))} of {n} ({100 * po:.1f}%); Cohen's kappa {(po - pe) / (1 - pe):.2f}."}
    matrix("sort_types", ["W", "T", "P", "M"], [[29, 1, 0, 1], [1, 53, 3, 2], [0, 2, 47, 2], [0, 1, 3, 35]],
           "Job types given by the two sorters before they discussed their differences.", ("LF", "IC"))
    matrix("sort_reasons", ["N", "R", "B", "X", "S"], [[392, 37, 9, 6, 0], [31, 311, 6, 5, 0], [6, 4, 183, 0, 0], [2, 3, 0, 38, 0], [0, 0, 2, 0, 27]],
           "Reasons for failure coded by the two sorters before they settled their differences.", ("AT", "JM"))

    rows = []
    for j in jobs:
        cells = []
        for a in AGENTS:
            r = next(r for r in results if r["job"] == j["job"] and r["agent"] == a)
            m = "24 h" if r["agent_minutes"] == 1440 else str(r["agent_minutes"])
            cells.append(f"{m} / {r['steps']}{' +' if r['accepted'] else ''}")
        rows.append([j["job"], str(j["minutes"]), *cells])
    t["runs"] = {"caption": "Minutes and steps of every run.", "header": ["Job", "Worker minutes", *[f"Agent {a}" for a in AGENTS]], "rows": rows,
                 "note": "Each cell: minutes the agent ran / steps in the run log. +: accepted. 24 h: stopped after 24 hours.",
                 "small": True, "widths": [9, 10, 13, 13, 13, 13, 13, 13]}
    rows = []
    for label, lo, hi in (("up to 15", 0, 15), ("16 to 30", 16, 30), ("31 to 60", 31, 60), ("61 to 120", 61, 120), ("more than 120", 121, 10_000)):
        mine = [j for j in jobs if lo <= j["minutes"] <= hi]
        rows.append([label, str(len(mine)), *[str(sum(a in j["accepted_by"] for j in mine)) for a in AGENTS], str(sum(1 for j in mine if j["accepted_by"]))])
    t["timeagent"] = {"caption": "Accepted results by the worker's time and agent.", "header": ["Worker's minutes", "Jobs", *AGENTS, "Any agent"], "rows": rows,
                      "note": "Cells give the number of jobs in the group for which the agent's result was accepted."}
    kinds = {}
    for j in jobs:
        for f in j["files"].split("; "):
            k = f[f.rfind("(") + 1:-1]
            k = "photo" if k.startswith("photo of the") else k
            kinds.setdefault(k, set()).add(j["job"])
    rows = []
    for k, ids in sorted(kinds.items(), key=lambda x: -len(x[1])):
        f = [r for r in results if r["job"] in ids and not r["accepted"]]
        broken = sum(r["reason"] == "broken file" for r in f)
        rows.append([k, str(len(ids)), str(sum(1 for i in ids if by[i]["accepted_by"])), str(len(f)), f"{broken} ({100 * broken / len(f):.0f}%)"])
    t["filekinds"] = {"caption": "Results by the kind of file in the folder.", "header": ["Kind of file", "Jobs with this kind", "Done by an agent",
                      "Agent results not accepted", "Of these, file broken"], "rows": rows,
                      "note": "A job with files of several kinds appears in several rows."}
    t["requests"] = {"caption": "Every request in the words that the worker received, and the files in the folder.",
                     "header": ["Job", "Request", "Files in the folder"], "rows": [[j["job"], j["request"], j["files"]] for j in jobs],
                     "note": "Requests that were spoken are written as the worker remembered them and as the person who gave them confirmed.",
                     "small": True, "widths": [10, 50, 48]}
    return t


def more_figures(jobs, results):
    by = {j["job"]: j for j in jobs}
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(6.4, 2.6))
    for i, (label, lo, hi) in enumerate(FILE_GROUPS):
        mine = [j for j in jobs if lo <= j["n_files"] <= hi]
        f = [r for r in results if lo <= by[r["job"]]["n_files"] <= hi and not r["accepted"]]
        done = 100 * sum(1 for j in mine if j["accepted_by"]) / len(mine)
        broken = 100 * sum(r["reason"] == "broken file" for r in f) / len(f)
        ax1.bar(i, done, color="#1f4e79", width=0.6)
        ax1.text(i, done + 0.8, f"{done:.0f}%", ha="center", fontsize=7.5)
        ax2.bar(i, broken, color="#5b84b1", width=0.6)
        ax2.text(i, broken + 0.8, f"{broken:.0f}%", ha="center", fontsize=7.5)
    for ax, title in ((ax1, "Jobs done by an agent"), (ax2, "Failed results with a broken file")):
        ax.set_xticks(range(len(FILE_GROUPS)), ["1", "2", "3", "4+"])
        ax.set_xlabel("Files in the folder")
        ax.set_title(title, fontsize=9)
        ax.set_ylabel("Per cent")
    fig.tight_layout()
    fig.savefig(HERE / "fig4.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.2, 3.4))
    rej = [r for r in results if not r["accepted"]]
    acc = [r for r in results if r["accepted"]]
    ax.scatter([by[r["job"]]["minutes"] for r in rej], [r["agent_minutes"] for r in rej], s=6, color="#a9a9a9", alpha=0.5, label="not accepted", lw=0)
    ax.scatter([by[r["job"]]["minutes"] for r in acc], [r["agent_minutes"] for r in acc], s=22, color="#1f4e79", label="accepted", lw=0)
    ax.plot([3, 600], [3, 600], color="#333333", lw=0.7, ls="--")
    ax.text(420, 300, "same time", fontsize=7, rotation=38, color="#333333")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlabel("Minutes the shop worker needed")
    ax.set_ylabel("Minutes the agent ran")
    ax.legend(fontsize=7.5, frameon=False, loc="upper left")
    fig.tight_layout()
    fig.savefig(HERE / "fig5.png", dpi=200)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(6.2, 2.6))
    data = [[j["minutes"] for j in jobs if j["type"] == k] for k in TYPES]
    ax.boxplot(data, vert=False, widths=0.5, showfliers=False, medianprops={"color": "#1f4e79"})
    rng = np.random.default_rng(7)
    for i, d in enumerate(data, 1):
        ax.scatter(d, i + rng.uniform(-0.15, 0.15, len(d)), s=7, color="#333333", alpha=0.6, lw=0)
    ax.set_yticks(range(1, 5), list(TYPES.values()))
    ax.invert_yaxis()
    ax.set_xscale("log")
    ax.set_xlabel("Minutes the shop worker needed (log scale)")
    fig.tight_layout()
    fig.savefig(HERE / "fig6.png", dpi=200)
    plt.close(fig)


def main():
    jobs, results = make()
    extend(jobs, results)
    for name, rows in (("jobs.csv", jobs), ("results.csv", results)):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
    t = tables(jobs, results)
    t.update(more_tables(jobs, results))
    (HERE / "tables.json").write_text(json.dumps(t, indent=1), encoding="utf-8", newline="\n")
    figures(jobs, results)
    more_figures(jobs, results)
    return jobs, results


if __name__ == "__main__":
    jobs, results = main()
    t = json.loads((HERE / "tables.json").read_text(encoding="utf-8"))
    for name in ("shops", "agents", "types", "failures", "cost", "judges", "byshop", "files", "steps", "fixing", "robust"):
        print(f"\n== {name}: {t[name]['caption']}")
        print(" | ".join(t[name]["header"]))
        for row in t[name]["rows"]:
            print(" | ".join(row))
        print("note:", t[name]["note"])
    m = sorted(j["minutes"] for j in jobs)
    print("\nworker minutes: median", np.median(m), "mean", round(np.mean(m), 2), "min", m[0], "max", m[-1], "sum", sum(m))
    for k in TYPES:
        mm = [j["minutes"] for j in jobs if j["type"] == k]
        print(k, "mean", round(np.mean(mm), 1), "median", np.median(mm), "max", max(mm))
    for lo, hi in ((0, 15), (16, 30), (31, 60), (61, 120), (121, 10_000)):
        mine = [j for j in jobs if lo <= j["minutes"] <= hi]
        print(f"bin {lo}-{hi}: {len(mine)} jobs, {sum(1 for j in mine if j['accepted_by'])} done by an agent")
    print("over 120 min:", [(j["job"], j["minutes"]) for j in jobs if j["minutes"] > 120])
    print("worker rejected:", [(j["job"], j["type"], j["minutes"]) for j in jobs if not j["worker_accepted"]])
    print("stopped at 24 h:", sum(r["agent_minutes"] == 1440 for r in results), "| stopped total:", sum(r["reason"] == "stopped" for r in results))
