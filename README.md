# Indian Telecom Market Intelligence & Subscriber Growth Analysis

## Project overview
A data analytics portfolio project examining subscriber trends, operator performance, market share, and regional telecom-circle patterns in India.

**Analysis period:** January 2025–January 2026  
**Original data source:** [Telecom Regulatory Authority of India (TRAI) — Telecom Subscription Reports](https://www.trai.gov.in/release-publication/reports/telecom-subscriptions-reports)  
**Tools:** Python, Pandas, Power BI, DAX

> **Source note:** The analysis is based on monthly telecom subscription information published by TRAI. The official TRAI reports are the primary source; the compiled data used for analysis was prepared from these public reports. Some monthly and operator-circle records have coverage limitations. Interpret results with these caveats; missing reporting months are not treated as zero.

## Dashboard pages

### 1. Executive Overview
![Page 1 — Executive Overview](screenshots/page-1-executive-overview.png)

### 2. Operator Performance Analysis
![Page 2 — Operator Performance](screenshots/page-2-operator-performance.png)

### 3. Regional & Circle Analysis
![Page 3 — Regional & Circle Analysis](screenshots/page-3-regional-circle-analysis.png)

### 4. Business Insights & Strategic Recommendations
![Page 4 — Business Insights](screenshots/page-4-business-insights.png)

## Key findings
- Jio had the largest subscriber base in the January 2026 snapshot.
- Airtel recorded the strongest net subscriber gain: approximately **80.83 million**.
- Jio recorded a net gain of approximately **43.39 million**.
- Vi recorded a net decline of approximately **7.56 million**.
- Delhi had the highest reported circle-level growth in the analysed comparison, approximately **37.11 million**; interpret this source-reported result with the dataset caveats.
- In the January 2026 circle-leadership summary, Airtel led 11 circles, Jio led 10, and Vi led one.

## Business recommendations
1. **Airtel:** Sustain subscriber acquisition while strengthening retention.
2. **Jio:** Protect its leading subscriber position and maintain competitive differentiation.
3. **Vi:** Prioritise subscriber retention and investigate the drivers of subscriber losses.
4. **Regional focus:** Assess high-growth circles for targeted customer-acquisition and investment opportunities.

## Methodology
1. Collect monthly telecom subscription reports from the official TRAI website.
2. Perform essential data preparation and apply documented corrections where required.
3. Analyse subscriber totals, operator changes, market shares, and circle-level growth.
4. Build summary outputs for Power BI.
5. Create a four-page dashboard using data modelling, DAX measures, KPI cards and visualisations.
6. Translate observed patterns into business findings and recommendations.

## Data limitations
The dataset has reporting gaps and coverage limitations in some months and operator-circle records. Circle-level findings reflect the values reported in the supplied dataset; unusual source-reported values have not been independently reconciled. Findings should be interpreted with these limitations in mind.

## Official source
**Telecom Regulatory Authority of India (TRAI) — Telecom Subscription Reports**  
https://www.trai.gov.in/release-publication/reports/telecom-subscriptions-reports

## Suggested repository structure
```text
Indian-Telecom-Market-Intelligence/
├── README.md
├── screenshots/
│   ├── page-1-executive-overview.png
│   ├── page-2-operator-performance.png
│   ├── page-3-regional-circle-analysis.png
│   └── page-4-business-insights.png
└── Indian_Telecom_Market_Intelligence.pbix
```

## Resume description
**Indian Telecom Market Intelligence & Subscriber Growth Analysis | Python, Power BI, DAX**

Analysed Indian telecom subscriber trends across operators and telecom circles using Python and Power BI. Built a four-page dashboard covering subscriber growth, market share, operator competitiveness, and regional performance. Identified Airtel as the strongest net subscriber gainer, Jio as the largest operator in the January 2026 snapshot, and regional growth patterns to develop actionable business recommendations.

## How to use
Open the `.pbix` file in Power BI Desktop to explore the dashboard. Use the screenshots folder for a quick preview. Review the data limitations before quoting findings in presentations or interviews.
