import pandas as pd
import pywhatkit
import time
from datetime import datetime, timedelta

def whatsapp_demo():
    """Demo function for WhatsApp automation"""
    print("📱 WhatsApp Automation - Demo Mode")
    print("=" * 40)
    
    try:
        # Read clean customers data
        df = pd.read_csv("../task1/clean_customers.csv")
        print(f"📋 Found {len(df)} customers")
        
        # WhatsApp message template
        message_template = """
Hello {name}! 

Thank you for your interest in our services. We're excited to connect with you!

Best regards,
Team Kogniti Minds
"""
        print("\n📝 Message Template:")
        print(message_template)
        
        # Demo - show what would be sent
        print("\n🎯 Demo - Messages that would be sent:")
        for index, row in df.iterrows():
            personalized_message = message_template.format(name=row['name'])
            print(f"\nTo: {row['name']} (Phone: {row['phone']})")
            print(f"Message: {personalized_message[:100]}...")
        
        print(f"\n💡 Note: To send actual WhatsApp messages:")
        print("1. Install pywhatkit: pip install pywhatkit")
        print("2. Make sure you're logged in to WhatsApp Web")
        print("3. Use: pywhatkit.sendwhatmsg_instantly(phone_no, message)")
        
        # Save message log
        log_data = []
        for index, row in df.iterrows():
            log_data.append({
                'name': row['name'],
                'phone': row['phone'],
                'message_sent': message_template.format(name=row['name'])[:100] + "...",
                'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'status': 'DEMO'
            })
        
        log_df = pd.DataFrame(log_data)
        log_df.to_csv('whatsapp_demo_log.csv', index=False)
        print(f"\n📝 Demo log saved to: whatsapp_demo_log.csv")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    whatsapp_demo()