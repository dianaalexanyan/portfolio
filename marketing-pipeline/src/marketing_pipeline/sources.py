"""Stand-ins for an ads platform and a shop. All numbers are invented.

They copy three habits of real ads APIs that break simple pipelines:
results come in pages, the API sometimes says "too many requests", and the
sales an ad gets credit for keep growing for a few days after the click.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from datetime import date, timedelta

FIRST_DAY = date(2026, 7, 1)


@dataclass(frozen=True)
class Campaign:
    name: str
    channel: str
    daily_spend: float
    orders_per_day: float  # orders the shop really gets from it
    claimed_multiple: float  # how much more revenue the platform claims


CAMPAIGNS = [
    Campaign("Brand search", "Google", 35, 5.2, 1.1),
    Campaign("Product search", "Google", 95, 5.0, 1.2),
    Campaign("Retargeting", "Meta", 60, 1.9, 3.4),
    Campaign("Autumn collection", "Meta", 110, 5.6, 1.5),
    Campaign("New customers video", "Meta", 85, 1.5, 2.2),
]

# share of the final sales visible after 0, 1, 2 days; complete from day 3
VISIBLE_SHARE = [0.60, 0.80, 0.93]


class RateLimited(Exception):
    """The API answered 'too many requests' (HTTP 429)."""


def _day_orders(day: date) -> list[dict]:
    """The shop's orders for one day. The same day always gives the same orders."""
    rng = random.Random(f"orders-{day}")
    orders = []

    def add(campaign: str | None, expected: float) -> None:
        count = int(expected * rng.uniform(0.6, 1.4) + rng.random())
        for _ in range(count):
            revenue = round(rng.uniform(35, 160), 2)
            orders.append(
                {
                    "order_id": f"{day:%Y%m%d}-{len(orders) + 1:03d}",
                    "order_date": day,
                    "utm_campaign": campaign,
                    "status": "refunded" if rng.random() < 0.06 else "completed",
                    "revenue": revenue,
                    "product_cost": round(revenue * rng.uniform(0.38, 0.48), 2),
                }
            )

    for campaign in CAMPAIGNS:
        add(campaign.name, campaign.orders_per_day)
    add(None, 9)  # visitors who did not come from an ad
    return orders


class DemoShop:
    def orders(self, start: date, end: date) -> list[dict]:
        days = (end - start).days + 1
        return [o for n in range(days) for o in _day_orders(start + timedelta(days=n))]


class DemoAdsApi:
    """`today` decides how complete the newest days are."""

    page_size = 50

    def __init__(self, today: date, rate_limit_every: int = 4) -> None:
        self.today = today
        self.rate_limit_every = rate_limit_every
        self.calls = 0

    def fetch_page(self, start: date, end: date, cursor: int = 0) -> dict:
        self.calls += 1
        if self.rate_limit_every and self.calls % self.rate_limit_every == 0:
            raise RateLimited
        rows = [
            self._row(start + timedelta(days=n), campaign)
            for n in range((end - start).days + 1)
            for campaign in CAMPAIGNS
        ]
        following = cursor + self.page_size
        return {
            "rows": rows[cursor:following],
            "next_cursor": following if following < len(rows) else None,
        }

    def _row(self, day: date, campaign: Campaign) -> dict:
        rng = random.Random(f"ads-{day}-{campaign.name}")
        spend = round(campaign.daily_spend * rng.uniform(0.85, 1.15), 2)
        real = sum(o["revenue"] for o in _day_orders(day) if o["utm_campaign"] == campaign.name)
        age = (self.today - day).days
        visible = VISIBLE_SHARE[age] if 0 <= age < len(VISIBLE_SHARE) else 1.0
        return {
            "day": day,
            "campaign": campaign.name,
            "channel": campaign.channel,
            "spend": spend,
            "clicks": round(spend / rng.uniform(0.4, 0.9)),
            "claimed_revenue": round(real * campaign.claimed_multiple * visible, 2),
        }
