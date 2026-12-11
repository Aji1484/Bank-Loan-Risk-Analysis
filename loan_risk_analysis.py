import sqlite3
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# 1. Generate Realistic Bank Loan Dataset (5,000 Borrowers)
np.random.seed(42)
n = 5000

loan_ids = [f"LN-{10001 + i}" for i in range(n)]
purposes = np.random.choice(
    ["Home Improvement", "Debt Consolidation", "Small Business", "Education", "Personal"],
    size=n, p=[0.22, 0.35, 0.18, 0.12, 0.13]
)
credit_grades = np.random.choice(["A", "B", "C", "D", "E"], size=n, p=[0.20, 0.30, 0.25, 0.15, 0.10])
annual_income = np.round(np.random.lognormal(mean=11.0, sigma=0.45, size=n), -2)
loan_amount = np.round(np.random.uniform(5000, 35000, size=n), -2)
dti_ratio = np.round(np.clip(np.random.normal(18, 7, size=n), 2, 42), 1)

# Interest rates tied to Credit Grade
grade_rate_map = {"A": 7.5, "B": 10.5, "C": 13.8, "D": 17.5, "E": 21.2}
interest_rate = np.array([grade_rate_map[g] for g in credit_grades]) + np.round(np.random.uniform(-0.8, 0.8, size=n), 2)

# Default probability driven by Credit Grade, DTI ratio, and Small Business/Personal risk
base_prob = {"A": 0.04, "B": 0.08, "C": 0.15, "D": 0.24, "E": 0.34}
default_prob = np.array([base_prob[g] for g in credit_grades]) + np.where(dti_ratio > 25, 0.10, 0.0)
default_prob = np.clip(default_prob, 0.01, 0.75)
loan_status = np.where(np.random.rand(n) < default_prob, "Default", "Fully Paid")

df = pd.DataFrame({
    "loan_id": loan_ids,
    "purpose": purposes,
    "credit_grade": credit_grades,
    "annual_income": annual_income,
    "loan_amount": loan_amount,
    "interest_rate": interest_rate,
    "dti_ratio": dti_ratio,
    "loan_status": loan_status
})

df.to_csv("bank_loan_data.csv", index=False)

# 2. Load into SQLite & Run Financial Risk SQL Queries
conn = sqlite3.connect(":memory:")
df.to_sql("loans", conn, index=False, if_exists="replace")

# Query A: Default Rate & Financial Exposure by Credit Grade
q_grade = """
SELECT 
    credit_grade AS Credit_Grade,
    COUNT(*) AS Total_Loans,
    ROUND(SUM(loan_amount), 2) AS Total_Exposure,
    ROUND(AVG(interest_rate), 2) AS Avg_Interest_Rate,
    SUM(CASE WHEN loan_status = 'Default' THEN 1 ELSE 0 END) AS Defaulted_Loans,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Default' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Default_Rate_Pct,
    ROUND(SUM(CASE WHEN loan_status = 'Default' THEN loan_amount ELSE 0 END), 2) AS Loss_Exposure
FROM loans
GROUP BY credit_grade
ORDER BY credit_grade;
"""

# Query B: Default Risk by Loan Purpose
q_purpose = """
SELECT 
    purpose AS Loan_Purpose,
    COUNT(*) AS Total_Loans,
    ROUND(AVG(loan_amount), 2) AS Avg_Loan_Size,
    ROUND(AVG(dti_ratio), 2) AS Avg_DTI_Ratio,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Default' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Default_Rate_Pct
FROM loans
GROUP BY purpose
ORDER BY Default_Rate_Pct DESC;
"""

# Query C: High-DTI (>25%) vs Low-DTI (<=25%) Risk Segmentation
q_dti = """
SELECT 
    CASE WHEN dti_ratio > 25 THEN 'High DTI (>25%)' ELSE 'Healthy DTI (<=25%)' END AS DTI_Segment,
    COUNT(*) AS Borrower_Count,
    ROUND(AVG(annual_income), 2) AS Avg_Income,
    ROUND(100.0 * SUM(CASE WHEN loan_status = 'Default' THEN 1 ELSE 0 END) / COUNT(*), 2) AS Default_Rate_Pct
FROM loans
GROUP BY DTI_Segment;
"""

grade_df = pd.read_sql_query(q_grade, conn)
purpose_df = pd.read_sql_query(q_purpose, conn)
dti_df = pd.read_sql_query(q_dti, conn)

print("\n--- DEFAULT RISK BY CREDIT GRADE ---")
print(grade_df.to_string(index=False))

# 3. Export Multi-Sheet Excel Risk Report
with pd.ExcelWriter("Bank_Loan_Risk_Report.xlsx", engine="openpyxl") as writer:
    grade_df.to_excel(writer, sheet_name="Risk_by_Grade", index=False)
    purpose_df.to_excel(writer, sheet_name="Risk_by_Purpose", index=False)
    dti_df.to_excel(writer, sheet_name="DTI_Segmentation", index=False)

# 4. Generate Executive Visualization
fig, ax1 = plt.subplots(figsize=(8, 4.5))
bars = ax1.bar(grade_df["Credit_Grade"], grade_df["Default_Rate_Pct"], color="#1f4e78", width=0.5)
ax1.set_title("Loan Default Rate (%) by Credit Grade", fontsize=13, fontweight="bold")
ax1.set_xlabel("Credit Grade")
ax1.set_ylabel("Default Rate (%)")
ax1.set_ylim(0, max(grade_df["Default_Rate_Pct"]) + 8)

for bar in bars:
    yval = bar.get_height()
    ax1.text(bar.get_x() + bar.get_width()/2, yval + 0.8, f"{yval:.1f}%", ha="center", fontweight="bold")

plt.tight_layout()
plt.savefig("default_rate_by_grade.png", dpi=150)
print("\nFiles created: bank_loan_data.csv, Bank_Loan_Risk_Report.xlsx, default_rate_by_grade.png")
