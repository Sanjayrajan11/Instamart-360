"""Reference store model. DAX is tested against this file."""
from __future__ import annotations

import math
from dataclasses import dataclass, replace

RATE = 1306 / 9230  # Q2FY27 revenue divided by GOV


@dataclass(frozen=True)
class Store:
    aov: float = 708
    orders: float = 1192
    delivery: float = 44
    area: float = 4202
    rent: float = 95
    staff: float = 25
    salary: float = 17500
    rate: float = RATE
    packaging: float = 13
    supply: float = 19
    wastage: float = 0
    utilities: float = 40

    @property
    def revenue_per_order(self): return self.aov * self.rate
    @property
    def variable_per_order(self): return self.delivery + self.supply + self.packaging + self.aov * self.wastage
    @property
    def contribution(self): return self.revenue_per_order - self.variable_per_order
    @property
    def fixed(self): return self.staff * self.salary + self.area * (self.rent + self.utilities)
    @property
    def result(self): return 30 * self.orders * self.contribution - self.fixed
    @property
    def break_even(self):
        """No finite break-even exists when an order contributes nothing."""
        return math.ceil(self.fixed / (30 * self.contribution)) if self.contribution > 0 else None
    @property
    def margin_of_safety(self): return None if self.break_even is None else (self.orders - self.break_even) / self.orders
    def payback_months(self, investment=7_750_000): return investment / self.result if self.result > 0 else None


BASE = Store()
SCENARIOS = {
    "Base case": BASE,
    "Best case": replace(BASE, aov=758, delivery=39.6, orders=1400),
    "Worst case": replace(BASE, aov=658, delivery=48.4, orders=1073),
    "Delivery -10%": replace(BASE, delivery=39.6),
    "Basket +50": replace(BASE, aov=758),
    "Volume 1,400": replace(BASE, orders=1400),
    "Combined": replace(BASE, aov=758, delivery=39.6),
    "Basket -50": replace(BASE, aov=658),
}

if __name__ == "__main__":
    for name, s in SCENARIOS.items():
        print(f"{name:15} contribution {s.contribution:7.3f}  break-even {s.break_even}  monthly result {s.result:12,.0f}")
