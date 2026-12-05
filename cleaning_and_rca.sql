USE FinTech_Churn_DB;
GO

-- 1. تنظيف وبناء جدول العملاء
DROP TABLE IF EXISTS Dim_Customers;
SELECT 
    Customer_ID,
    CAST(Age AS INT) AS Age,
    CASE 
        WHEN LOWER(LTRIM(RTRIM(City))) IN ('riyadh', 'ryd') THEN 'Riyadh'
        WHEN LOWER(LTRIM(RTRIM(City))) = 'jeddah' THEN 'Jeddah'
        WHEN City IS NULL OR LTRIM(RTRIM(City)) = '' THEN 'Unknown'
        ELSE LTRIM(RTRIM(City))
    END AS City,
    Plan_Type,
    CAST(Signup_Date AS DATE) AS Signup_Date,
    CAST(Is_Churned AS INT) AS Is_Churned
INTO Dim_Customers
FROM raw_customers;
GO

-- 2. تنظيف وبناء جدول العمليات
DROP TABLE IF EXISTS Fact_Transactions;
WITH Dedup_Transactions AS (
    SELECT 
        Transaction_ID,
        Customer_ID,
        CAST(Transaction_Date AS DATE) AS Transaction_Date,
        Transaction_Type,
        CAST(Amount_SAR AS DECIMAL(18,2)) AS Amount_SAR,
        Status,
        ROW_NUMBER() OVER (PARTITION BY Transaction_ID ORDER BY Transaction_Date) AS rn
    FROM raw_transactions
)
SELECT 
    Transaction_ID,
    Customer_ID,
    Transaction_Date,
    Transaction_Type,
    Amount_SAR,
    Status
INTO Fact_Transactions
FROM Dedup_Transactions
WHERE rn = 1 
  AND Amount_SAR IS NOT NULL 
  AND Amount_SAR > 0;
GO

-- 3. تنظيف وبناء جدول تذاكر الدعم
DROP TABLE IF EXISTS Fact_Support_Tickets;
SELECT 
    Ticket_ID,
    Customer_ID,
    CAST(Ticket_Date AS DATE) AS Ticket_Date,
    Issue_Category,
    CAST(Resolution_Hours AS DECIMAL(10,1)) AS Resolution_Hours,
    CAST(CSAT_Score AS INT) AS CSAT_Score
INTO Fact_Support_Tickets
FROM raw_support_tickets;
GO

WITH Customer_Metrics AS (
    SELECT 
        c.Customer_ID,
        c.Is_Churned,
        COUNT(CASE WHEN t.Status = 'Failed' THEN 1 END) AS Failed_Tx_Count,
        ISNULL(AVG(s.Resolution_Hours), 0) AS Avg_Res_Hours
    FROM Dim_Customers c
    LEFT JOIN Fact_Transactions t ON c.Customer_ID = t.Customer_ID
    LEFT JOIN Fact_Support_Tickets s ON c.Customer_ID = s.Customer_ID
    GROUP BY c.Customer_ID, c.Is_Churned
),
Risk_Segments AS (
    SELECT 
        Customer_ID,
        Is_Churned,
        CASE 
            WHEN Failed_Tx_Count >= 2 AND Avg_Res_Hours > 24 THEN '1. High Risk (2+ Fails & Slow Support >24h)'
            WHEN Failed_Tx_Count >= 2 AND Avg_Res_Hours <= 24 THEN '2. Medium Risk (2+ Fails & Fast Support)'
            ELSE '3. Low Risk (Normal Usage)'
        END AS Risk_Segment
    FROM Customer_Metrics
)
SELECT 
    Risk_Segment,
    COUNT(*) AS Total_Customers,
    SUM(Is_Churned) AS Churned_Customers,
    CAST(ROUND(100.0 * SUM(Is_Churned) / COUNT(*), 2) AS DECIMAL(5,2)) AS Churn_Rate_Pct
FROM Risk_Segments
GROUP BY Risk_Segment
ORDER BY Risk_Segment;