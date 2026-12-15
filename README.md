# E-commerce Sales Analysis

**Summary:** An end-to-end Python analysis of 5,963 online orders (synthetic practice data) that finds which sales channels and product categories really make profit, not just revenue.
**Result:** Paid Ads bring 26% of orders but only 8% of profit, and Electronics is 45% of revenue with just a 7% margin, so I recommend moving budget and fixing discounts.

Part of my [Data Analytics portfolio](../README.md) · Tools: Python, pandas, matplotlib

![Summary](charts/linkedin_summary.png)

---

## 1. Ask: the business question

| | |
|---|---|
| Problem | Revenue growth slowed in the second half of the year. Where does the profit really come from, and where should next quarter's marketing budget go? |
| Success metric | **Profit** after discounts, returns and marketing (not just revenue) |
| Stakeholders | Marketing lead and Finance manager |

## 2. Prepare: the data

One table of orders (Jan to Nov 2026): order ID, customer, date, channel, category, quantity, list price, unit cost, discount, returned yes/no. The data is **synthetic** and was made on purpose with typical mistakes (duplicates, blanks, wrong values) so I could practise cleaning. The code that makes it is in `analysis.py`.

## 3. Process: cleaning

| Step | Rows left | What happened |
|---|---|---|
| Raw file | 6,090 | |
| Fix text (case, spaces); blank channel becomes "Unknown" | 6,090 | 40 blank channels |
| Remove duplicate order IDs | 6,000 | 90 removed |
| Remove rows with no date | 5,990 | 10 removed |
| Remove zero or negative quantity | 5,975 | 15 removed |
| Remove impossible discounts (100% or more) | 5,963 | 12 removed |

New columns: net revenue (returned orders count as zero), goods cost, marketing cost, profit, and customer type (New = their first order in the data, Returning = later orders). Full log: `outputs/cleaning_log.csv`.

## 4. Analyse: what I found

Overall: **487k net revenue, 98.8k profit, 20.3% margin, 11.1% of orders returned.**

**Growth slowed after August.** Revenue grew about 9% a month from February to June, but only about 2.7% a month from July to October. It peaked in August (54.5k) and has been around 49k since.

**New customers dried up.** New-customer orders fell from 346 in January to 45 in November. Returning-customer orders rose until August and then levelled off near 530 a month. A new order and a returning order earn about the same profit (16.3 vs 16.7), so the issue is *growth*, not order quality.

**Channels (profit per order, after discount, returns and marketing):**

| Channel | Profit per order | Margin | Return rate |
|---|---|---|---|
| Organic Search | 24.9 | 28% | 9.8% |
| Direct | 24.3 | 28% | 11.2% |
| Email | 20.5 | 25% | 10.9% |
| Social | 11.8 | 14.5% | 9.1% |
| Paid Ads | 5.3 | 7% | 13.7% |

Paid Ads give 26% of all orders but only **8% of profit**: biggest discounts (about 18% on average), most returns, and the highest marketing cost per order.

**Categories:**

| Category | Net revenue | Margin | Return rate |
|---|---|---|---|
| Electronics | 217k (45% of total) | 6.6% | 9.4% |
| Home | 102k | 26.7% | 7.1% |
| Fashion | 68k | 31.6% | 20.7% |
| Sports | 64k | 28.1% | 10.4% |
| Beauty | 36k | 49.3% | 5.8% |

Electronics sells the most but keeps little. Fashion has by far the most returns. Beauty is small but very profitable.

Charts are in `charts/` and all tables are in `outputs/`.

## 5. Share and Act: recommendations

1. **Cut the Paid Ads discount by 5 points and test it.** If order volume stayed the same (optimistic), profit would rise by about 6.9k, roughly **+7% of total profit**. In real life volume may drop, so run it as a limited test first.
2. **Move part of the Paid Ads and Social budget into Email and organic content** (SEO, product guides). Email and Organic Search earn about 4 to 5 times more profit per order than Paid Ads. Measure after 4 to 6 weeks.
3. **Review Electronics pricing and discounts.** A 7% margin leaves almost no room for returns or marketing.
4. **Find out why Fashion returns are so high** (sizing, photos, descriptions) and fix the top reason.
5. **Plan for new customers.** New-customer orders have fallen sharply, so set a small acquisition test using the best-profit channels instead of discount-heavy ads.

## Assumptions and limits (please read)

- Data is **synthetic**; the findings describe this practice dataset, not a real business.
- Marketing cost per order (Paid Ads 7.0, Social 4.5, Email 0.6, others 0) and return handling cost (4.0) are **my assumptions**. Real numbers from Finance could change the ranking of channels.
- Customers come from a fixed pool of about 2,200 people, so a fall in "new" customers is partly built into this dataset. With real data I would check "new" against full customer history.
- This shows patterns, not proof of cause. One year of data, no test groups.
- 39 orders have no channel ("Unknown") and are shown separately.

## What I would do differently next time

Start with a real dataset and get the cost assumptions from Finance first. I would also add a simple significance check on the channel differences and look at customer lifetime value, not just single-order profit.

## How to run it

```bash
pip install pandas matplotlib numpy
python analysis.py            # data, cleaning, analysis, 4 charts, outputs/
python make_summary_image.py  # LinkedIn image
```

## Files

| File | What it is |
|---|---|
| `analysis.py` | All the code: data, cleaning, analysis, charts |
| `make_summary_image.py` | Builds the LinkedIn image |
| `data/raw_orders.csv`, `data/clean_orders.csv` | Before and after cleaning |
| `outputs/` | Cleaning log, KPI tables, `insights.json`, `run_log.txt` |
| `charts/` | 4 charts and the LinkedIn summary image |
| `LINKEDIN_POST.md` | Post text, captions and alt text in simple words |
