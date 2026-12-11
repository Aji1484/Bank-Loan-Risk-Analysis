Bank Loan Default Risk & Portfolio Analysis


Project Overview

Analyzed a 5,000-borrower retail loan portfolio using SQL (SQLite), Python (Pandas, Matplotlib), and MS Excel to quantify credit default risk, Debt-to-Income (DTI) sensitivity, and capital loss exposure across borrower segments.

Key Financial Insights

• Credit Grade Risk Escalation: Default rates rise sharply from 4.24% in Grade A to 36.31% in Grade E (nearly 9x higher risk), while Grade C drives the highest total dollar loss exposure ($4,311,600) due to high loan volume combined with a 16.43% default rate.
• Debt-to-Income (DTI) Threshold: Borrowers with a DTI ratio above 25% exhibit roughly 10 percentage points higher default rates than borrowers with healthy DTI levels.
• Portfolio Concentration: Debt Consolidation accounts for the largest share of loan volume (~35%), requiring stricter DTI screening on Grade C, D, and E applicants.

Files Included

• loan_risk_analysis.py – End-to-end Python & SQLite script for data preparation, SQL risk queries, charting, and Excel reporting.
• bank_loan_data.csv – 5,000-record borrower credit dataset.
• Bank_Loan_Risk_Report.xlsx – Multi-sheet financial summary report (Risk_by_Grade, Risk_by_Purpose, DTI_Segmentation).
• default_rate_by_grade.png – Visual breakdown of default rates across credit grades.