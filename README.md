# Seasonal Shark Migration
### A Visual Analysis of Basking and White Sharks
**CS 4379G – Data Analysis & Visualization | Texas State University | Spring 2026**  
**Christina Martinez**

---

## Research Question
How do seasonal changes influence the migration routes, depth behavior, and distances traveled by basking and juvenile white sharks?

---

## Datasets
| Species | Source | Region |
|---|---|---|
| Basking Sharks | [BCO-DMO](https://www.bco-dmo.org/dataset/476315) | North Atlantic |
| Juvenile White Sharks | [ATN Biologging Database](https://bit.ly/3noJCJD) | Northeast Pacific |

---

## Project Structure
```
shark-migration-viz/
├── shark_app.py                 # Streamlit dashboard
├── shark_migration_eda.ipynb    # Data cleaning & EDA notebook
├── basking_clean.csv            # Cleaned basking shark data
├── white_shark_clean.csv        # Cleaned white shark data
├── narrative.docx               # Written narrative (findings & limitations)
├── requirements.txt             # Python dependencies
└── README.md
```

---

## How to Run

### 1. Clone the repository
```bash
git clone https://github.com/ChristinaMtz/shark-migration-viz.git
cd shark-migration-viz
```

### 2. Create a virtual environment (recommended)
```bash
python -m venv .venv
```
Activate it:
- **Windows:** `.venv\Scripts\activate`
- **Mac/Linux:** `source .venv/bin/activate`

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
streamlit run shark_app.py
```
The app will open automatically at `http://localhost:8501`

---

## Dashboard Features
- Animated Migration Map — season-colored scatter map that plays through time, filterable by species and season
- Depth by Season — side-by-side box plots comparing diving depth distributions for both species
- Monthly Depth Trend — average depth by month for both species
- Summary Stats — observation counts and seasonal breakdowns

---

## Key Findings
- Basking sharks migrate north in spring/summer (~41 N) and south in fall/winter (~28 N)
- Diving depth increases significantly in colder months, from ~22m in summer to ~95m in winter
- High individual variation in total distance traveled, up to 5,000+ km
- White shark ATN data requires full time-series download for equivalent depth analysis

---

## Limitations
- The two datasets are not directly comparable — BCO-DMO has full location tracks while ATN files are deployment metadata only
- Basking shark positions are modeled PSAT estimates, not exact GPS coordinates
- Sample size of 25 basking sharks over 7 years limits statistical confidence
