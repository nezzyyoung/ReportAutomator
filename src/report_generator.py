"""
Report Generator for Report Automator
Creates PDF, Excel, and HTML reports with charts and visualizations
"""

import os
import logging
from datetime import datetime
from typing import Dict, Any, Optional
import json

# Try importing required libraries
try:
    import matplotlib.pyplot as plt
    import seaborn as sns
    from reportlab.lib.pagesizes import letter, A4
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.lib import colors
    import pandas as pd
except ImportError as e:
    logging.warning(f"Some libraries not available: {e}")

logger = logging.getLogger(__name__)

class ReportGenerator:
    def __init__(self):
        """Initialize the report generator"""
        self.output_dir = "output"
        self.template_dir = "templates"
        self._ensure_directories()
        
        # Setup matplotlib style
        plt.style.use('seaborn-v0_8' if 'seaborn-v0_8' in plt.style.available else 'default')
    
    def _ensure_directories(self):
        """Ensure output and template directories exist"""
        for directory in [self.output_dir, self.template_dir]:
            if not os.path.exists(directory):
                os.makedirs(directory)
    
    def create_report(self, client_config: Dict, data: Dict[str, Any], report_type: str = 'pdf') -> Optional[str]:
        """Create a report based on type"""
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            client_name = client_config.get('name', 'Unknown Client').replace(' ', '_')
            
            if report_type.lower() == 'pdf':
                return self._create_pdf_report(client_config, data, timestamp)
            elif report_type.lower() == 'excel':
                return self._create_excel_report(client_config, data, timestamp)
            elif report_type.lower() == 'html':
                return self._create_html_report(client_config, data, timestamp)
            else:
                logger.error(f"Unsupported report type: {report_type}")
                return None
                
        except Exception as e:
            logger.error(f"Error creating {report_type} report: {str(e)}")
            return None
    
    def _create_pdf_report(self, client_config: Dict, data: Dict[str, Any], timestamp: str) -> str:
        """Create PDF report"""
        client_name = client_config.get('name', 'Unknown Client').replace(' ', '_')
        filename = f"{client_name}_report_{timestamp}.pdf"
        output_path = os.path.join(self.output_dir, filename)
        
        # Create PDF document
        doc = SimpleDocTemplate(output_path, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1  # Center alignment
        )
        
        story.append(Paragraph(f"Performance Report - {client_config.get('name', 'Client')}", title_style))
        story.append(Spacer(1, 12))
        
        # Report metadata
        story.append(Paragraph(f"<b>Report Period:</b> {data.get('report_period', 'N/A')}", styles['Normal']))
        story.append(Paragraph(f"<b>Generated:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Add metrics based on client type
        if 'summary_metrics' in data:
            self._add_executive_summary_to_pdf(story, data, styles)
        elif 'client_metrics' in data:
            self._add_client_metrics_to_pdf(story, data, styles)
        
        # Generate and add charts
        chart_path = self._create_charts(data, client_config.get('name', 'Client'))
        if chart_path and os.path.exists(chart_path):
            story.append(Spacer(1, 20))
            story.append(Paragraph("Performance Charts", styles['Heading2']))
            story.append(Spacer(1, 12))
            
            # Add chart image
            img = Image(chart_path, width=6*inch, height=4*inch)
            story.append(img)
        
        # Build PDF
        doc.build(story)
        logger.info(f"PDF report created: {output_path}")
        return output_path
    
    def _add_executive_summary_to_pdf(self, story, data: Dict, styles):
        """Add executive summary metrics to PDF"""
        story.append(Paragraph("Executive Summary", styles['Heading2']))
        story.append(Spacer(1, 12))
        
        metrics = data['summary_metrics']
        
        # Create metrics table
        table_data = [
            ['Metric', 'Value'],
            ['Total Revenue', f"${metrics.get('total_revenue', 0):,.2f}"],
            ['Total Profit', f"${metrics.get('total_profit', 0):,.2f}"],
            ['Profit Margin', f"{metrics.get('profit_margin', 0):.2f}%"],
            ['Total Customers', f"{metrics.get('total_customers', 0):,}"],
            ['Total Orders', f"{metrics.get('total_orders', 0):,}"],
            ['Monthly Growth', f"{metrics.get('monthly_growth', 0):.2f}%"],
            ['Customer Growth', f"{metrics.get('customer_growth', 0):.2f}%"]
        ]
        
        table = Table(table_data, colWidths=[3*inch, 2*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
    
    def _add_client_metrics_to_pdf(self, story, data: Dict, styles):
        """Add client metrics to PDF"""
        story.append(Paragraph("Performance Metrics", styles['Heading2']))
        story.append(Spacer(1, 12))
        
        metrics = data['client_metrics']
        trends = data.get('trends', {})
        
        # Create metrics table
        table_data = [
            ['Metric', 'Value', 'Trend'],
            ['Average Weekly Sales', f"${metrics.get('avg_weekly_sales', 0):,.2f}", 
             self._format_trend(trends.get('sales_trend', {}))],
            ['Conversion Rate', f"{metrics.get('avg_conversion_rate', 0)*100:.2f}%", 
             self._format_trend(trends.get('conversion_trend', {}))],
            ['Customer Satisfaction', f"{metrics.get('avg_satisfaction', 0):.2f}/5.0", 
             self._format_trend(trends.get('satisfaction_trend', {}))],
            ['Total Website Visits', f"{metrics.get('total_visits', 0):,}", ""],
            ['Support Tickets', f"{metrics.get('total_tickets', 0):,}", ""],
            ['Revenue per Visit', f"${metrics.get('revenue_per_visit', 0):.2f}", ""]
        ]
        
        table = Table(table_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black)
        ]))
        
        story.append(table)
        story.append(Spacer(1, 20))
    
    def _format_trend(self, trend_data: Dict) -> str:
        """Format trend data for display"""
        if not trend_data:
            return ""
        
        direction = trend_data.get('direction', 'stable')
        change = trend_data.get('change_percent', 0)
        
        if direction == 'up':
            return f"↗ +{change:.1f}%"
        elif direction == 'down':
            return f"↘ {change:.1f}%"
        else:
            return "→ Stable"
    
    def _create_excel_report(self, client_config: Dict, data: Dict[str, Any], timestamp: str) -> str:
        """Create Excel report"""
        client_name = client_config.get('name', 'Unknown Client').replace(' ', '_')
        filename = f"{client_name}_report_{timestamp}.xlsx"
        output_path = os.path.join(self.output_dir, filename)
        
        try:
            with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
                # Summary sheet
                if 'summary_metrics' in data:
                    summary_df = pd.DataFrame([data['summary_metrics']])
                    summary_df.to_excel(writer, sheet_name='Summary', index=False)
                elif 'client_metrics' in data:
                    metrics_df = pd.DataFrame([data['client_metrics']])
                    metrics_df.to_excel(writer, sheet_name='Metrics', index=False)
                
                # Time series data
                if 'time_series_data' in data:
                    ts_df = pd.DataFrame(data['time_series_data'])
                    ts_df.to_excel(writer, sheet_name='Time_Series', index=False)
                
                if 'weekly_data' in data:
                    weekly_df = pd.DataFrame(data['weekly_data'])
                    weekly_df.to_excel(writer, sheet_name='Weekly_Data', index=False)
                
                # Monthly summary for executive reports
                if 'monthly_summary' in data:
                    monthly_df = pd.DataFrame(data['monthly_summary'])
                    monthly_df.to_excel(writer, sheet_name='Monthly_Summary', index=False)
            
            logger.info(f"Excel report created: {output_path}")
            return output_path
            
        except Exception as e:
            logger.error(f"Error creating Excel report: {str(e)}")
            return None
    
    def _create_html_report(self, client_config: Dict, data: Dict[str, Any], timestamp: str) -> str:
        """Create HTML report"""
        client_name = client_config.get('name', 'Unknown Client').replace(' ', '_')
        filename = f"{client_name}_report_{timestamp}.html"
        output_path = os.path.join(self.output_dir, filename)
        
        # Simple HTML template
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Performance Report - {client_config.get('name', 'Client')}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; }}
                .header {{ text-align: center; margin-bottom: 30px; }}
                .metrics {{ margin: 20px 0; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
                th {{ background-color: #f2f2f2; }}
                .trend-up {{ color: green; }}
                .trend-down {{ color: red; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Performance Report - {client_config.get('name', 'Client')}</h1>
                <p><strong>Report Period:</strong> {data.get('report_period', 'N/A')}</p>
                <p><strong>Generated:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            </div>
            
            <div class="metrics">
                {self._generate_html_metrics(data)}
            </div>
        </body>
        </html>
        """
        
        with open(output_path, 'w') as f:
            f.write(html_content)
        
        logger.info(f"HTML report created: {output_path}")
        return output_path
    
    def _generate_html_metrics(self, data: Dict) -> str:
        """Generate HTML metrics table"""
        if 'summary_metrics' in data:
            metrics = data['summary_metrics']
            return f"""
            <h2>Executive Summary</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Total Revenue</td><td>${metrics.get('total_revenue', 0):,.2f}</td></tr>
                <tr><td>Total Profit</td><td>${metrics.get('total_profit', 0):,.2f}</td></tr>
                <tr><td>Profit Margin</td><td>{metrics.get('profit_margin', 0):.2f}%</td></tr>
                <tr><td>Total Customers</td><td>{metrics.get('total_customers', 0):,}</td></tr>
                <tr><td>Total Orders</td><td>{metrics.get('total_orders', 0):,}</td></tr>
                <tr><td>Monthly Growth</td><td>{metrics.get('monthly_growth', 0):.2f}%</td></tr>
            </table>
            """
        elif 'client_metrics' in data:
            metrics = data['client_metrics']
            return f"""
            <h2>Performance Metrics</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Average Weekly Sales</td><td>${metrics.get('avg_weekly_sales', 0):,.2f}</td></tr>
                <tr><td>Conversion Rate</td><td>{metrics.get('avg_conversion_rate', 0)*100:.2f}%</td></tr>
                <tr><td>Customer Satisfaction</td><td>{metrics.get('avg_satisfaction', 0):.2f}/5.0</td></tr>
                <tr><td>Total Website Visits</td><td>{metrics.get('total_visits', 0):,}</td></tr>
                <tr><td>Support Tickets</td><td>{metrics.get('total_tickets', 0):,}</td></tr>
            </table>
            """
        return "<p>No metrics available</p>"
    
    def _create_charts(self, data: Dict, client_name: str) -> Optional[str]:
        """Create charts for the report"""
        try:
            fig, axes = plt.subplots(2, 2, figsize=(12, 8))
            fig.suptitle(f'Performance Dashboard - {client_name}', fontsize=16)
            
            if 'time_series_data' in data:
                self._plot_executive_charts(data, axes)
            elif 'weekly_data' in data:
                self._plot_client_charts(data, axes)
            
            plt.tight_layout()
            
            # Save chart
            chart_filename = f"chart_{client_name.replace(' ', '_')}.png"
            chart_path = os.path.join(self.output_dir, chart_filename)
            plt.savefig(chart_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return chart_path
            
        except Exception as e:
            logger.error(f"Error creating charts: {str(e)}")
            return None
    
    def _plot_executive_charts(self, data: Dict, axes):
        """Plot charts for executive summary"""
        try:
            df = pd.DataFrame(data['time_series_data'])
            df['Date'] = pd.to_datetime(df['Date'])
            
            # Revenue and Profit over time
            axes[0, 0].plot(df['Date'], df['Revenue'], label='Revenue', linewidth=2)
            axes[0, 0].plot(df['Date'], df['Profit'], label='Profit', linewidth=2)
            axes[0, 0].set_title('Revenue & Profit Trend')
            axes[0, 0].legend()
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Customers over time
            axes[0, 1].plot(df['Date'], df['Customers'], color='green', linewidth=2)
            axes[0, 1].set_title('Customer Growth')
            axes[0, 1].tick_params(axis='x', rotation=45)
            
            # Profit margin
            axes[1, 0].plot(df['Date'], df['Profit_Margin'], color='orange', linewidth=2)
            axes[1, 0].set_title('Profit Margin %')
            axes[1, 0].tick_params(axis='x', rotation=45)
            
            # Orders
            axes[1, 1].plot(df['Date'], df['Orders'], color='purple', linewidth=2)
            axes[1, 1].set_title('Total Orders')
            axes[1, 1].tick_params(axis='x', rotation=45)
            
        except Exception as e:
            logger.error(f"Error plotting executive charts: {str(e)}")
    
    def _plot_client_charts(self, data: Dict, axes):
        """Plot charts for client reports"""
        try:
            df = pd.DataFrame(data['weekly_data'])
            df['Week'] = pd.to_datetime(df['Week'])
            
            # Sales over time
            axes[0, 0].plot(df['Week'], df['Sales'], color='blue', linewidth=2)
            axes[0, 0].set_title('Weekly Sales')
            axes[0, 0].tick_params(axis='x', rotation=45)
            
            # Conversion rate
            axes[0, 1].plot(df['Week'], df['Conversion_Rate']*100, color='green', linewidth=2)
            axes[0, 1].set_title('Conversion Rate %')
            axes[0, 1].tick_params(axis='x', rotation=45)
            
            # Customer satisfaction
            axes[1, 0].plot(df['Week'], df['Customer_Satisfaction'], color='orange', linewidth=2)
            axes[1, 0].set_title('Customer Satisfaction')
            axes[1, 0].set_ylim(0, 5)
            axes[1, 0].tick_params(axis='x', rotation=45)
            
            # Website visits
            axes[1, 1].plot(df['Week'], df['Website_Visits'], color='purple', linewidth=2)
            axes[1, 1].set_title('Website Visits')
            axes[1, 1].tick_params(axis='x', rotation=45)
            
        except Exception as e:
            logger.error(f"Error plotting client charts: {str(e)}")
