"""
GUI Chat Interface for the Generalized Web Scraping Agent
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, filedialog
import threading
import os
from datetime import datetime
from web_scraper_agent import WebScrapingAgent


class ScraperChatGUI:
    """GUI chat interface for the web scraping agent."""
    
    def __init__(self, root):
        self.root = root
        self.root.title("🤖 Web Scraping Agent Chat")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Initialize the scraping agent
        self.agent = WebScrapingAgent()
        self.is_processing = False
        
        # Create the GUI
        self.create_widgets()
        
        # Add welcome message
        self.add_message("🤖 Web Scraping Agent", "system")
        self.add_message("Hi! I'm your web scraping assistant. Just tell me what you want to scrape!", "system")
        self.add_message("Examples:", "system")
        self.add_message("• 'scrape product manager jobs from LinkedIn in Germany'", "system")
        self.add_message("• 'scrape software engineer jobs from Indeed'", "system")
        self.add_message("• 'scrape product listings from Amazon'", "system")
        self.add_message("• 'scrape news articles from BBC'", "system")
    
    def create_widgets(self):
        """Create the GUI widgets."""
        
        # Main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🤖 Web Scraping Agent Chat", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, pady=(0, 10))
        
        # Chat display area
        self.chat_display = scrolledtext.ScrolledText(
            main_frame, 
            wrap=tk.WORD, 
            width=80, 
            height=25,
            font=('Arial', 10),
            bg='white',
            fg='black'
        )
        self.chat_display.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # Input frame
        input_frame = ttk.Frame(main_frame)
        input_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        input_frame.columnconfigure(0, weight=1)
        
        # Input field
        self.input_field = ttk.Entry(input_frame, font=('Arial', 11))
        self.input_field.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        self.input_field.bind('<Return>', self.on_send_click)
        
        # Send button
        self.send_button = ttk.Button(input_frame, text="Send", command=self.on_send_click)
        self.send_button.grid(row=0, column=1)
        
        # Control buttons frame
        control_frame = ttk.Frame(main_frame)
        control_frame.grid(row=3, column=0, sticky=(tk.W, tk.E))
        
        # Clear chat button
        clear_button = ttk.Button(control_frame, text="Clear Chat", command=self.clear_chat)
        clear_button.grid(row=0, column=0, padx=(0, 10))
        
        # Open results folder button
        results_button = ttk.Button(control_frame, text="Open Results Folder", command=self.open_results_folder)
        results_button.grid(row=0, column=1, padx=(0, 10))
        
        # Status label
        self.status_label = ttk.Label(control_frame, text="Ready", foreground='green')
        self.status_label.grid(row=0, column=2, padx=(20, 0))
        
        # Progress bar
        self.progress = ttk.Progressbar(control_frame, mode='indeterminate')
        self.progress.grid(row=0, column=3, padx=(10, 0), sticky=(tk.W, tk.E))
        control_frame.columnconfigure(3, weight=1)
        
        # Focus on input field
        self.input_field.focus()
    
    def add_message(self, message, sender="user"):
        """Add a message to the chat display."""
        
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if sender == "user":
            prefix = f"[{timestamp}] You: "
            color = "blue"
        elif sender == "system":
            prefix = f"[{timestamp}] 🤖 Agent: "
            color = "green"
        elif sender == "error":
            prefix = f"[{timestamp}] ❌ Error: "
            color = "red"
        else:
            prefix = f"[{timestamp}] {sender}: "
            color = "black"
        
        # Insert message
        self.chat_display.insert(tk.END, prefix, color)
        self.chat_display.insert(tk.END, message + "\n\n")
        
        # Configure text tags for colors
        self.chat_display.tag_configure("blue", foreground="blue")
        self.chat_display.tag_configure("green", foreground="green")
        self.chat_display.tag_configure("red", foreground="red")
        
        # Scroll to bottom
        self.chat_display.see(tk.END)
    
    def on_send_click(self, event=None):
        """Handle send button click or Enter key press."""
        
        if self.is_processing:
            self.add_message("Please wait, I'm still processing your previous request.", "error")
            return
        
        command = self.input_field.get().strip()
        if not command:
            return
        
        # Add user message to chat
        self.add_message(command, "user")
        
        # Clear input field
        self.input_field.delete(0, tk.END)
        
        # Start processing in a separate thread
        self.is_processing = True
        self.send_button.config(state='disabled')
        self.status_label.config(text="Processing...", foreground='orange')
        self.progress.start()
        
        # Run scraping in background thread
        thread = threading.Thread(target=self.process_command, args=(command,))
        thread.daemon = True
        thread.start()
    
    def process_command(self, command):
        """Process the scraping command in a background thread."""
        
        try:
            # Add processing message
            self.root.after(0, lambda: self.add_message("🔄 Processing your request...", "system"))
            
            # Parse the command first
            params = self.agent.parse_scraping_command(command)
            
            # Show parsed parameters
            self.root.after(0, lambda: self.add_message(f"🌐 Website: {params.get('website', 'auto-detect')}", "system"))
            self.root.after(0, lambda: self.add_message(f"📊 Data Type: {params.get('data_type', 'general')}", "system"))
            self.root.after(0, lambda: self.add_message(f"🔍 Search Terms: {params.get('search_terms', [])}", "system"))
            self.root.after(0, lambda: self.add_message(f"📍 Location: {params.get('location', 'N/A')}", "system"))
            
            # Execute the scraping
            self.root.after(0, lambda: self.add_message("🚀 Starting web scraping...", "system"))
            success = self.agent.scrape_website(command)
            
            if success:
                self.root.after(0, lambda: self.add_message("✅ Scraping completed successfully!", "system"))
                self.root.after(0, lambda: self.add_message("📊 Check the results folder for your data files!", "system"))
            else:
                self.root.after(0, lambda: self.add_message("❌ Scraping failed. Please try again with a different command.", "error"))
                
        except Exception as e:
            self.root.after(0, lambda: self.add_message(f"❌ Error: {str(e)}", "error"))
        
        finally:
            # Reset UI state
            self.root.after(0, self.reset_ui_state)
    
    def reset_ui_state(self):
        """Reset the UI state after processing."""
        
        self.is_processing = False
        self.send_button.config(state='normal')
        self.status_label.config(text="Ready", foreground='green')
        self.progress.stop()
        self.input_field.focus()
    
    def clear_chat(self):
        """Clear the chat display."""
        
        self.chat_display.delete(1.0, tk.END)
        self.add_message("🤖 Web Scraping Agent", "system")
        self.add_message("Chat cleared. How can I help you scrape data today?", "system")
    
    def open_results_folder(self):
        """Open the results folder in file explorer."""
        
        try:
            # Get current directory
            current_dir = os.getcwd()
            
            # Look for CSV and JSON files
            csv_files = [f for f in os.listdir(current_dir) if f.endswith('.csv')]
            json_files = [f for f in os.listdir(current_dir) if f.endswith('.json')]
            
            if csv_files or json_files:
                # Open file explorer
                if os.name == 'nt':  # Windows
                    os.startfile(current_dir)
                elif os.name == 'posix':  # macOS and Linux
                    os.system(f'open "{current_dir}"')
                
                self.add_message(f"📁 Opened results folder with {len(csv_files)} CSV and {len(json_files)} JSON files", "system")
            else:
                self.add_message("📁 No results files found yet. Run a scraping command first!", "system")
                
        except Exception as e:
            self.add_message(f"❌ Error opening folder: {str(e)}", "error")


def main():
    """Main function to run the GUI."""
    
    root = tk.Tk()
    app = ScraperChatGUI(root)
    
    # Handle window closing
    def on_closing():
        if app.is_processing:
            if messagebox.askokcancel("Quit", "Scraping is in progress. Are you sure you want to quit?"):
                root.destroy()
        else:
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Start the GUI
    root.mainloop()


if __name__ == "__main__":
    main()
