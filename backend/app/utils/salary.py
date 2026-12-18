"""Use only explicit currency, amount and period. Never guess a missing period."""
import math
import re

NUMBER = r"(?:\d[\d,]*(?:\.\d+)?)"


def parse_inr_salary(raw):
    if not isinstance(raw, str) or len(raw) > 250:
        return None
    text = raw.strip().casefold().replace("–", "-").replace("—", "-")
    if re.search(r"\b(?:up to|from|starting|negotiable|estimated|approx|bonus|incentive|ote|hour|day|week)\b", text):
        return None
    yearly = bool(re.search(r"\b(?:lpa|per annum|per year|annual(?:ly)?|yearly)\b|/\s*(?:year|yr)\b", text))
    monthly = bool(re.search(r"\b(?:per month|monthly|per mo)\b|/\s*(?:month|mo)\b", text))
    if yearly == monthly:
        return None
    if not re.search(r"₹|\binr\b|\brs\.?\s|\blpa\b", text):
        return None
    # Reject text with additional unspecified components or mixed currencies.
    if re.search(r"\b(?:usd|eur|gbp|chf|cad|aud|aed|sgd)\b|[$€£]", text):
        return None
    numbers = re.findall(NUMBER, text)
    if not 1 <= len(numbers) <= 2:
        return None
    # Permit only amounts, recognised units and punctuation; reject ambiguous prose.
    leftover = re.sub(NUMBER, "", text)
    leftover = re.sub(r"₹|\binr\b|\brs\.?|\blpa\b|\blakhs?\b|\blacs?\b|\bper annum\b|\bper year\b|\bannual(?:ly)?\b|\byearly\b|\bper month\b|\bmonthly\b|\bper mo\b|/\s*(?:year|yr|month|mo)\b|\bto\b|[\s,.-]", "", leftover)
    if leftover:
        return None
    try:
        values = [float(n.replace(",", "")) for n in numbers]
    except ValueError:
        return None
    lakh = bool(re.search(r"\b(?:lpa|lakhs?|lacs?)\b", text))
    if lakh:
        # Reject mixed-scale ranges such as 50000 - 2 lakh rather than guessing.
        if any(n >= 1000 for n in values):
            return None
        values = [n * 100000 for n in values]
    if not all(math.isfinite(n) and 0 < n <= 1_000_000_000 for n in values):
        return None
    low, high = values[0], values[-1]
    if high < low:
        return None
    return {"salary_min": low, "salary_max": high, "currency": "INR", "salary_period": "year" if yearly else "month"}


def annual_range(low, high, period):
    if low is None or high is None or period not in {"year", "month"}:
        return None
    if not all(math.isfinite(n) and n > 0 for n in (low, high)) or high < low:
        return None
    multiplier = 12 if period == "month" else 1
    return low * multiplier, high * multiplier
