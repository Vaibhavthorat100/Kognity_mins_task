import pandas as pd
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from datetime import datetime
import os

def generate_sample_sales_data():
    """Generate sample sales data for testing"""
    sample_data = {
        'date': ['2024-01-15', '2024-01-16', '2024-01-17', '2024-01-18', '2024-01-19', 
                '2024-02-10', '2024-02-15', '2024-02-20', '2024-03-05', '2024-03-10'],
        'customer_id': [101, 102, 103, 101, 104, 105, 102, 106, 107, 101],
        'customer_name': ['John Doe', 'Jane Smith', 'Bob Johnson', 'John Doe', 'Alice Brown', 
                         'Mike Wilson', 'Jane Smith', 'Sarah Davis', 'Tom Miller', 'John Doe'],
        'product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor', 'Headphones', 
                   'Tablet', 'Webcam', 'Speaker', 'Printer', 'Software'],
        'amount': [50000, 1500, 2500, 15000, 3000, 35000, 4000, 5000, 12000, 8000],
        'quantity': [1, 2, 1, 1, 1, 1, 1, 2, 1, 1]
    }
    
    df = pd.DataFrame(sample_data)
    df.to_csv('sales_data.csv', index=False)
    print("✅ Sample sales_data.csv generated!")
    return df

class SalesAnalyzer:
    def __init__(self, sales_data_file):
        self.sales_data_file = sales_data_file
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load sales data from CSV"""
        try:
            self.df = pd.read_csv(self.sales_data_file)
            self.df['date'] = pd.to_datetime(self.df['date'])
            print(f"✅ Sales data loaded: {len(self.df)} records")
        except FileNotFoundError:
            print("❌ sales_data.csv not found. Generating sample data...")
            self.df = generate_sample_sales_data()
            self.df['date'] = pd.to_datetime(self.df['date'])
    
    def calculate_total_revenue(self):
        """Calculate total revenue"""
        total_revenue = self.df['amount'].sum()
        print(f"💰 Total Revenue: ₹{total_revenue:,.2f}")
        return total_revenue
    
    def calculate_monthly_revenue(self):
        """Calculate monthly revenue trend"""
        monthly_revenue = self.df.groupby(self.df['date'].dt.to_period('M'))['amount'].sum()
        print("\n📈 Monthly Revenue Trend:")
        for month, revenue in monthly_revenue.items():
            print(f"   {month}: ₹{revenue:,.2f}")
        return monthly_revenue
    
    def find_top_customers(self, top_n=5):
        """Find top N customers by revenue"""
        top_customers = self.df.groupby('customer_name')['amount'].sum().nlargest(top_n)
        print(f"\n🏆 Top {top_n} Customers:")
        for i, (customer, revenue) in enumerate(top_customers.items(), 1):
            print(f"   {i}. {customer}: ₹{revenue:,.2f}")
        return top_customers
    
    def generate_excel_report(self):
        """Generate comprehensive Excel report"""
        try:
            with pd.ExcelWriter('sales_report.xlsx', engine='openpyxl') as writer:
                # Summary sheet
                summary_data = {
                    'Metric': ['Total Revenue', 'Total Transactions', 'Unique Customers', 
                              'Average Transaction', 'Date Range', 'Report Generated'],
                    'Value': [
                        f"₹{self.df['amount'].sum():,.2f}",
                        len(self.df),
                        self.df['customer_name'].nunique(),
                        f"₹{self.df['amount'].mean():,.2f}",
                        f"{self.df['date'].min().date()} to {self.df['date'].max().date()}",
                        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    ]
                }
                pd.DataFrame(summary_data).to_excel(writer, sheet_name='Summary', index=False)
                
                # Monthly revenue sheet
                monthly_data = self.calculate_monthly_revenue().reset_index()
                monthly_data.columns = ['Month', 'Revenue']
                monthly_data['Revenue'] = monthly_data['Revenue'].apply(lambda x: f"₹{x:,.2f}")
                monthly_data.to_excel(writer, sheet_name='Monthly Revenue', index=False)
                
                # Top customers sheet
                top_customers_data = self.find_top_customers().reset_index()
                top_customers_data.columns = ['Customer', 'Total Revenue']
                top_customers_data['Total Revenue'] = top_customers_data['Total Revenue'].apply(lambda x: f"₹{x:,.2f}")
                top_customers_data.to_excel(writer, sheet_name='Top Customers', index=False)
                
                # Raw data sheet
                self.df.to_excel(writer, sheet_name='Raw Data', index=False)
            
            print("✅ Excel report generated: sales_report.xlsx")
            
        except Exception as e:
            print(f"❌ Error generating Excel report: {e}")
    
    def generate_pdf_report(self):
        """Generate PDF report"""
        try:
            pdf_file = "sales_analysis_report.pdf"
            c = canvas.Canvas(pdf_file, pagesize=letter)
            
            # Title
            c.setFont("Helvetica-Bold", 16)
            c.drawString(100, 750, "Sales Analysis Report")
            c.setFont("Helvetica", 10)
            c.drawString(100, 730, f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            
            # Summary
            c.setFont("Helvetica-Bold", 12)
            c.drawString(100, 700, "Summary")
            c.setFont("Helvetica", 10)
            
            total_revenue = self.df['amount'].sum()
            total_transactions = len(self.df)
            unique_customers = self.df['customer_name'].nunique()
            
            c.drawString(100, 680, f"Total Revenue: ₹{total_revenue:,.2f}")
            c.drawString(100, 660, f"Total Transactions: {total_transactions}")
            c.drawString(100, 640, f"Unique Customers: {unique_customers}")
            c.drawString(100, 620, f"Date Range: {self.df['date'].min().date()} to {self.df['date'].max().date()}")
            
            # Top Customers
            c.setFont("Helvetica-Bold", 12)
            c.drawString(100, 580, "Top 5 Customers:")
            c.setFont("Helvetica", 10)
            
            top_customers = self.find_top_customers(5)
            y_position = 560
            for i, (customer, revenue) in enumerate(top_customers.items(), 1):
                c.drawString(120, y_position, f"{i}. {customer}: ₹{revenue:,.2f}")
                y_position -= 20
            
            c.save()
            print(f"✅ PDF report generated: {pdf_file}")
            
        except Exception as e:
            print(f"❌ Error generating PDF report: {e}")

def main():
    print("📊 Sales Analyzer System")
    print("=" * 50)
    
    # Initialize analyzer
    analyzer = SalesAnalyzer('sales_data.csv')
    
    # Perform analysis
    print("\n" + "="*30)
    print("ANALYSIS RESULTS")
    print("="*30)
    
    analyzer.calculate_total_revenue()
    analyzer.calculate_monthly_revenue()
    analyzer.find_top_customers()
    
    print("\n" + "="*30)
    print("GENERATING REPORTS")
    print("="*30)
    
    # Generate reports
    analyzer.generate_excel_report()
    analyzer.generate_pdf_report()
    
    print("\n🎉 Sales Analysis Completed!")
    print("📁 Generated Files:")
    print("   ✅ sales_report.xlsx")
    print("   ✅ sales_analysis_report.pdf")

if __name__ == "__main__":
    main()