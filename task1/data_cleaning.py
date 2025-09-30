import pandas as pd
import re

def validate_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, str(email)) is not None

def clean_leads_data(input_file, output_file):
    try:
        # Read CSV file with error handling
        print("📖 Reading CSV file...")
        df = pd.read_csv(input_file)
        print(f"✅ Original data: {len(df)} records")
        print(f"📊 Columns found: {list(df.columns)}")
        
        # Check if email column exists
        if 'email' not in df.columns:
            print("❌ ERROR: 'email' column not found!")
            return None
        
        # Remove duplicate entries
        print("🔄 Removing duplicates...")
        df = df.drop_duplicates()
        print(f"✅ After removing duplicates: {len(df)} records")
        
        # Validate emails and filter valid ones
        print("📧 Validating emails...")
        valid_emails = df['email'].apply(validate_email)
        df_clean = df[valid_emails]
        print(f"✅ After email validation: {len(df_clean)} records")
        
        # Show removed invalid emails
        invalid_count = len(df) - len(df_clean)
        if invalid_count > 0:
            print(f"🚫 Removed {invalid_count} invalid emails")
        
        # Save clean data
        df_clean.to_csv(output_file, index=False)
        print(f"💾 Clean data saved to: {output_file}")
        
        # Show sample of clean data
        print("\n📋 Sample of clean data:")
        print(df_clean.head())
        
        return df_clean
        
    except Exception as e:
        print(f"❌ Error: {e}")
        print("🔧 Please check your CSV file format")
        return None

if __name__ == "__main__":
    clean_leads_data('company_leads.csv', 'clean_customers.csv')