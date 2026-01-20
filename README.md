# 🇮🇳 Satya-Drishti: The Geo-Spatial Demographic Integrity Framework 
### UIDAI Data Hackathon 2026 | Track: Unlocking Societal Trends

Output Link - http://localhost:8502/

**Satya-Drishti** (Truth-Sight) is an AI-driven anomaly detection dashboard designed to identify "Ghost Enrolments" and abnormal migration patterns in India's border districts.

---

## 🚩 Problem Statement
Border districts often witness unpredicted population surges that do not match Census projections. Current monitoring systems are reactive. There is a need for a **real-time mechanism** to flag when:
1.  **Saturation > 100%:** More Aadhaar cards exist than people.
2.  **Abnormal Adult Enrolments:** A sudden spike in new enrolments for age > 18 (which should be rare in 2026).

## 💡 The Solution
We built a **Trivariate Risk Analysis Engine** that ingests three data streams (Enrolment, Demographic Updates, Biometric Updates) to generate a live **"Integrity Heatmap"**.

### Key Features
* **🕵️‍♂️ Ghost Detection Algorithm:** Flags districts where `New Adult Enrolments` > 40% of total enrolments.
* **🔄 Migration Velocity Tracker:** Correlates high "Address Updates" with "Biometric Updates" to identify synthetic migration corridors.
* **🧹 Smart Data Cleaning:** Includes a custom Regex engine to normalize inconsistent state names (e.g., merging "West Bangal" -> "West Bengal").

---

## 📸 Dashboard Screenshots

### 1. The Anomaly Matrix (Trivariate Analysis)
*This scatter plot cross-references Migration Volume (X) vs. Adult Enrolment Spikes (Y). Red dots indicate high-risk zones.*
![Dashboard Home](INSERT_YOUR_IMAGE_LINK_HERE)
![Figure 1 Dashboard Home (Scatter Plot)](https://github.com/user-attachments/assets/34e108c4-08c4-4eaa-84a9-772cacdcb49f)


### 2. Priority Watchlist & Demographic Profiling
*The system automatically ranks the Top 10 High-Risk Districts for immediate field verification.*
![Watchlist](INSERT_YOUR_IMAGE_LINK_HERE)
![Figure 2 Priority Watchlist (Bar Chart)](https://github.com/user-attachments/assets/0a22e396-2d43-4c84-bf0b-d2b21454e9df)


![Figure 3 Demographic Breakdown (Stacked Bar Chart - the new one)](https://github.com/user-attachments/assets/e82d335e-58d9-450e-9907-cac0da167095)


---

## ⚙️ Technical Implementation

### Tech Stack
* **Language:** Python 3.10+
* **Frontend:** Streamlit (Government-grade Dashboard UI)
* **Analytics:** Pandas & NumPy (Vectorized Data Processing)
* **Visualization:** Plotly Express (Interactive 4D Charts)

### How We Execute the Idea (Methodology)
1.  **Data Ingestion:** The system loads raw CSVs from the UIDAI Open Data Portal.
2.  **Preprocessing:** A cleaning layer normalizes state/district names using fuzzy matching and regex to fix typos (e.g., "Odisha" vs "Orissa").
3.  **Risk Scoring:** We calculate a Z-Score for every district based on the `Adult_Entry_Ratio`.
4.  **Visualization:** The Streamlit engine renders these risk scores on an interactive map.

---

## 🚀 How to Run Locally

1. **Clone the Repository**
   ```bash
   git clone [https://github.com/YOUR_USERNAME/Satya-Drishti-Border-Integrity.git](https://github.com/YOUR_USERNAME/Satya-Drishti-Border-Integrity.git)
   cd Satya-Drishti-Border-Integrity

 2.  Install Dependencies

Bash
pip install -r requirements.txt

3.Add Data

Download the Enrolment, Demographic, and Biometric CSV files from data.gov.in.

Place them in the root folder (or respective subfolders).

4. Run the Dashboard

Bash
streamlit run app.py
