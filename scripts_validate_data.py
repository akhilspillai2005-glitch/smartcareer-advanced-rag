import argparse, json
from pathlib import Path
import pandas as pd
parser=argparse.ArgumentParser()
parser.add_argument('csv'); parser.add_argument('--output',default='data/private')
a=parser.parse_args(); out=Path(a.output); out.mkdir(parents=True,exist_ok=True)
d=pd.read_csv(a.csv); before=len(d); d=d.drop_duplicates().copy()
report={'input_rows':before,'exact_duplicates_removed':before-len(d),'remaining_rows':len(d),'duplicate_student_ids':int(d.student_id.duplicated().sum()),'missing':d.isna().sum().to_dict(),'range_flags':{}}
# Assumptions must be confirmed. Flag, never silently clamp or impute.
for c in d.columns:
 if c=='cgpa' or (c.endswith('_score') and c not in ['career_readiness_score','career_match_score','skill_gap_score']):
  values=pd.to_numeric(d[c],errors='coerce'); limit=10 if c=='cgpa' else 100
  report['range_flags'][c]=int(((values<0)|(values>limit)).sum())
d.to_csv(out/'deduplicated_unvalidated.csv',index=False)
(out/'validation_report.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report,indent=2))
