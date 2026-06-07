# SME Digital Transformation Maturity Assessment Tool

A web-based assessment application built with **Streamlit** that evaluates the digital transformation maturity of Small and Medium-sized Enterprises (SMEs) using a fuzzy multicriteria framework.

> **Methodology:** Li, X. (2022). *Evaluation of Digital Transformation Maturity of Small and Medium-Sized Entrepreneurial Enterprises Based on Multicriteria Framework.* Mathematical Problems in Engineering.

---

## Features

| Feature | Details |
|---|---|
| Company profile | Name, sector, employee band |
| 5 weighted domains | 15 Likert questions (3 per domain) |
| Fuzzy scoring | Trapezoidal Fuzzy Numbers + Centre-of-Area defuzzification |
| Maturity index | Weighted score out of 5.0 |
| Classification | Digital Beginner / Transformer / Leader |
| Transition cost | HK Model: C = ½·c·δ² |
| Visualisations | Radar chart + bar chart with tier thresholds |
| PDF export | Multi-page branded report via ReportLab |

---

## Domain Weights

| Code | Domain | Weight |
|---|---|---|
| A31 | Customer Value Creation | 25 % |
| A21 | Digital Strategy | 15 % |
| B31 | Process Automation | 20 % |
| C33 | IT System Support | 25 % |
| D11 | Internal Collaboration | 15 % |

---

## Scoring Methodology

### Trapezoidal Fuzzy Numbers (TFN)

Each integer answer (1–5) maps to a TFN on [0, 1]:

| Score | Label | TFN (a, b, c, d) | CoA |
|---|---|---|---|
| 1 | Very Low | (0.00, 0.00, 0.10, 0.25) | 0.0417 |
| 2 | Low | (0.15, 0.25, 0.35, 0.50) | 0.3125 |
| 3 | Moderate | (0.35, 0.50, 0.50, 0.65) | 0.5000 |
| 4 | High | (0.50, 0.65, 0.75, 0.90) | 0.7000 |
| 5 | Very High | (0.75, 0.90, 1.00, 1.00) | 0.9167 |

### Centre-of-Area (CoA) Defuzzification

For a trapezoidal fuzzy number with vertices (a, b, c, d):

```
x* = (d² + dc + c² − a² − ab − b²) / (3 · (d + c − a − b))
```

The crisp CoA value is re-scaled from [0, 1] → [1, 5].

### Weighted Maturity Index

```
M = Σ (w_i · s_i)
```

where `w_i` is the domain weight and `s_i` is the defuzzified, scaled domain score.

### Maturity Classification

| Tier | Score Range |
|---|---|
| Digital Beginner | 0.0 – 2.0 |
| Digital Transformer | 2.0 – 3.5 |
| Digital Leader | 3.5 – 5.0 |

### HK Model Transition Cost

```
C = ½ · c · δ²
```

- **δ** — gap between current score and the next tier threshold  
- **c** — size-band coefficient (1–10 emp: 0.8 | 11–50: 1.0 | 51–250: 1.4 | 250+: 1.8)  

`C` is dimensionless. Multiply by your estimated per-point transformation budget for a monetary estimate.

---

## Project Structure

```
sme-digital-maturity-tool/
├── app.py            # Streamlit multi-page app (router + UI)
├── questions.py      # Domain configs, questions, Likert descriptors
├── fuzzy_logic.py    # TFN conversion, CoA defuzz, scoring, HK model
├── charts.py         # Radar, bar, and gauge charts (matplotlib)
├── pdf_export.py     # ReportLab PDF generation
├── requirements.txt
└── README.md
```

---

## Quick Start

### 1. Clone & install

```bash
git clone https://github.com/kralAlex3510/sme-digital-maturity-tool.git
cd sme-digital-maturity-tool
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run

```bash
streamlit run app.py
```

The app opens at **http://localhost:8501**.

---

## Deployment

### Streamlit Community Cloud (free)

1. Push this repo to GitHub.
2. Visit [share.streamlit.io](https://share.streamlit.io) → **New app**.
3. Select the repo, set **Main file path** to `app.py`.
4. Click **Deploy**.

### Docker

```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
EXPOSE 8501
CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

```bash
docker build -t sme-maturity .
docker run -p 8501:8501 sme-maturity
```

---

## Customisation

| File | What to change |
|---|---|
| `questions.py` | Add/edit domains, questions, or Likert descriptors |
| `fuzzy_logic.py` | Adjust TFN boundaries or classification thresholds |
| `charts.py` | Colours, layout, chart types |
| `pdf_export.py` | Branding, logos, extra report sections |

---

## License

MIT — free to use and adapt.
