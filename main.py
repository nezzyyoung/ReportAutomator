"""
Report Automator - Main Application
A comprehensive tool for generating and sending automated reports
"""

import os
import sys
import logging
from datetime import datetime
from dotenv import load_dotenv

# Add src directory to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from report_generator import ReportGenerator
from email_sender import EmailSender
from data_processor import DataProcessor
from scheduler import ReportScheduler
from config_manager import ConfigManager

# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('report_automator.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)

class ReportAutomator:
    def __init__(self):
        """Initialize the Report Automator"""
        self.config_manager = ConfigManager()
        self.data_processor = DataProcessor()
        self.report_generator = ReportGenerator()
        self.email_sender = EmailSender()
        self.scheduler = ReportScheduler()
        
        logger.info("Report Automator initialized successfully")
    
    def generate_single_report(self, client_id, report_type='pdf'):
        """Generate a single report for a specific client"""
        try:
            logger.info(f"Generating {report_type} report for client: {client_id}")
            
            # Get client configuration
            client_config = self.config_manager.get_client_config(client_id)
            if not client_config:
                logger.error(f"Client configuration not found for: {client_id}")
                return False
            
            # Process data for this client
            data = self.data_processor.get_client_data(client_id)
            
            # Generate report
            report_path = self.report_generator.create_report(
                client_config, data, report_type
            )
            
            logger.info(f"Report generated successfully: {report_path}")
            return report_path
            
        except Exception as e:
            logger.error(f"Error generating report for {client_id}: {str(e)}")
            return False
    
    def send_report(self, client_id, report_path):
        """Send report to client via email"""
        try:
            logger.info(f"Sending report to client: {client_id}")
            
            client_config = self.config_manager.get_client_config(client_id)
            if not client_config:
                logger.error(f"Client configuration not found for: {client_id}")
                return False
            
            # Send email with report attachment
            success = self.email_sender.send_report_email(
                client_config, report_path
            )
            
            if success:
                logger.info(f"Report sent successfully to {client_id}")
            else:
                logger.error(f"Failed to send report to {client_id}")
            
            return success
            
        except Exception as e:
            logger.error(f"Error sending report to {client_id}: {str(e)}")
            return False
    
    def generate_and_send_report(self, client_id, report_type='pdf'):
        """Generate and send report in one step"""
        report_path = self.generate_single_report(client_id, report_type)
        if report_path:
            return self.send_report(client_id, report_path)
        return False
    
    def generate_all_reports(self, send_immediately=True):
        """Generate reports for all clients"""
        logger.info("Generating reports for all clients")
        
        clients = self.config_manager.get_all_clients()
        results = []
        
        for client_id in clients:
            try:
                report_path = self.generate_single_report(client_id)
                if report_path and send_immediately:
                    sent = self.send_report(client_id, report_path)
                    results.append((client_id, report_path, sent))
                else:
                    results.append((client_id, report_path, False))
            except Exception as e:
                logger.error(f"Error processing client {client_id}: {str(e)}")
                results.append((client_id, None, False))
        
        return results
    
    def start_scheduler(self):
        """Start the automated report scheduler"""
        logger.info("Starting automated report scheduler")
        self.scheduler.start()
    
    def stop_scheduler(self):
        """Stop the automated report scheduler"""
        logger.info("Stopping automated report scheduler")
        self.scheduler.stop()

def main():
    """Main function for command line usage"""
    automator = ReportAutomator()
    
    print("🤖 Welcome to Report Automator!")
    print("=" * 50)
    
    while True:
        print("\nWhat would you like to do?")
        print("1. Generate report for specific client")
        print("2. Generate reports for all clients")
        print("3. Start automated scheduler")
        print("4. View client list")
        print("5. Exit")
        
        choice = input("\nEnter your choice (1-5): ").strip()
        
        if choice == '1':
            clients = automator.config_manager.get_all_clients()
            if not clients:
                print("No clients configured. Please add clients first.")
                continue
                
            print("\nAvailable clients:")
            for i, client_id in enumerate(clients, 1):
                print(f"{i}. {client_id}")
            
            try:
                client_index = int(input("Select client number: ")) - 1
                if 0 <= client_index < len(clients):
                    client_id = clients[client_index]
                    print(f"\nGenerating report for {client_id}...")
                    success = automator.generate_and_send_report(client_id)
                    if success:
                        print("✅ Report generated and sent successfully!")
                    else:
                        print("❌ Failed to generate or send report.")
                else:
                    print("Invalid client selection.")
            except ValueError:
                print("Please enter a valid number.")
        
        elif choice == '2':
            print("\nGenerating reports for all clients...")
            results = automator.generate_all_reports()
            
            print("\nResults:")
            for client_id, report_path, sent in results:
                status = "✅ Sent" if sent else "❌ Failed" if report_path else "❌ Generation failed"
                print(f"{client_id}: {status}")
        
        elif choice == '3':
            print("\nStarting automated scheduler...")
            print("Scheduler is now running. Press Ctrl+C to stop.")
            try:
                automator.start_scheduler()
            except KeyboardInterrupt:
                print("\n\nStopping scheduler...")
                automator.stop_scheduler()
        
        elif choice == '4':
            clients = automator.config_manager.get_all_clients()
            if clients:
                print("\nConfigured clients:")
                for i, client_id in enumerate(clients, 1):
                    print(f"{i}. {client_id}")
            else:
                print("No clients configured.")
        
        elif choice == '5':
            print("Goodbye! 👋")
            break
        
        else:
            print("Invalid choice. Please try again.")

if __name__ == "__main__":
    main()
