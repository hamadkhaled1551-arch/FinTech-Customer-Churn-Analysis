import pandas as pd
import numpy as np

# تثبيت العشوائية لضمان تكرار نفس النتائج
np.random.seed(42)

# ==========================================
# 1. توليد جدول العملاء (Customers - 5,000 عميل)
# ==========================================
n_customers = 5000
customer_ids = [f"CUST_{i:05d}" for i in range(1, n_customers + 1)]

# مدن بأخطاء تنسيق متعمدة (للتنظيف في SQL)
cities = ['Riyadh', 'Jeddah', 'Dammam', 'Makkah', 'Khobar', 'riyadh ', 'RYD', 'jeddah', np.nan]
city_probs = [0.35, 0.25, 0.15, 0.10, 0.05, 0.03, 0.02, 0.02, 0.03]

plans = ['Basic', 'Plus', 'Premium']
plan_probs = [0.55, 0.30, 0.15]

signup_dates = pd.to_datetime('2025-01-01') + pd.to_timedelta(
    np.random.randint(0, 500, size=n_customers), unit='D'
)

df_customers = pd.DataFrame({
    'Customer_ID': customer_ids,
    'Age': np.random.randint(18, 65, size=n_customers),
    'City': np.random.choice(cities, size=n_customers, p=city_probs),
    'Plan_Type': np.random.choice(plans, size=n_customers, p=plan_probs),
    'Signup_Date': signup_dates.strftime('%Y-%m-%d'),
    'Is_Churned': 0  # سيتم تحديثه بناءً على الأنماط الخفية أدناه
})

# ==========================================
# 2. توليد جدول العمليات المالية (Transactions - 45,000 عملية)
# ==========================================
n_tx = 45000
tx_customers = np.random.choice(customer_ids, size=n_tx)
tx_dates = pd.to_datetime('2026-01-01') + pd.to_timedelta(
    np.random.randint(0, 300, size=n_tx), unit='D'
)
tx_types = np.random.choice(
    ['Transfer', 'Bill Payment', 'POS Purchase', 'Online Shopping'],
    size=n_tx, p=[0.35, 0.20, 0.25, 0.20]
)
tx_amounts = np.round(np.random.lognormal(mean=4.8, sigma=1.1, size=n_tx), 2)
tx_status = np.random.choice(['Success', 'Failed'], size=n_tx, p=[0.91, 0.09])

df_transactions = pd.DataFrame({
    'Transaction_ID': [f"TX_{i:06d}" for i in range(1, n_tx + 1)],
    'Customer_ID': tx_customers,
    'Transaction_Date': tx_dates.strftime('%Y-%m-%d'),
    'Transaction_Type': tx_types,
    'Amount_SAR': tx_amounts,
    'Status': tx_status
})

# زرع أخطاء واقعية في العمليات (قيم مفقودة، شاذة، وتكرارات)
df_transactions.loc[np.random.choice(n_tx, 150, replace=False), 'Amount_SAR'] = np.nan
df_transactions.loc[np.random.choice(n_tx, 30, replace=False), 'Amount_SAR'] = -50.0  # قيم سالبة خاطئة
duplicates = df_transactions.sample(300, random_state=42)
df_transactions = pd.concat([df_transactions, duplicates], ignore_index=True)

# ==========================================
# 3. توليد جدول تذاكر الدعم الفني (Support Tickets - 8,000 تذكرة)
# ==========================================
n_tickets = 8000
# العملاء الذين لديهم عمليات فاشلة أكثر عرضة لفتح تذاكر دعم
failed_counts = df_transactions[df_transactions['Status'] == 'Failed']['Customer_ID'].value_counts()
high_fail_custs = failed_counts[failed_counts >= 2].index.tolist()

ticket_custs = np.concatenate([
    np.random.choice(high_fail_custs, size=int(n_tickets * 0.45)),
    np.random.choice(customer_ids, size=int(n_tickets * 0.55))
])

