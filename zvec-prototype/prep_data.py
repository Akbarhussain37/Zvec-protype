import csv
import json
import os

CSV_PATH = '../Policy_Compliance_Dataset_Updated.csv'
OUT_JSON = 'data.json'

def create_sample_data():
    questions_and_answers = []
    
    if not os.path.exists(CSV_PATH):
        print(f"File {CSV_PATH} not found!")
        return
        
    with open(CSV_PATH, 'r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader):
            name = row.get('Name', 'Unknown')
            month = row.get('Month', 'Unknown')
            working_days = row.get('Working_Days', '0')
            target = row.get('Target_Sales', '0')
            actual = row.get('Actual_Sales', '0')
            cs_score = row.get('Customer_Satisfaction_Score', '0')
            compliance = row.get('Policy_Compliance', 'Unknown')
            reason = row.get('Non_Compliance_Reason', '')
            
            # Convert row into natural language
            text = (f"Employee {name} in the month of {month} had {working_days} working days. "
                    f"Their target sales were {target} and they achieved actual sales of {actual}. "
                    f"Their customer satisfaction score is {cs_score}. "
                    f"Policy compliance status is {compliance}.")
            if reason and compliance.lower() == 'no':
                text += f" The reason for non-compliance is: {reason}."
                
            questions_and_answers.append({
                "id": f"doc_{i}",
                "question": f"What are the performance and compliance details for {name}?",
                "answer": text,
                "metadata": {
                    "employee_id": row.get("Employee_ID", ""),
                    "category": "HR Policy"
                }
            })
            
    with open(OUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(questions_and_answers, f, indent=4)
        
    print(f"Successfully generated {len(questions_and_answers)} sample Q&A pairs in {OUT_JSON}.")

if __name__ == '__main__':
    create_sample_data()
