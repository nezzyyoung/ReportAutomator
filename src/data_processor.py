"""
Data Processor for Report Automator
Handles data loading, processing, and analysis
"""

import pandas as pd
import numpy as np
import logging
import os
from datetime import datetime, timedelta
from typing import Dict, Any, Optional

logger = logging.getLogger(__name__)

class DataProcessor:
    def __init__(self):
        """Initialize the data processor"""
        self.data_cache = {}
    
    def get_client_data(self, client_id: str) -> Dict[str, Any]:
        """Get processed data for a specific client"""
        try:
            # For demo purposes, we'll generate sample data
            # In a real scenario, you'd load from databases, APIs, or files
            
            if client_id == "boss":
                return self._generate_executive_summary_data()
            else:
                return self._generate_client_report_data(client_id)
                
        except Exception as e:
            logger.error(f"Error processing data for {client_id}: {str(e)}")
            return {}
    
    def _generate_executive_summary_data(self) -> Dict[str, Any]:
        """Generate executive summary data for boss reports"""
        # Simulate company performance data
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='D')
        
        # Generate realistic business metrics
        np.random.seed(42)  # For consistent demo data
        
        revenue_data = {
            'Date': dates,
            'Revenue': np.random.normal(50000, 10000, len(dates)).cumsum(),
            'Expenses': np.random.normal(35000, 8000, len(dates)).cumsum(),
            'Customers': np.random.poisson(100, len(dates)).cumsum(),
            'Orders': np.random.poisson(150, len(dates)).cumsum()
        }
        
        df = pd.DataFrame(revenue_data)
        df['Profit'] = df['Revenue'] - df['Expenses']
        df['Profit_Margin'] = (df['Profit'] / df['Revenue']) * 100
        
        # Calculate key metrics
        current_month = datetime.now().month
        current_year = datetime.now().year
        
        # Monthly summary
        monthly_data = df.groupby([df['Date'].dt.year, df['Date'].dt.month]).agg({
            'Revenue': 'sum',
            'Expenses': 'sum',
            'Profit': 'sum',
            'Customers': 'max',
            'Orders': 'sum'
        }).reset_index()
        
        # Latest metrics
        latest_data = df.iloc[-30:]  # Last 30 days
        
        return {
            'summary_metrics': {
                'total_revenue': float(df['Revenue'].iloc[-1]),
                'total_profit': float(df['Profit'].iloc[-1]),
                'total_customers': int(df['Customers'].iloc[-1]),
                'total_orders': int(df['Orders'].iloc[-1]),
                'profit_margin': float(df['Profit_Margin'].iloc[-1]),
                'monthly_growth': self._calculate_growth_rate(monthly_data['Revenue'].tolist()),
                'customer_growth': self._calculate_growth_rate(monthly_data['Customers'].tolist())
            },
            'time_series_data': df.to_dict('records'),
            'monthly_summary': monthly_data.to_dict('records'),
            'recent_performance': latest_data.to_dict('records'),
            'report_period': f"{dates[0].strftime('%Y-%m-%d')} to {dates[-1].strftime('%Y-%m-%d')}",
            'generated_at': datetime.now().isoformat()
        }
    
    def _generate_client_report_data(self, client_id: str) -> Dict[str, Any]:
        """Generate client-specific report data"""
        # Simulate client performance data
        dates = pd.date_range(start='2024-01-01', end='2024-12-31', freq='W')
        
        np.random.seed(hash(client_id) % 1000)  # Client-specific seed
        
        performance_data = {
            'Week': dates,
            'Sales': np.random.normal(10000, 2000, len(dates)),
            'Conversion_Rate': np.random.normal(0.05, 0.01, len(dates)),
            'Website_Visits': np.random.poisson(5000, len(dates)),
            'Customer_Satisfaction': np.random.normal(4.2, 0.3, len(dates)),
            'Support_Tickets': np.random.poisson(25, len(dates))
        }
        
        df = pd.DataFrame(performance_data)
        df['Revenue_Per_Visit'] = df['Sales'] / df['Website_Visits']
        
        # Calculate trends
        recent_weeks = df.tail(4)  # Last 4 weeks
        previous_weeks = df.iloc[-8:-4]  # Previous 4 weeks
        
        return {
            'client_metrics': {
                'avg_weekly_sales': float(df['Sales'].mean()),
                'avg_conversion_rate': float(df['Conversion_Rate'].mean()),
                'avg_satisfaction': float(df['Customer_Satisfaction'].mean()),
                'total_visits': int(df['Website_Visits'].sum()),
                'total_tickets': int(df['Support_Tickets'].sum()),
                'revenue_per_visit': float(df['Revenue_Per_Visit'].mean())
            },
            'trends': {
                'sales_trend': self._calculate_trend(recent_weeks['Sales'], previous_weeks['Sales']),
                'conversion_trend': self._calculate_trend(recent_weeks['Conversion_Rate'], previous_weeks['Conversion_Rate']),
                'satisfaction_trend': self._calculate_trend(recent_weeks['Customer_Satisfaction'], previous_weeks['Customer_Satisfaction'])
            },
            'weekly_data': df.to_dict('records'),
            'recent_performance': recent_weeks.to_dict('records'),
            'report_period': f"{dates[0].strftime('%Y-%m-%d')} to {dates[-1].strftime('%Y-%m-%d')}",
            'client_id': client_id,
            'generated_at': datetime.now().isoformat()
        }
    
    def _calculate_growth_rate(self, values: list) -> float:
        """Calculate growth rate between first and last values"""
        if len(values) < 2:
            return 0.0
        return ((values[-1] - values[0]) / values[0]) * 100
    
    def _calculate_trend(self, recent_data, previous_data) -> Dict[str, Any]:
        """Calculate trend between two periods"""
        recent_avg = recent_data.mean()
        previous_avg = previous_data.mean()
        
        if previous_avg == 0:
            change_percent = 0
        else:
            change_percent = ((recent_avg - previous_avg) / previous_avg) * 100
        
        return {
            'current_value': float(recent_avg),
            'previous_value': float(previous_avg),
            'change_percent': float(change_percent),
            'direction': 'up' if change_percent > 0 else 'down' if change_percent < 0 else 'stable'
        }
    
    def load_excel_data(self, file_path: str) -> Optional[pd.DataFrame]:
        """Load data from Excel file"""
        try:
            if os.path.exists(file_path):
                return pd.read_excel(file_path)
            else:
                logger.warning(f"Data file not found: {file_path}")
                return None
        except Exception as e:
            logger.error(f"Error loading Excel file {file_path}: {str(e)}")
            return None
    
    def load_csv_data(self, file_path: str) -> Optional[pd.DataFrame]:
        """Load data from CSV file"""
        try:
            if os.path.exists(file_path):
                return pd.read_csv(file_path)
            else:
                logger.warning(f"Data file not found: {file_path}")
                return None
        except Exception as e:
            logger.error(f"Error loading CSV file {file_path}: {str(e)}")
            return None
    
    def export_data_to_excel(self, data: Dict[str, Any], output_path: str):
        """Export processed data to Excel file"""
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Export different data sheets
                for sheet_name, sheet_data in data.items():
                    if isinstance(sheet_data, list) and sheet_data:
                        df = pd.DataFrame(sheet_data)
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
                    elif isinstance(sheet_data, dict):
                        # Convert dict to DataFrame
                        df = pd.DataFrame([sheet_data])
                        df.to_excel(writer, sheet_name=sheet_name, index=False)
            
            logger.info(f"Data exported to: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Error exporting data to Excel: {str(e)}")
            return False
