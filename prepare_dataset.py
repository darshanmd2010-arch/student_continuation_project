import pandas as pd
from pathlib import Path

base_dir = Path(r"C:\Users\saiya\.gemini\antigravity\scratch\student_continuation_project")
data_csv = base_dir / "dataset" / "data.csv"

raw = pd.read_csv(data_csv, sep=';')
raw.columns = [c.strip() for c in raw.columns]

df = pd.DataFrame()
df['Marital status'] = raw['Marital status']
df['Application mode'] = raw['Application mode']
df['Application order'] = raw['Application order']
df['Course'] = raw['Course']
df['Daytime/evening attendance'] = raw['Daytime/evening attendance']
df['Previous qualification'] = raw['Previous qualification']
df['Nationality'] = raw['Nacionality']
df["Mother's qualification"] = raw["Mother's qualification"]
df["Father's qualification"] = raw["Father's qualification"]
df["Mother's occupation"] = raw["Mother's occupation"]
df["Father's occupation"] = raw["Father's occupation"]
df['Displaced'] = raw['Displaced']
df['Educational special needs'] = raw['Educational special needs']
df['Debtor'] = raw['Debtor']
df['Tuition fees up to date'] = raw['Tuition fees up to date']
df['Gender'] = raw['Gender']
df['Scholarship holder'] = raw['Scholarship holder']
df['Age at enrollment'] = raw['Age at enrollment']
df['International'] = raw['International']
df['Curricular units credited'] = raw['Curricular units 1st sem (credited)'] + raw['Curricular units 2nd sem (credited)']
df['Curricular units enrolled'] = raw['Curricular units 1st sem (enrolled)'] + raw['Curricular units 2nd sem (enrolled)']
df['Curricular units evaluations'] = raw['Curricular units 1st sem (evaluations)'] + raw['Curricular units 2nd sem (evaluations)']
df['Curricular units approved'] = raw['Curricular units 1st sem (approved)'] + raw['Curricular units 2nd sem (approved)']
df['Curricular units grade'] = ((raw['Curricular units 1st sem (grade)'] + raw['Curricular units 2nd sem (grade)']) / 2.0).round(2)
df['Unemployment rate'] = raw['Unemployment rate']
df['Inflation rate'] = raw['Inflation rate']
df['GDP'] = raw['GDP']
df['Target'] = raw['Target']

dest = base_dir / "dataset" / "historical_student_data.csv"
df.to_csv(dest, index=False)
print("Successfully saved historical_student_data.csv with shape:", df.shape)
print("Columns:", list(df.columns))
print("Target distribution:\n", df['Target'].value_counts())
