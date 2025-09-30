# task1/excel_report.py
import pandas as pd
from datetime import datetime, timedelta

def generate_leads_report(clean_data_file, output_file):
    """Generate Excel report with daily/weekly leads count"""
    try:
        df = pd.read_csv(clean_data_file)
        
        # Convert date column to datetime (assuming 'date' column exists)
        if 'date' in df.columns:
            df['date'] = pd.to_datetime(df['date'])
            
            # Daily leads count
            daily_leads = df.groupby(df['date'].dt.date).size().reset_index()
            daily_leads.columns = ['Date', 'Daily Leads']
            
            # Weekly leads count
            weekly_leads = df.groupby(df['date'].dt.to_period('W')).size().reset_index()
            weekly_leads.columns = ['Week', 'Weekly Leads']
            
            # Unique customers count
            unique_customers = len(df['email'].unique())
            
            # Create Excel writer
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                daily_leads.to_excel(writer, sheet_name='Daily Leads', index=False)
                weekly_leads.to_excel(writer, sheet_name='Weekly Leads', index=False)
                
                # Summary sheet
                summary_data = {
                    'Metric': ['Total Leads', 'Unique Customers', 'Report Generated On'],
                    'Value': [len(df), unique_customers, datetime.now().strftime('%Y-%m-%d %H:%M:%S')]
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            print(f"Excel report generated: {output_file}")
            
        else:
            print("No 'date' column found in the data")
            
    except Exception as e:
        print(f"Error generating report: {e}")

# Example usage
if __name__ == "__main__":
    generate_leads_report('clean_customers.csv', 'leads_report.xlsx')