issue_types = np.random.choice(
    ['Payment Failed', 'Card Declined', 'App Crash', 'Account Verification', 'General Inquiry'],
    size=n_tickets, p=[0.35, 0.20, 0.15, 0.15, 0.15]
)

# تذاكر 'Payment Failed' تأخذ وقتاً أطول في الحل (نمط خفي)
resolution_hours = np.where(
    issue_types == 'Payment Failed',
    np.round(np.random.uniform(12, 72, size=n_tickets), 1),
    np.round(np.random.uniform(1, 30, size=n_tickets), 1)
)

csat_score = np.where(
    resolution_hours > 24,
    np.random.choice([1, 2, 3], size=n_tickets, p=[0.55, 0.30, 0.15]),
    np.random.choice([3, 4, 5], size=n_tickets, p=[0.15, 0.35, 0.50])
)

ticket_dates = pd.to_datetime('2026-01-01') + pd.to_timedelta(
    np.random.randint(0, 300, size=n_tickets), unit='D'
)

df_tickets = pd.DataFrame({
    'Ticket_ID': [f"TKT_{i:05d}" for i in range(1, n_tickets + 1)],
    'Customer_ID': ticket_custs,
    'Ticket_Date': ticket_dates.strftime('%Y-%m-%d'),
    'Issue_Category': issue_types,
    'Resolution_Hours': resolution_hours,
    'CSAT_Score': csat_score
})

# زرع قيم مفقودة في التقييم ومدة الحل
df_tickets.loc[np.random.choice(n_tickets, 400, replace=False), 'CSAT_Score'] = np.nan

# ==========================================
# 4. زرع "السبب الجذري" للتسرب (Hidden Churn Logic)
# ==========================================
# حساب عدد العمليات الفاشلة ومتوسط وقت حل التذاكر لكل عميل
cust_fails = df_transactions[df_transactions['Status'] == 'Failed'].groupby('Customer_ID').size()
cust_res_time = df_tickets.groupby('Customer_ID')['Resolution_Hours'].mean()

df_customers['Failed_Tx_Count'] = df_customers['Customer_ID'].map(cust_fails).fillna(0)
df_customers['Avg_Res_Hours'] = df_customers['Customer_ID'].map(cust_res_time).fillna(0)

# احتمالية التسرب الأساسية 8%
churn_prob = np.full(n_customers, 0.08)

# النمط الخفي 1: فشل عمليتين أو أكثر + تأخر الدعم أكثر من 24 ساعة => تسرب 72%
high_risk = (df_customers['Failed_Tx_Count'] >= 2) & (df_customers['Avg_Res_Hours'] > 24)
churn_prob[high_risk] = 0.72

# النمط الخفي 2: فشل عمليتين أو أكثر فقط => تسرب 30%
med_risk = (df_customers['Failed_Tx_Count'] >= 2) & (df_customers['Avg_Res_Hours'] <= 24)
churn_prob[med_risk] = 0.30

# تطبيق الاحتماليات وتحديد المغادرين
df_customers['Is_Churned'] = (np.random.rand(n_customers) < churn_prob).astype(int)

# حذف الأعمدة المساعدة قبل الحفظ (لكي نكتشفها بأنفسنا في SQL و Power BI!)
df_customers_raw = df_customers.drop(columns=['Failed_Tx_Count', 'Avg_Res_Hours'])

# ==========================================
# 5. حفظ الملفات الخام
# ==========================================
df_customers_raw.to_csv('raw_customers.csv', index=False)
df_transactions.to_csv('raw_transactions.csv', index=False)
df_tickets.to_csv('raw_support_tickets.csv', index=False)

print("تم توليد الملفات بنجاح!")
print(f"Customers: {len(df_customers_raw)} | Churn Rate: {df_customers_raw['Is_Churned'].mean()*100:.2f}%")
print(f"Transactions: {len(df_transactions)}")
print(f"Support Tickets: {len(df_tickets)}")