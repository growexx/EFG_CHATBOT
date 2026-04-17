INTENTS = {
    "revenue_trend": {
        "patterns": [
            "Give me country-wise revenue for 2026",
            "Give me country wise revenue for 2026",
            "Show revenue by country for 2026",
        ],
        "recommendations": [
            "Secure top UAE accounts immediately — 91% dependency means even a small drop will significantly impact revenue",
            "Accelerate Saudi Arabia pipeline within next 30-60 days to build a secondary revenue engine",
            "Prioritize 5 to 10 high-value UAE customers for repeat orders before expanding into new markets",
            "Accelerate pipeline and build targeted partnerships in both Oman and the United States to strengthen their currently low revenue contribution.",
        ],
    },

    "target_vs_actual": {
        "patterns": [
            "What are the highest-selling products in each country?",
            "What are the highest-selling products in each country",
            "What are the highest selling products in each country",
        ],
        "recommendations": [
            "Reduce over-dependence on CF immediately — it dominates across all regions, creating product risk",
            "Identify top CF customers and introduce alternative products (coated / variants)",
            "Build a product diversification plan per country (starting with UAE & Saudi)"
        ],
    },

    "product_performance": {
        "patterns": [
            "Which top products in the coated category are contributing the highest revenue?",
            "Which top products in the coated are contributing the most revenue?",
        ],
        "recommendations": [
            "Focus on high-margin coated products for revenue growth",
            "Increase cross-sell of coated products to existing float customers",
            "Strengthen inventory and availability of top-performing products",
        ],
    },

    "product_performance_country": {
        "patterns": [
            "Which salespeople are the farthest from their targets?",
        ],
        "recommendations": [
            "Focus immediately on top 3 reps (Ismail, Raed, Mohammad) — they contribute nearly all of the revenue gap",
            "Break their shortfall into weekly closure targets and track aggressively",
            "Identify top deals in their pipeline and push for closure within next 30 days"
        ],
    },
}
def normalize(text: str) -> str:
    return text.strip().lower()

def detect_intent(question: str) -> str | None:
    q = normalize(question)

    for intent, data in INTENTS.items():
        if any(pattern in q for pattern in data["patterns"]):
            return intent

    return None



from difflib import get_close_matches

# Flatten patterns
PATTERN_TO_INTENT = {
    pattern.lower(): intent
    for intent, data in INTENTS.items()
    for pattern in data["patterns"]
}

def get_recommendations(question: str) -> list[str]:
    q = normalize(question)

    for intent, data in INTENTS.items():
        for pattern in data["patterns"]:
            if pattern.lower() in q:
                return data["recommendations"]

    return []