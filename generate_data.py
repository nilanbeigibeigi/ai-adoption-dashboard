"""Synthetic AI-tool adoption data for a FICTIONAL company (Northpeak Retail Co.).
All names, people and numbers are made up. Safe to publish on GitHub."""
import random, csv, datetime as dt
random.seed(42)

START = dt.date(2026, 6, 1)   # Monday
WEEKS = 26                    # Jun 1 – Nov 29, 2026
HOURLY_COST = 45              # loaded cost of 1 staff hour (CAD)

DEPTS = {  # name: (headcount, adoption propensity)
    "Sales": (55, 0.55), "Marketing": (30, 0.80), "Finance": (25, 0.50),
    "HR": (15, 0.45), "Customer Support": (70, 0.70), "Operations": (60, 0.35),
    "IT": (25, 0.90), "Product": (40, 0.85)}
LOCS = ["Vancouver", "Burnaby", "Surrey", "Remote"]
LEVELS = [("Associate", .5), ("Specialist", .3), ("Manager", .15), ("Director", .05)]

TOOLS = {  # tool: (launch week, seat $/month, minutes saved per session, relevance by dept)
    "Chat Assistant":   (0, 25, 9,  {}),
    "Meeting Notes AI": (2, 12, 14, {"Sales": 1.4, "Product": 1.3, "Operations": .6}),
    "Doc Summarizer":   (6, 10, 11, {"Finance": 1.3, "HR": 1.3, "Customer Support": .8}),
    "Code Assistant":   (0, 19, 16, {"IT": 3.0, "Product": 1.5}),
    "Data Agent":       (12, 30, 22, {"Finance": 1.6, "Marketing": 1.2, "Operations": 1.1}),
}
CODE_ONLY = {"IT", "Product"}

employees, eid = [], 1000
for d, (n, prop) in DEPTS.items():
    for _ in range(n):
        lvl = random.choices([l for l, _ in LEVELS], [w for _, w in LEVELS])[0]
        employees.append(dict(employee_id=f"E{eid}", department=d, level=lvl,
                              location=random.choice(LOCS), propensity=min(.98, max(.05, random.gauss(prop, .15)))))
        eid += 1

licenses, usage = [], []
for e in employees:
    for tool, (launch, seat, mins, rel) in TOOLS.items():
        if tool == "Code Assistant" and e["department"] not in CODE_ONLY:
            continue
        # license assigned in rollout waves after launch
        wave = launch + random.choice([0, 0, 1, 2, 4])
        licenses.append(dict(employee_id=e["employee_id"], tool=tool,
                             assigned_week=(START + dt.timedelta(weeks=wave)).isoformat(),
                             seat_cost_month=seat))
        p_adopt = e["propensity"] * rel.get(e["department"], 1.0)
        if random.random() > min(.97, p_adopt):
            continue  # licensed but never really uses it (wasted seat)
        first = wave + random.randint(0, 3)
        base = random.uniform(2, 9) * rel.get(e["department"], 1.0)
        for w in range(first, WEEKS):
            ramp = min(1.0, 0.35 + 0.13 * (w - first))          # learning curve
            fatigue = 0.75 if random.random() < 0.12 else 1.0  # off weeks / vacation
            if random.random() < 0.08:                          # skipped week
                continue
            sessions = max(0, int(random.gauss(base * ramp * fatigue, 1.5)))
            if sessions == 0:
                continue
            prompts = sessions * random.randint(2, 6)
            saved = round(sessions * mins * random.uniform(.6, 1.3), 1)
            usage.append(dict(
                week_start=(START + dt.timedelta(weeks=w)).isoformat(),
                employee_id=e["employee_id"], department=e["department"], tool=tool,
                sessions=sessions, prompts=prompts,
                tokens_k=round(prompts * random.uniform(1.2, 4.5), 1),
                minutes_saved=saved,
                satisfaction=random.choices([2, 3, 4, 5], [.05, .2, .45, .3])[0]))

def write(name, rows):
    with open(f"/home/claude/ai-adoption/data/{name}.csv", "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys())); wr.writeheader(); wr.writerows(rows)

for e in employees: e.pop("propensity")
write("employees", employees)
write("licenses", licenses)
write("weekly_usage", usage)
write("tools", [dict(tool=t, launch_week=(START + dt.timedelta(weeks=v[0])).isoformat(),
                     seat_cost_month=v[1]) for t, v in TOOLS.items()])
print(len(employees), "employees |", len(licenses), "licenses |", len(usage), "usage rows")
