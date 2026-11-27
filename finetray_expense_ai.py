"""
Finetray - Small Expense AI
Tasks:
1) Categorize expense SMS/text using simple merchant/keyword rules.
2) Detect recurring subscriptions from transaction history and predict next payment date.
3) Generate 3 basic smart insights from dummy transactions.

Run:
    python finetray_expense_ai.py
Optional:
    pip install pandas
The script uses only Python's standard library.
"""

from datetime import date, timedelta
from collections import defaultdict
import re
import calendar

# ----------------------------- Dummy data -----------------------------
# 25 sample transactions. Dates are intentionally spread across months.
TRANSACTIONS = [
    {"date": "2026-09-01", "text": "Rent Rs.12000 paid", "amount": 12000},
    {"date": "2026-09-03", "text": "Rs.320 debited for Swiggy", "amount": 320},
    {"date": "2026-09-05", "text": "Netflix Rs.649 deducted", "amount": 649},
    {"date": "2026-09-07", "text": "Rs.180 paid for Uber", "amount": 180},
    {"date": "2026-09-09", "text": "Airtel bill Rs.799 paid", "amount": 799},
    {"date": "2026-09-12", "text": "Spotify Premium Rs.119", "amount": 119},
    {"date": "2026-09-15", "text": "Rs.850 shopping at Amazon", "amount": 850},
    {"date": "2026-09-18", "text": "Gym membership Rs.1200", "amount": 1200},
    {"date": "2026-09-21", "text": "Rs.450 debited for Swiggy", "amount": 450},
    {"date": "2026-09-25", "text": "Electricity bill Rs.1450", "amount": 1450},
    {"date": "2026-10-01", "text": "Rent Rs.12000 paid", "amount": 12000},
    {"date": "2026-10-03", "text": "Rs.420 debited for Swiggy", "amount": 420},
    {"date": "2026-10-05", "text": "Netflix Rs.649 deducted", "amount": 649},
    {"date": "2026-10-07", "text": "Rs.210 paid for Uber", "amount": 210},
    {"date": "2026-10-09", "text": "Airtel bill Rs.799 paid", "amount": 799},
    {"date": "2026-10-12", "text": "Spotify Premium Rs.119", "amount": 119},
    {"date": "2026-10-15", "text": "Rs.1250 shopping at Amazon", "amount": 1250},
    {"date": "2026-10-18", "text": "Gym membership Rs.1200", "amount": 1200},
    {"date": "2026-10-21", "text": "Rs.620 debited for Swiggy", "amount": 620},
    {"date": "2026-10-25", "text": "Electricity bill Rs.1600", "amount": 1600},
    {"date": "2026-11-01", "text": "Rent Rs.12000 paid", "amount": 12000},
    {"date": "2026-11-03", "text": "Rs.700 debited for Swiggy", "amount": 700},
    {"date": "2026-11-05", "text": "Netflix Rs.649 deducted", "amount": 649},
    {"date": "2026-11-12", "text": "Spotify Premium Rs.119", "amount": 119},
    {"date": "2026-11-18", "text": "Gym membership Rs.1200", "amount": 1200},
]

# -------------------------- Task 1: Categorize ------------------------
CATEGORY_KEYWORDS = {
    "Food": ["swiggy", "zomato", "restaurant", "food", "cafe", "dominos", "pizza"],
    "Entertainment": ["netflix", "spotify", "prime video", "hotstar", "youtube premium", "movie"],
    "Travel": ["uber", "ola", "rapido", "flight", "train", "bus", "metro", "irctc", "fuel", "petrol"],
    "Shopping": ["amazon", "flipkart", "myntra", "shopping", "store", "mall"],
    "Bills": ["airtel", "jio", "electricity", "water bill", "internet", "broadband", "recharge"],
    "Housing": ["rent", "landlord"],
    "Health": ["pharmacy", "medical", "hospital", "doctor"],
    "Fitness": ["gym", "fitness"],
}

def categorize_expense(text):
    """Return a category using merchant/keyword matching; default to Other."""
    cleaned = text.lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if any(keyword in cleaned for keyword in keywords):
            return category
    return "Other"

# ---------------------- Task 2: Recurring payments --------------------
def add_months(day, months=1):
    """Add calendar months while keeping the day valid (e.g. Jan 31 -> Feb 28)."""
    month_index = day.month - 1 + months
    year = day.year + month_index // 12
    month = month_index % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(day.day, last_day))

