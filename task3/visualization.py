import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import os

# Set style for better visuals
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class SalesVisualizer:
    def __init__(self, sales_data_file):
        self.sales_data_file = sales_data_file
        self.df = None
        self.load_data()
    
    def load_data(self):
        """Load sales data"""
        try:
            self.df = pd.read_csv(self.sales_data_file)
            self.df['date'] = pd.to_datetime(self.df['date'])
            self.df['month'] = self.df['date'].dt.to_period('M')
            print(f"✅ Data loaded for visualization: {len(self.df)} records")
        except Exception as e:
            print(f"❌ Error loading data: {e}")
    
    def create_monthly_revenue_chart(self):
        """Create monthly revenue line chart"""
        plt.figure(figsize=(12, 6))
        
        monthly_revenue = self.df.groupby(self.df['date'].dt.to_period('M'))['amount'].sum()
        
        plt.plot([str(month) for month in monthly_revenue.index], 
                monthly_revenue.values, marker='o', linewidth=2, markersize=8)
        
        plt.title('Monthly Revenue Trend', fontsize=16, fontweight='bold')
        plt.xlabel('Month', fontsize=12)
        plt.ylabel('Revenue (₹)', fontsize=12)
        plt.xticks(rotation=45)
        plt.grid(True, alpha=0.3)
        
        # Add value labels on points
        for i, v in enumerate(monthly_revenue.values):
            plt.text(i, v, f'₹{v:,.0f}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('monthly_revenue_trend.png', dpi=300, bbox_inches='tight')
        print("✅ Monthly revenue chart saved: monthly_revenue_trend.png")
        plt.show()
    
    def create_top_customers_bar_chart(self):
        """Create bar chart for top customers"""
        plt.figure(figsize=(10, 6))
        
        top_customers = self.df.groupby('customer_name')['amount'].sum().nlargest(5)
        
        bars = plt.bar(range(len(top_customers)), top_customers.values, color='skyblue', edgecolor='navy')
        
        plt.title('Top 5 Customers by Revenue', fontsize=16, fontweight='bold')
        plt.xlabel('Customers', fontsize=12)
        plt.ylabel('Revenue (₹)', fontsize=12)
        plt.xticks(range(len(top_customers)), [name[:15] + '...' if len(name) > 15 else name 
                                             for name in top_customers.index], rotation=45)
        
        # Add value labels on bars
        for bar, value in zip(bars, top_customers.values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                    f'₹{value:,.0f}', ha='center', va='bottom', fontweight='bold')
        
        plt.tight_layout()
        plt.savefig('top_customers_chart.png', dpi=300, bbox_inches='tight')
        print("✅ Top customers chart saved: top_customers_chart.png")
        plt.show()
    
    def create_product_sales_chart(self):
        """Create product sales visualization"""
        plt.figure(figsize=(10, 6))
        
        product_sales = self.df.groupby('product')['amount'].sum().sort_values(ascending=False)
        
        colors = plt.cm.Set3(range(len(product_sales)))
        bars = plt.bar(range(len(product_sales)), product_sales.values, color=colors, edgecolor='black')
        
        plt.title('Revenue by Product', fontsize=16, fontweight='bold')
        plt.xlabel('Products', fontsize=12)
        plt.ylabel('Revenue (₹)', fontsize=12)
        plt.xticks(range(len(product_sales)), 
                  [product[:10] + '...' if len(product) > 10 else product 
                   for product in product_sales.index], rotation=45)
        
        # Add value labels
        for bar, value in zip(bars, product_sales.values):
            plt.text(bar.get_x() + bar.get_width()/2, bar.get_height(), 
                    f'₹{value:,.0f}', ha='center', va='bottom', fontsize=9)
        
        plt.tight_layout()
        plt.savefig('product_sales_chart.png', dpi=300, bbox_inches='tight')
        print("✅ Product sales chart saved: product_sales_chart.png")
        plt.show()
    
    def create_dashboard(self):
        """Create all visualizations"""
        print("🎨 Creating Sales Dashboard...")
        self.create_monthly_revenue_chart()
        self.create_top_customers_bar_chart()
        self.create_product_sales_chart()
        print("🎉 Sales dashboard created successfully!")

def main():
    print("📊 Sales Data Visualization")
    print("=" * 40)
    
    visualizer = SalesVisualizer('sales_data.csv')
    visualizer.create_dashboard()

if __name__ == "__main__":
    main()