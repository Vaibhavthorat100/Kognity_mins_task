import smtplib
import pandas as pd
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from datetime import datetime

# Email templates
EMAIL_TEMPLATES = {
    "welcome": {
        "subject": "Welcome to Our Service!",
        "body": """
Hello {name},

Welcome to our service! We're excited to have you on board.

Thank you for choosing us.

Best regards,
Team Kogniti Minds
"""
    },
    "thank_you": {
        "subject": "Thank You for Your Interest!",
        "body": """
Dear {name},

Thank you for your interest in our services. We appreciate your time and look forward to assisting you.

Feel free to reach out if you have any questions.

Best regards,
Team Kogniti Minds
"""
    }
}

class EmailAutomation:
    def __init__(self, smtp_server, smtp_port, sender_email, sender_password):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.log_file = "email_log.txt"
        
    def send_email(self, receiver_email, receiver_name, template_type):
        """Send email to a single recipient"""
        try:
            # Create message
            message = MIMEMultipart()
            message["From"] = self.sender_email
            message["To"] = receiver_email
            message["Subject"] = EMAIL_TEMPLATES[template_type]["subject"]
            
            # Create email body
            body = EMAIL_TEMPLATES[template_type]["body"].format(name=receiver_name)
            message.attach(MIMEText(body, "plain"))
            
            # Connect to server and send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()  # Secure connection
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
            
            # Log successful email
            self.log_email(receiver_email, receiver_name, template_type, "SUCCESS")
            print(f"✅ Email sent to {receiver_name} ({receiver_email})")
            return True
            
        except Exception as e:
            # Log failed email
            self.log_email(receiver_email, receiver_name, template_type, f"FAILED: {str(e)}")
            print(f"❌ Failed to send email to {receiver_name}: {str(e)}")
            return False
    
    def send_bulk_emails(self, csv_file, template_type="welcome"):
        """Send bulk emails to all customers in CSV file"""
        try:
            # Read clean customers data
            df = pd.read_csv(csv_file)
            print(f"📧 Sending {template_type} emails to {len(df)} customers...")
            
            success_count = 0
            failure_count = 0
            
            for index, row in df.iterrows():
                success = self.send_email(
                    row['email'], 
                    row['name'], 
                    template_type
                )
                
                if success:
                    success_count += 1
                else:
                    failure_count += 1
            
            print(f"\n📊 Email Summary:")
            print(f"   ✅ Successful: {success_count}")
            print(f"   ❌ Failed: {failure_count}")
            print(f"   📝 Log saved to: {self.log_file}")
            
        except Exception as e:
            print(f"❌ Error in bulk email sending: {str(e)}")
    
    def log_email(self, receiver_email, receiver_name, template_type, status):
        """Log email sending details"""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} | {template_type} | {receiver_name} | {receiver_email} | {status}\n"
        
        with open(self.log_file, "a", encoding="utf-8") as log_file:
            log_file.write(log_entry)

# Demo function for testing (without actual email sending)
def demo_email_automation():
    """Demo function that shows how it works without sending actual emails"""
    print("🚀 Email Automation System - Demo Mode")
    print("=" * 50)
    
    # Read clean customers data
    try:
        df = pd.read_csv("../task1/clean_customers.csv")
        print(f"📋 Found {len(df)} customers in clean_customers.csv")
        
        # Create demo log
        email_log = []
        for index, row in df.iterrows():
            log_entry = {
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "template": "welcome",
                "name": row['name'],
                "email": row['email'],
                "status": "DEMO_SUCCESS"
            }
            email_log.append(log_entry)
            print(f"✅ [DEMO] Email would be sent to: {row['name']} ({row['email']})")
        
        # Save demo log
        demo_log_df = pd.DataFrame(email_log)
        demo_log_df.to_csv("email_demo_log.csv", index=False)
        print(f"\n📝 Demo log saved to: email_demo_log.csv")
        
        # Show email templates
        print("\n📧 Available Email Templates:")
        for template_name, template in EMAIL_TEMPLATES.items():
            print(f"   📨 {template_name}: {template['subject']}")
        
        print("\n💡 Note: To send actual emails, update SMTP settings in the script")
        print("   Example SMTP settings for Gmail:")
        print("   - SMTP Server: smtp.gmail.com")
        print("   - Port: 587")
        print("   - Use App Password instead of regular password")
        
    except Exception as e:
        print(f"❌ Error in demo: {str(e)}")

if __name__ == "__main__":
    # For actual email sending, update these credentials:
    # email_system = EmailAutomation(
    #     smtp_server="smtp.gmail.com",
    #     smtp_port=587,
    #     sender_email="your_email@gmail.com",
    #     sender_password="your_app_password"
    # )
    # email_system.send_bulk_emails("../task1/clean_customers.csv", "welcome")
    
    # Run demo version
    demo_email_automation()