def detect_subscriptions(transactions, minimum_occurrences=2):
    """
    Group by merchant-like name and identify recurring payments.
    A merchant is considered recurring when it occurs >= 2 times and
    its payment dates are usually 20-40 days apart (monthly pattern).
    """
    groups = defaultdict(list)
    merchant_patterns = {
        "Netflix": ["netflix"],
        "Spotify": ["spotify"],
        "Gym": ["gym", "fitness"],
        "Rent": ["rent"],
        "Airtel": ["airtel"],
    }

    for tx in transactions:
        text = tx["text"].lower()
        merchant = None
        for name, keywords in merchant_patterns.items():
            if any(word in text for word in keywords):
                merchant = name
                break
        if merchant:
            groups[merchant].append({
                "date": date.fromisoformat(tx["date"]),
                "amount": float(tx["amount"]),
                "text": tx["text"],
            })

    detected = []
    for merchant, items in groups.items():
        items.sort(key=lambda x: x["date"])
        if len(items) < minimum_occurrences:
            continue

        intervals = [(items[i]["date"] - items[i-1]["date"]).days
                     for i in range(1, len(items))]
        monthly_intervals = [days for days in intervals if 20 <= days <= 40]
        # At least one monthly gap and majority of gaps should be monthly.
        if not monthly_intervals or len(monthly_intervals) / len(intervals) < 0.5:
            continue

        latest = items[-1]
        average_amount = round(sum(x["amount"] for x in items) / len(items), 2)
        next_date = add_months(latest["date"], 1)
        detected.append({
            "merchant": merchant,
            "average_amount": average_amount,
            "last_payment": latest["date"],
            "next_payment": next_date,
            "occurrences": len(items),
        })

    return sorted(detected, key=lambda x: x["next_payment"])

# ------------------------- Task 3: Insights ---------------------------
def month_total(transactions, month):
    """month format: YYYY-MM"""
    return sum(float(tx["amount"]) for tx in transactions if tx["date"].startswith(month))

def generate_insights(transactions, subscriptions, today=None):
    """Create exactly 3 short insights from transaction totals and recurring payments."""
    if today is None:
        today = date.today()

    this_month = today.strftime("%Y-%m")
    previous_month_date = add_months(date(today.year, today.month, 1), -1)
    previous_month = previous_month_date.strftime("%Y-%m")

    # Food comparison for current month vs previous month.
    food_this = sum(float(tx["amount"]) for tx in transactions
                    if tx["date"].startswith(this_month) and categorize_expense(tx["text"]) == "Food")
    food_previous = sum(float(tx["amount"]) for tx in transactions
                       if tx["date"].startswith(previous_month) and categorize_expense(tx["text"]) == "Food")

    if food_previous > 0:
        change = (food_this - food_previous) / food_previous * 100
        if change > 0:
            food_insight = f"Food spending is {change:.0f}% higher this month than last month."
        elif change < 0:
            food_insight = f"Food spending is {abs(change):.0f}% lower this month than last month."
        else:
            food_insight = "Food spending is unchanged from last month."
    else:
        food_insight = f"Food spending this month is Rs.{food_this:.0f}; no previous-month Food data to compare."

    # Monthly subscription estimate based on detected recurring payments.
    subscription_total = sum(item["average_amount"] for item in subscriptions)
    subscription_insight = (
        f"Detected {len(subscriptions)} recurring payments, estimated at "
        f"Rs.{subscription_total:.0f} per month."
    )

    # 'Unused' cannot be proven from transactions alone. Flag recurring payments
    # whose last payment is old as possibly inactive / worth checking.
    stale = [item["merchant"] for item in subscriptions
             if (today - item["last_payment"]).days > 45]
    if stale:
        inactive_insight = "Check possibly inactive subscriptions: " + ", ".join(stale) + "."
    else:
        inactive_insight = "No detected recurring payments are overdue by more than 45 days."

    return [food_insight, subscription_insight, inactive_insight]

# ------------------------------- Demo ---------------------------------
def run_demo():
    print("FINETRAY — EXPENSE CATEGORIZATION")
    print("-" * 52)
    examples = [
        "Rs.450 debited for Swiggy",
        "Netflix Rs.649 deducted",
        "Rs.180 paid for Uber",
        "Airtel bill Rs.799 paid",
        "Rs.850 shopping at Amazon",
    ]
    for text in examples:
        print(f"{text:38} -> {categorize_expense(text)}")

    categorized = []
    for tx in TRANSACTIONS:
        categorized.append({**tx, "category": categorize_expense(tx["text"])})

    subscriptions = detect_subscriptions(TRANSACTIONS)
    print("\nRECURRING PAYMENTS")
    print("-" * 52)
    if subscriptions:
        for item in subscriptions:
            print(f"{item['merchant']:12} Avg Rs.{item['average_amount']:<8.0f} "
                  f"Next: {item['next_payment'].isoformat()}")
    else:
        print("No recurring payments detected.")

    print("\nSMART INSIGHTS")
    print("-" * 52)
    for index, insight in enumerate(generate_insights(TRANSACTIONS, subscriptions), 1):
        print(f"{index}. {insight}")

if __name__ == "__main__":
    run_demo()
