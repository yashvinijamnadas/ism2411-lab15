# Lab 15 - Aggregate & Chart - Capstone Warm-up
# Name: Yashvini Jamnadas
# ISM2411 - Fall 2026
#
# Self-Assessment
# 1. Yes for Q1, Q2, and Q4: the titles say what each chart shows and the
#    biggest bar or highest point is easy to spot. Q3 needed the most help,
#    because a histogram alone doesn't say "most orders are small," so I added
#    lines for the mean and median to make that point at a glance.
#
# 2. Findings as numbers with context:
#    - Q1: The South drove $610,186 in revenue, 31.5% of the total and about
#      $112,000 more than the West in second place.
#    - Q2: December was the peak month at $200,429, 25.9% above the monthly
#      average of $159,228.
#    - Q3: The median order is $145 but the mean is $413, so the average is
#      almost 3 times the typical order because of a few very large ones.
#
# 3. The hardest part was choosing between mean and median and making sure the
#    charts stated a finding instead of just showing data. I also had to
#    remember that savefig has to come before show, and that the charts
#    folder must exist before saving into it.

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# parse_dates turns order_date back into a real date, because a CSV has no
# date type
df = pd.read_csv("data/clean_sales.csv", parse_dates=["order_date"])
print(df.shape)


# ---------------------------------------------------------------------------
# Q1: Which region brings in the most revenue?
# ---------------------------------------------------------------------------
region_rev = (df.groupby("region")["revenue"].sum()
                .reset_index()
                .sort_values("revenue", ascending=False))
print(region_rev)

# Highlight the top region in a darker color so it stands out
colors = ["#1b4965"] + ["#9fc5e8"] * (len(region_rev) - 1)
fig, ax = plt.subplots(figsize=(8, 5))
ax.bar(region_rev["region"], region_rev["revenue"], color=colors)
ax.set_title("Total Revenue by Region (2025)")
ax.set_xlabel("Region")
ax.set_ylabel("Revenue (USD)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
for i, value in enumerate(region_rev["revenue"]):
    ax.text(i, value, f"${value / 1000:,.0f}k", ha="center", va="bottom")
plt.tight_layout()
plt.savefig("charts/q1_revenue_by_region.png", dpi=150, bbox_inches="tight")
plt.close()
# The South is the top region with $610,186 in revenue (31.5% of the total).
# ("Unknown" is the 108 orders whose region was missing in the raw data.)


# ---------------------------------------------------------------------------
# Q2: How does revenue change month to month?
# ---------------------------------------------------------------------------
df["month"] = df["order_date"].dt.month
monthly = df.groupby("month")["revenue"].sum().reindex(range(1, 13))
average = monthly.mean()
print(monthly)

month_names = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
               "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(range(1, 13), monthly.values, marker="o", color="#1b4965", linewidth=2)
ax.axhline(average, color="#e76f51", linestyle="--",
           label=f"Monthly average (${average / 1000:,.0f}k)")
ax.set_xticks(range(1, 13), month_names)
ax.set_title("Monthly Revenue Trend (2025)")
ax.set_xlabel("Month")
ax.set_ylabel("Revenue (USD)")
ax.yaxis.set_major_formatter(lambda v, _: f"${v / 1000:,.0f}k")
ax.legend()
plt.tight_layout()
plt.savefig("charts/q2_monthly_trend.png", dpi=150, bbox_inches="tight")
plt.close()
# December is the peak month at $200,429, which is 25.9% above the monthly
# average of $159,228.


# ---------------------------------------------------------------------------
# Q3: How big is a typical order?
# (Exercise 5: this chart uses Seaborn's histplot instead of plt.hist)
# ---------------------------------------------------------------------------
median_order = df["revenue"].median()
mean_order = df["revenue"].mean()
print(f"Median order: ${median_order:,.2f}")
print(f"Mean order:   ${mean_order:,.2f}")

fig, ax = plt.subplots(figsize=(9, 5))
sns.histplot(df["revenue"], bins=20, color="#62b6cb", ax=ax)
ax.axvline(median_order, color="#1b4965", linestyle="--",
           label=f"Median ${median_order:,.0f}")
ax.axvline(mean_order, color="#e76f51", linestyle="--",
           label=f"Mean ${mean_order:,.0f}")
ax.set_title("Distribution of Order Size (Revenue per Order)")
ax.set_xlabel("Order Revenue (USD)")
ax.set_ylabel("Number of Orders")
ax.legend()
plt.tight_layout()
plt.savefig("charts/q3_order_distribution.png", dpi=150, bbox_inches="tight")
plt.close()
# The distribution is right-skewed: most orders are small, and a few very large
# ones pull the mean ($413) far above the median ($145). An analyst should use
# the median to describe a typical order, because the mean overstates it.
#
# Exercise 5 - Seaborn vs. matplotlib: sns.histplot took one line and drew
# outlined bars by default, so each bin is easy to tell apart. plt.hist draws
# the bars touching with no outline unless you set edgecolor yourself.


# ---------------------------------------------------------------------------
# Q4 (my own question): Which categories sell often but bring in little
# money, and which sell less often but bring in a lot?
# ---------------------------------------------------------------------------
cat = df.groupby("product_category").agg(revenue=("revenue", "sum"),
                                         orders=("revenue", "count"))
cat["share_of_orders"] = cat["orders"] / cat["orders"].sum() * 100
cat["share_of_revenue"] = cat["revenue"] / cat["revenue"].sum() * 100
cat = cat.sort_values("share_of_revenue")
print(cat.round(1))

# Chart type: paired horizontal bars. Each category gets two bars side by side
# (share of orders vs. share of revenue), which makes the gap between them easy
# to compare. Horizontal bars also keep the category names readable.
fig, ax = plt.subplots(figsize=(9, 6))
y = range(len(cat))
height = 0.4
ax.barh([i + height / 2 for i in y], cat["share_of_revenue"], height,
        color="#1b4965", label="Share of revenue")
ax.barh([i - height / 2 for i in y], cat["share_of_orders"], height,
        color="#9fc5e8", label="Share of orders")
ax.set_yticks(list(y), cat.index)
ax.set_title("Share of Orders vs. Share of Revenue by Product Category")
ax.set_xlabel("Percent of Total (%)")
ax.set_ylabel("Product Category")
ax.legend(loc="lower right")
plt.tight_layout()
plt.savefig("charts/q4_custom.png", dpi=150, bbox_inches="tight")
plt.close()
# Electronics is 12.3% of orders but 32.4% of revenue, while Paper is 18.2%
# of orders but only 6.4% of revenue. A manager should know that the busiest
# categories are not the ones that make the most money.


# ---------------------------------------------------------------------------
# Exercise 6: Multiple aggregations
# ---------------------------------------------------------------------------
region_summary = df.groupby("region").agg(total_revenue=("revenue", "sum"),
                                          order_count=("revenue", "count"))
region_summary["avg_order_value"] = (region_summary["total_revenue"]
                                     / region_summary["order_count"])
print(region_summary.round(2))
# The South has the most orders (1,465). The North has the highest average
# order value at $459, even though it has fewer orders than the South or West.
