"""Checks that the page and the data agree. The data itself is checked in github.com/abhinav-tarkar/india-payments-data.
Run: python validate.py   (Python 3 standard library only; exits 1 on any problem)"""
import csv, json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
rows = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8")))
upi, cards = rows("data.csv"), {r["month"]: float(r["spend_inr_lakh_cr"]) for r in rows("card_monthly.csv")}
page, problems = (HERE / "index.html").read_text(encoding="utf-8"), []

both = [r for r in upi if r["month"] in cards]
want = {"val": [float(r["upi_value_inr_lakh_cr"]) for r in both], "card": [cards[r["month"]] for r in both]}
for name, values in want.items():
    found = re.search(rf"\b{name}=(\[[^\]]+\])", page)
    if not found or json.loads(found[1]) != values:
        problems.append(f"index.html: the list '{name}' differs from the data")
ticket = lambda r: round(float(r["upi_value_inr_lakh_cr"]) * 1e12 / (float(r["upi_volume_bn"]) * 1e9))
ratios = [v / c for v, c in zip(want["val"], want["card"])]
for text in (f"{float(upi[-1]['upi_volume_bn']):.2f} billion", f"₹{ticket(upi[-1]):,}", f"₹{ticket(upi[0]):,}", f"{min(ratios):.1f} to {max(ratios):.1f} times"):
    if text not in page:
        problems.append(f"index.html: '{text}' is not on the page, so its text is out of date")

for p in problems:
    print("FAIL ", p)
print("Problems found." if problems else f"The page matches the data, up to {upi[-1]['month']}.")
sys.exit(bool(problems))
