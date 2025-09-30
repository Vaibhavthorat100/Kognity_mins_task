import pandas as pd
import sqlite3
import matplotlib.pyplot as plt
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

class KognitiMindsCRM:
    def __init__(self, db_name='crm_database.db'):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with required tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create leads table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT,
                source TEXT,
                created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                status TEXT DEFAULT 'New'
            )
        ''')
        
        # Create sales table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lead_id INTEGER,
                product TEXT,
                amount REAL,
                quantity INTEGER,
                sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (lead_id) REFERENCES leads (id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ CRM Database initialized successfully!")
    
    def add_new_lead(self):
        """Add a new lead to the system"""
        print("\n➕ ADD NEW LEAD")
        print("-" * 30)
        
        name = input("Name: ")
        email = input("Email: ")
        phone = input("Phone: ")
        source = input("Source (Website/Referral/Social Media/Event): ")
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO leads (name, email, phone, source)
                VALUES (?, ?, ?, ?)
            ''', (name, email, phone, source))
            
            conn.commit()
            print("✅ Lead added successfully!")
            
        except sqlite3.IntegrityError:
            print("❌ Error: Email already exists!")
        finally:
            conn.close()
    
    def list_existing_leads(self):
        """List all existing leads"""
        print("\n📋 EXISTING LEADS")
        print("-" * 50)
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, email, phone, source, created_date, status 
            FROM leads 
            ORDER BY created_date DESC
        ''')
        
        leads = cursor.fetchall()
        
        if not leads:
            print("No leads found!")
            return
        
        print(f"{'ID':<3} {'Name':<15} {'Email':<20} {'Phone':<12} {'Source':<12} {'Status':<8}")
        print("-" * 80)
        
        for lead in leads:
            print(f"{lead[0]:<3} {lead[1]:<15} {lead[2]:<20} {lead[3]:<12} {lead[4]:<12} {lead[6]:<8}")
        
        conn.close()
        print(f"\nTotal leads: {len(leads)}")
    
    def record_sales_data(self):
        """Record new sales data"""
        print("\n💰 RECORD SALES DATA")
        print("-" * 30)
        
        # Show existing leads
        self.list_existing_leads()
        
        try:
            lead_id = int(input("\nEnter Lead ID: "))
            product = input("Product: ")
            amount = float(input("Amount: "))
            quantity = int(input("Quantity: "))
            
            conn = sqlite3.connect(self.db_name)
            cursor = conn.cursor()
            
            # Verify lead exists
            cursor.execute('SELECT id FROM leads WHERE id = ?', (lead_id,))
            if not cursor.fetchone():
                print("❌ Error: Lead ID not found!")
                return
            
            # Insert sales data
            cursor.execute('''
                INSERT INTO sales (lead_id, product, amount, quantity)
                VALUES (?, ?, ?, ?)
            ''', (lead_id, product, amount, quantity))
            
            # Update lead status
            cursor.execute('''
                UPDATE leads SET status = 'Customer' WHERE id = ?
            ''', (lead_id,))
            
            conn.commit()
            conn.close()
            
            print("✅ Sales data recorded successfully!")
            
        except ValueError:
            print("❌ Error: Please enter valid numbers!")
    
    def generate_weekly_reports(self):
        """Generate weekly reports in Excel, PDF with graphs"""
        print("\n📊 GENERATING WEEKLY REPORTS")
        print("-" * 40)
        
        conn = sqlite3.connect(self.db_name)
        
        # Calculate date range (last 7 days)
        end_date = datetime.now()
        start_date = end_date - timedelta(days=7)
        
        # Weekly leads report
        leads_query = '''
            SELECT * FROM leads 
            WHERE created_date BETWEEN ? AND ?
        '''
        leads_df = pd.read_sql_query(leads_query, conn, params=[start_date, end_date])
        
        # Weekly sales report
        sales_query = '''
            SELECT s.*, l.name, l.email 
            FROM sales s 
            JOIN leads l ON s.lead_id = l.id 
            WHERE s.sale_date BETWEEN ? AND ?
        '''
        sales_df = pd.read_sql_query(sales_query, conn, params=[start_date, end_date])
        
        conn.close()
        
        # Generate Excel Report
        self.generate_excel_report(leads_df, sales_df, start_date, end_date)
        
        # Generate PDF Report
        self.generate_pdf_report(leads_df, sales_df, start_date, end_date)
        
        # Generate Graphs
        self.generate_graphs(leads_df, sales_df)
        
        print("✅ Weekly reports generated successfully!")
    
    def generate_excel_report(self, leads_df, sales_df, start_date, end_date):
        """Generate Excel report"""
        try:
            with pd.ExcelWriter('weekly_report.xlsx', engine='openpyxl') as writer:
                # Summary sheet
                summary_data = {
                    'Metric': ['Report Period', 'Total Leads', 'Total Sales', 
                              'Total Revenue', 'Average Sale Value', 'Report Generated'],
                    'Value': [
                        f"{start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}",
                        len(leads_df),
                        len(sales_df),
                        f"₹{sales_df['amount'].sum():,.2f}" if not sales_df.empty else "₹0",
                        f"₹{sales_df['amount'].mean():,.2f}" if not sales_df.empty else "₹0",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ]
                }
                pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
                
                # Leads sheet
                if not leads_df.empty:
                    leads_df.to_excel(writer, sheet_name='Weekly Leads', index=False)
                
                # Sales sheet
                if not sales_df.empty:
                    sales_df.to_excel(writer, sheet_name='Weekly Sales', index=False)
            
            print("✅ Excel report: weekly_report.xlsx")
            
        except Exception as e:
            print(f"❌ Error generating Excel report: {e}")
    
    def generate_pdf_report(self, leads_df, sales_df, start_date, end_date):
        """Generate PDF report"""
        try:
            pdf_file = "weekly_report.pdf"
            c = canvas.Canvas(pdf_file, pagesize=letter)
            
            # Title
            c.setFont("Helvetica-Bold", 16)
            c.drawString(100, 750, "Kogniti Minds - Weekly CRM Report")
            c.setFont("Helvetica", 10)
            c.drawString(100, 730, f"Period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
            c.drawString(100, 715, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Summary
            c.setFont("Helvetica-Bold", 12)
            c.drawString(100, 680, "Weekly Summary")
            c.setFont("Helvetica", 10)
            
            c.drawString(100, 660, f"New Leads: {len(leads_df)}")
            c.drawString(100, 645, f"Total Sales: {len(sales_df)}")
            
            total_revenue = sales_df['amount'].sum() if not sales_df.empty else 0
            c.drawString(100, 630, f"Total Revenue: ₹{total_revenue:,.2f}")
            
            # Top performing sources
            if not leads_df.empty:
                c.setFont("Helvetica-Bold", 12)
                c.drawString(100, 600, "Lead Sources:")
                c.setFont("Helvetica", 10)
                
                source_counts = leads_df['source'].value_counts()
                y_position = 580
                for source, count in source_counts.items():
                    c.drawString(120, y_position, f"{source}: {count} leads")
                    y_position -= 15
            
            c.save()
            print("✅ PDF report: weekly_report.pdf")
            
        except Exception as e:
            print(f"❌ Error generating PDF report: {e}")
    
    def generate_graphs(self, leads_df, sales_df):
        """Generate visualization graphs"""
        try:
            plt.style.use('seaborn-v0_8')
            
            # Lead sources pie chart
            if not leads_df.empty:
                plt.figure(figsize=(8, 6))
                source_counts = leads_df['source'].value_counts()
                plt.pie(source_counts.values, labels=source_counts.index, autopct='%1.1f%%')
                plt.title('Lead Sources Distribution')
                plt.savefig('lead_sources_chart.png', dpi=300, bbox_inches='tight')
                plt.close()
            
            # Sales trend (if we have multiple days)
            if not sales_df.empty and 'sale_date' in sales_df.columns:
                sales_df['sale_date'] = pd.to_datetime(sales_df['sale_date'])
                daily_sales = sales_df.groupby(sales_df['sale_date'].dt.date)['amount'].sum()
                
                plt.figure(figsize=(10, 6))
                plt.plot(daily_sales.index, daily_sales.values, marker='o', linewidth=2)
                plt.title('Daily Sales Trend')
                plt.xlabel('Date')
                plt.ylabel('Revenue (₹)')
                plt.xticks(rotation=45)
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                plt.savefig('sales_trend_chart.png', dpi=300, bbox_inches='tight')
                plt.close()
            
            print("✅ Graphs: lead_sources_chart.png, sales_trend_chart.png")
            
        except Exception as e:
            print(f"❌ Error generating graphs: {e}")
    
    def send_bulk_emails(self):
        """Send bulk emails to stored customers"""
        print("\n📧 BULK EMAIL SYSTEM")
        print("-" * 30)
        
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Get all leads with emails
        cursor.execute('SELECT name, email FROM leads WHERE email IS NOT NULL')
        recipients = cursor.fetchall()
        conn.close()
        
        if not recipients:
            print("❌ No leads with email addresses found!")
            return
        
        print(f"📋 Found {len(recipients)} recipients")
        
        # Email template
        subject = "Update from Kogniti Minds"
        body_template = """
Hello {name},

This is a test email from Kogniti Minds CRM system.

Thank you for being part of our community!

Best regards,
Kogniti Minds Team
"""
        print("\n💡 DEMO MODE - Email preview:")
        print("=" * 40)
        
        for name, email in recipients[:3]:  # Show first 3 as demo
            personalized_body = body_template.format(name=name)
            print(f"To: {name} <{email}>")
            print(f"Subject: {subject}")
            print(f"Body: {personalized_body[:100]}...")
            print("-" * 40)
        
        print(f"\n📝 Total emails to be sent: {len(recipients)}")
        print("💡 To send actual emails, update the script with SMTP credentials")
        
        # Log the email activity
        with open('email_campaign_log.txt', 'w', encoding='utf-8') as log_file:
            log_file.write(f"Email Campaign - {datetime.now()}\n")
            log_file.write(f"Total recipients: {len(recipients)}\n")
            for name, email in recipients:
                log_file.write(f"Sent to: {name} <{email}>\n")
        
        print("✅ Email campaign log saved: email_campaign_log.txt")
    
    def show_menu(self):
        """Display main menu"""
        print("\n" + "=" * 50)
        print("🚀 KOGNITI MINDS CRM LITE")
        print("=" * 50)
        print("1. Add New Lead")
        print("2. List Existing Leads")
        print("3. Record Sales Data")
        print("4. Generate Weekly Reports")
        print("5. Send Bulk Emails")
        print("6. Exit")
        print("-" * 50)
    
    def run(self):
        """Main application loop"""
        print("🚀 Welcome to Kogniti Minds CRM Lite!")
        
        while True:
            self.show_menu()
            choice = input("\nEnter your choice (1-6): ")
            
            if choice == '1':
                self.add_new_lead()
            elif choice == '2':
                self.list_existing_leads()
            elif choice == '3':
                self.record_sales_data()
            elif choice == '4':
                self.generate_weekly_reports()
            elif choice == '5':
                self.send_bulk_emails()
            elif choice == '6':
                print("👋 Thank you for using Kogniti Minds CRM!")
                break
            else:
                print("❌ Invalid choice! Please try again.")
            
            input("\nPress Enter to continue...")

def main():
    """Main function"""
    crm = KognitiMindsCRM()
    crm.run()

if __name__ == "__main__":
    main()