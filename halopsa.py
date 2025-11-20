#!/usr/bin/env python3
"""
HaloPSA Ticket Creator v12
A Python/Tkinter desktop application for creating HaloPSA tickets
© Sondela Consulting 2025
VERSION 12 - WITH ALL UI IMPROVEMENTS
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import requests
import json
import threading
import time
from datetime import datetime, timedelta
import keyring
import os
import webbrowser
from urllib.parse import urljoin

class HaloPSAApp:
    def __init__(self, root):
        self.root = root
        self.root.title("HaloPSA Ticket Creator v12")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Application state
        self.app_state = {
            'access_token': None,
            'server_url': None,
            'token_expiry': None,
            'users': [],
            'ticket_types': [],
            'priorities': [],
            'categories': [],
            'selected_user': None
        }
        
        # Ticket history storage
        self.created_tickets = []
        
        # Configure styles
        self.setup_styles()
        
        # Create main interface
        self.create_widgets()
        
        # Load saved credentials
        self.load_saved_credentials()
        
        # Center window
        self.center_window()
    
    def setup_styles(self):
        """Configure ttk styles for a modern look"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure colors and styles
        style.configure('Title.TLabel', font=('Arial', 16, 'bold'), foreground='#2c3e50')
        style.configure('Header.TLabel', font=('Arial', 12, 'bold'), foreground='#34495e')
        style.configure('Status.TLabel', font=('Arial', 10))
        style.configure('Success.TLabel', foreground='#27ae60', font=('Arial', 10, 'bold'))
        style.configure('Error.TLabel', foreground='#e74c3c', font=('Arial', 10, 'bold'))
        style.configure('Connected.TLabel', foreground='#27ae60', font=('Arial', 10, 'bold'))
        style.configure('Disconnected.TLabel', foreground='#e74c3c', font=('Arial', 10, 'bold'))
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (self.root.winfo_width() // 2)
        y = (self.root.winfo_screenheight() // 2) - (self.root.winfo_height() // 2)
        self.root.geometry(f'+{x}+{y}')
    
    def create_widgets(self):
        """Create the main interface"""
        # Header frame
        header_frame = tk.Frame(self.root, bg='#2c3e50', height=80)
        header_frame.pack(fill='x', pady=(0, 10))
        header_frame.pack_propagate(False)
        
        # Header content
        header_content = tk.Frame(header_frame, bg='#2c3e50')
        header_content.pack(expand=True)
        
        title_label = tk.Label(header_content, text="HaloPSA Ticket Creator v12", 
                              font=('Arial', 18, 'bold'), fg='white', bg='#2c3e50')
        title_label.pack(pady=(15, 5))
        
        subtitle_label = tk.Label(header_content, text="© Sondela Consulting 2025 - With UI Improvements", 
                                 font=('Arial', 11), fg='#ecf0f1', bg='#2c3e50')
        subtitle_label.pack()
        
        # Connection status
        self.status_label = tk.Label(header_content, text="Disconnected", 
                                   font=('Arial', 10, 'bold'), fg='#e74c3c', bg='#2c3e50')
        self.status_label.pack(pady=(5, 0))
        
        # Main container
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(fill='both', expand=True)
        
        # Notebook for tabs
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill='both', expand=True)
        
        # Authentication tab
        self.auth_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(self.auth_frame, text="Authentication")
        
        # Ticket creation tab
        self.ticket_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(self.ticket_frame, text="Create Ticket")
        
        # NEW: Ticket history tab
        self.history_frame = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(self.history_frame, text="Ticket History")
        
        # Create interfaces
        self.create_auth_interface()
        self.create_ticket_interface()
        self.create_history_interface()
        
        # Disable ticket and history tabs initially
        self.notebook.tab(1, state='disabled')
        self.notebook.tab(2, state='disabled')
    
    def create_auth_interface(self):
        """Create the authentication interface"""
        # Title
        title_label = ttk.Label(self.auth_frame, text="API Authentication", style='Title.TLabel')
        title_label.pack(pady=(0, 20))
        
        # Form frame
        form_frame = ttk.Frame(self.auth_frame)
        form_frame.pack(fill='x', pady=(0, 20))
        
        # Server URL
        ttk.Label(form_frame, text="HaloPSA Server URL:", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.server_url_var = tk.StringVar()
        server_entry = ttk.Entry(form_frame, textvariable=self.server_url_var, font=('Arial', 10))
        server_entry.pack(fill='x', pady=(0, 15))
        server_entry.insert(0, "https://yourdomain.halopsa.com")
        
        # Token URL (optional)
        ttk.Label(form_frame, text="Token URL (optional):", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.token_url_var = tk.StringVar()
        token_entry = ttk.Entry(form_frame, textvariable=self.token_url_var, font=('Arial', 10))
        token_entry.pack(fill='x', pady=(0, 15))
        
        # Client credentials frame
        creds_frame = ttk.Frame(form_frame)
        creds_frame.pack(fill='x', pady=(0, 15))
        
        # Client ID
        left_frame = ttk.Frame(creds_frame)
        left_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        ttk.Label(left_frame, text="Client ID:", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.client_id_var = tk.StringVar()
        ttk.Entry(left_frame, textvariable=self.client_id_var, font=('Arial', 10)).pack(fill='x')
        
        # Client Secret
        right_frame = ttk.Frame(creds_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        ttk.Label(right_frame, text="Client Secret:", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.client_secret_var = tk.StringVar()
        ttk.Entry(right_frame, textvariable=self.client_secret_var, show='*', font=('Arial', 10)).pack(fill='x')
        
        # Scope
        ttk.Label(form_frame, text="Scope (optional):", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.scope_var = tk.StringVar()
        scope_entry = ttk.Entry(form_frame, textvariable=self.scope_var, font=('Arial', 10))
        scope_entry.pack(fill='x', pady=(0, 15))
        scope_entry.insert(0, "edit:tickets read:tickets read:users all:tickettypes all:priorities all:categories")
        
        # Remember credentials checkbox
        self.remember_creds_var = tk.BooleanVar()
        ttk.Checkbutton(form_frame, text="Remember credentials (stored securely on this device)", 
                       variable=self.remember_creds_var).pack(anchor='w', pady=(0, 20))
        
        # Connect button
        self.auth_btn = ttk.Button(form_frame, text="Connect to HaloPSA", command=self.authenticate)
        self.auth_btn.pack(pady=(0, 20))
        
        # Status label
        self.auth_status_label = ttk.Label(form_frame, text="", style='Status.TLabel')
        self.auth_status_label.pack()
    
    def create_ticket_interface(self):
        """Create the ticket creation interface with all requested improvements"""
        # CHANGE 1: MUCH SMALLER HEADING
        title_label = tk.Label(self.ticket_frame, text="Create Ticket", 
                              font=('Arial', 12, 'bold'), fg='#2c3e50')
        title_label.pack(pady=(0, 5))
        
        # Loading status
        self.loading_label = ttk.Label(self.ticket_frame, text="", style='Status.TLabel')
        self.loading_label.pack(pady=(0, 5))
        
        # Main form frame
        form_frame = ttk.Frame(self.ticket_frame)
        form_frame.pack(fill='both', expand=True)
        
        # CHANGE 2: USER SELECTION - NOW SEARCHABLE (NO state='readonly')
        ttk.Label(form_frame, text="User (Type name or email to search):", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.user_var = tk.StringVar()
        self.user_combo = ttk.Combobox(form_frame, textvariable=self.user_var, font=('Arial', 10))
        # REMOVED state='readonly' to make it searchable
        self.user_combo.pack(fill='x', pady=(0, 5))
        self.user_combo.bind('<KeyRelease>', self.filter_users)
        self.user_combo.bind('<<ComboboxSelected>>', self.on_user_selected)
        self.user_combo.bind('<FocusIn>', self.clear_status_message)
        
        # CHANGE 3: USER INFO MOVED UP - RIGHT AFTER USER SELECTION
        self.user_info_frame = ttk.LabelFrame(form_frame, text="Selected User Information", padding="8")
        # Will be shown when user is selected
        
        # Priority and Type frame
        pt_frame = ttk.Frame(form_frame)
        pt_frame.pack(fill='x', pady=(10, 10))
        
        # CHANGE 4: PRIORITY - NOW SEARCHABLE 
        priority_frame = ttk.Frame(pt_frame)
        priority_frame.pack(side='left', fill='both', expand=True, padx=(0, 10))
        ttk.Label(priority_frame, text="Priority (Type to search):", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.priority_var = tk.StringVar()
        self.priority_combo = ttk.Combobox(priority_frame, textvariable=self.priority_var, font=('Arial', 10))
        # REMOVED state='readonly' to make it searchable
        self.priority_combo.pack(fill='x')
        self.priority_combo.bind('<KeyRelease>', self.filter_priorities)
        self.priority_combo.bind('<FocusIn>', self.clear_status_message)
        
        # CHANGE 5: TICKET TYPE - NOW SEARCHABLE
        type_frame = ttk.Frame(pt_frame)
        type_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        ttk.Label(type_frame, text="Ticket Type (Type to search):", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.type_var = tk.StringVar()
        self.type_combo = ttk.Combobox(type_frame, textvariable=self.type_var, font=('Arial', 10))
        # REMOVED state='readonly' to make it searchable
        self.type_combo.pack(fill='x')
        self.type_combo.bind('<KeyRelease>', self.filter_ticket_types)
        self.type_combo.bind('<FocusIn>', self.clear_status_message)
        
        # Summary
        ttk.Label(form_frame, text="Ticket Summary:", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.summary_var = tk.StringVar()
        summary_entry = ttk.Entry(form_frame, textvariable=self.summary_var, font=('Arial', 10))
        summary_entry.pack(fill='x', pady=(0, 10))
        summary_entry.bind('<FocusIn>', self.clear_status_message)
        
        # Details
        ttk.Label(form_frame, text="Ticket Details:", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.details_text = scrolledtext.ScrolledText(form_frame, height=6, font=('Arial', 10))
        self.details_text.pack(fill='x', pady=(0, 10))
        self.details_text.bind('<FocusIn>', self.clear_status_message)
        
        # CHANGE 6: CATEGORY - NOW SEARCHABLE
        ttk.Label(form_frame, text="Category (Type to search, optional):", style='Header.TLabel').pack(anchor='w', pady=(0, 5))
        self.category_var = tk.StringVar()
        self.category_combo = ttk.Combobox(form_frame, textvariable=self.category_var, font=('Arial', 10))
        # REMOVED state='readonly' to make it searchable
        self.category_combo.pack(fill='x', pady=(0, 15))
        self.category_combo.bind('<KeyRelease>', self.filter_categories)
        self.category_combo.bind('<FocusIn>', self.clear_status_message)
        
        # Create button
        self.ticket_btn = ttk.Button(form_frame, text="Create Ticket", command=self.create_ticket)
        self.ticket_btn.pack(pady=(0, 10))
        
        # Status label
        self.ticket_status_label = ttk.Label(form_frame, text="", style='Status.TLabel', wraplength=400)
        self.ticket_status_label.pack()
    
    def create_history_interface(self):
        """CHANGE 7: NEW TICKET HISTORY TAB"""
        title_label = tk.Label(self.history_frame, text="Created Tickets", 
                              font=('Arial', 14, 'bold'), fg='#2c3e50')
        title_label.pack(pady=(0, 15))
        
        # Scrollable frame for history
        canvas = tk.Canvas(self.history_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.history_frame, orient="vertical", command=canvas.yview)
        self.history_content = ttk.Frame(canvas)
        
        self.history_content.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.history_content, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Initial message
        self.update_history_display()
    
    def clear_status_message(self, event=None):
        """CHANGE 8: CLEAR STATUS WHEN USER CLICKS ON FORM FIELDS"""
        self.ticket_status_label.config(text="")
    
    def filter_users(self, event=None):
        """SEARCH USERS BY NAME OR EMAIL"""
        typed = self.user_var.get().lower()
        if len(typed) < 2:
            return
        
        filtered_values = []
        for user in self.app_state['users']:
            name = user.get('name', '') or f"{user.get('firstname', '')} {user.get('surname', '')}".strip()
            email = user.get('emailaddress', '')
            client = user.get('client_name', '')
            site = user.get('site_name', '')
            
            # Search in name, email, client, site
            searchable_text = f"{name} {email} {client} {site}".lower()
            
            if typed in searchable_text:
                hierarchy = []
                if client: hierarchy.append(client)
                if site: hierarchy.append(site)
                
                display_text = name
                if hierarchy:
                    display_text += f" ({' - '.join(hierarchy)})"
                if email:
                    display_text += f" {email}"
                
                filtered_values.append(display_text)
        
        self.user_combo['values'] = filtered_values[:20]
        
    def filter_priorities(self, event=None):
        """SEARCH PRIORITIES"""
        typed = self.priority_var.get().lower()
        if len(typed) < 1:
            return
        
        filtered_values = []
        for priority in self.app_state['priorities']:
            name = priority.get('name', '')
            if typed in name.lower():
                filtered_values.append(name)
        
        self.priority_combo['values'] = filtered_values
    
    def filter_ticket_types(self, event=None):
        """SEARCH TICKET TYPES"""
        typed = self.type_var.get().lower()
        if len(typed) < 1:
            return
        
        filtered_values = []
        for ticket_type in self.app_state['ticket_types']:
            name = ticket_type.get('name', '')
            if typed in name.lower():
                filtered_values.append(name)
        
        self.type_combo['values'] = filtered_values
    
    def filter_categories(self, event=None):
        """SEARCH CATEGORIES"""
        typed = self.category_var.get().lower()
        if len(typed) < 1:
            return
        
        filtered_values = []
        for category in self.app_state['categories']:
            name = category.get('name', '')
            if typed in name.lower():
                filtered_values.append(name)
        
        self.category_combo['values'] = filtered_values
    
    def load_saved_credentials(self):
        """Load saved credentials from keyring"""
        try:
            creds_json = keyring.get_password("halopsa_app", "credentials")
            if creds_json:
                creds = json.loads(creds_json)
                self.server_url_var.set(creds.get('server_url', ''))
                self.token_url_var.set(creds.get('token_url', ''))
                self.client_id_var.set(creds.get('client_id', ''))
                self.client_secret_var.set(creds.get('client_secret', ''))
                self.scope_var.set(creds.get('scope', 'edit:tickets read:tickets read:users all:tickettypes all:priorities all:categories'))
                self.remember_creds_var.set(True)
                print("Credentials loaded from storage")
        except Exception as e:
            print(f"No saved credentials found: {e}")
    
    def save_credentials(self):
        """Save credentials to keyring"""
        try:
            creds = {
                'server_url': self.server_url_var.get(),
                'token_url': self.token_url_var.get(),
                'client_id': self.client_id_var.get(),
                'client_secret': self.client_secret_var.get(),
                'scope': self.scope_var.get()
            }
            keyring.set_password("halopsa_app", "credentials", json.dumps(creds))
            print("Credentials saved")
        except Exception as e:
            print(f"Failed to save credentials: {e}")
    
    def update_connection_status(self, connected):
        """Update connection status display"""
        if connected:
            self.status_label.config(text="Connected", fg='#27ae60')
        else:
            self.status_label.config(text="Disconnected", fg='#e74c3c')
    
    def show_auth_status(self, message, is_error=False):
        """Show authentication status message"""
        if is_error:
            self.auth_status_label.config(text=message, style='Error.TLabel')
        else:
            self.auth_status_label.config(text=message, style='Success.TLabel')
    
    def show_ticket_status(self, message, is_error=False):
        """Show ticket status message"""
        if is_error:
            self.ticket_status_label.config(text=message, style='Error.TLabel')
        else:
            self.ticket_status_label.config(text=message, style='Success.TLabel')
    
    def authenticate(self):
        """Authenticate with HaloPSA API"""
        server_url = self.server_url_var.get().strip()
        token_url = self.token_url_var.get().strip()
        client_id = self.client_id_var.get().strip()
        client_secret = self.client_secret_var.get().strip()
        scope = self.scope_var.get().strip()
        
        if not all([server_url, client_id, client_secret]):
            self.show_auth_status("Please fill in all required fields", True)
            return
        
        # Remove trailing slash
        server_url = server_url.rstrip('/')
        
        self.auth_btn.config(state='disabled', text="Connecting...")
        
        def auth_thread():
            try:
                full_token_url = token_url or f"{server_url}/auth/token"
                auth_scope = scope or 'edit:tickets read:tickets read:users all:tickettypes all:priorities all:categories'
                
                print(f"\n=== AUTHENTICATION ===")
                print(f"Server URL: {server_url}")
                print(f"Token URL: {full_token_url}")
                print(f"Scope: {auth_scope}")
                
                response = requests.post(full_token_url, data={
                    'grant_type': 'client_credentials',
                    'client_id': client_id,
                    'client_secret': client_secret,
                    'scope': auth_scope
                }, headers={
                    'Content-Type': 'application/x-www-form-urlencoded'
                }, timeout=30)
                
                response.raise_for_status()
                data = response.json()
                
                # Update app state
                self.app_state['access_token'] = data['access_token']
                self.app_state['server_url'] = server_url
                self.app_state['token_expiry'] = datetime.now() + timedelta(seconds=data['expires_in'])
                
                # Save credentials if requested
                if self.remember_creds_var.get():
                    self.save_credentials()
                
                # Update UI
                self.root.after(0, lambda: self.on_auth_success())
                
            except Exception as e:
                error_msg = str(e)
                if hasattr(e, 'response') and e.response:
                    try:
                        error_data = e.response.json()
                        error_msg = error_data.get('error_description', error_msg)
                    except:
                        pass
                
                self.root.after(0, lambda: self.on_auth_error(error_msg))
        
        threading.Thread(target=auth_thread, daemon=True).start()
    
    def on_auth_success(self):
        """Handle successful authentication"""
        self.auth_btn.config(state='normal', text="Connect to HaloPSA")
        self.show_auth_status("Successfully connected to HaloPSA!", False)
        self.update_connection_status(True)
        
        # Enable ticket and history tabs
        self.notebook.tab(1, state='normal')
        self.notebook.tab(2, state='normal')
        
        # Load all data for ticket creation
        self.load_all_data()
        
        # Switch to ticket tab after delay
        self.root.after(1500, lambda: self.notebook.select(1))
    
    def on_auth_error(self, error_msg):
        """Handle authentication error"""
        self.auth_btn.config(state='normal', text="Connect to HaloPSA")
        self.show_auth_status(f"Authentication failed: {error_msg}", True)
        self.update_connection_status(False)
    
    def load_all_data(self):
        """Load all data needed for ticket creation"""
        self.loading_label.config(text="Loading ticket form data...")
        self.ticket_btn.config(state='disabled')
        
        def load_thread():
            try:
                # Load all data
                users_ok = self.load_users()
                types_ok = self.load_ticket_types()
                priorities_ok = self.load_priorities()
                categories_ok = self.load_categories()
                
                errors = []
                if not users_ok: errors.append('users')
                if not types_ok: errors.append('ticket types')
                if not priorities_ok: errors.append('priorities')
                if not categories_ok: errors.append('categories')
                
                if errors:
                    self.root.after(0, lambda: self.show_ticket_status(f"Some data failed to load: {', '.join(errors)}", True))
                else:
                    self.root.after(0, lambda: self.loading_label.config(text=""))
                
            except Exception as e:
                self.root.after(0, lambda: self.show_ticket_status(f"Error loading form data: {e}", True))
            
            self.root.after(0, lambda: [
                self.loading_label.config(text=""),
                self.ticket_btn.config(state='normal')
            ])
        
        threading.Thread(target=load_thread, daemon=True).start()
    
    def load_users(self):
        """Load users from HaloPSA API"""
        try:
            url = f"{self.app_state['server_url']}/api/Users"
            response = requests.get(url, headers={
                'Authorization': f"Bearer {self.app_state['access_token']}",
                'Content-Type': 'application/json'
            }, timeout=10)
            
            response.raise_for_status()
            data = response.json()
            
            # Handle nested structure
            users = []
            if isinstance(data, dict) and 'users' in data:
                if isinstance(data['users'], dict) and 'users' in data['users']:
                    users = data['users']['users']
                elif isinstance(data['users'], list):
                    users = data['users']
            elif isinstance(data, list):
                users = data
            
            self.app_state['users'] = users
            self.root.after(0, self.populate_user_combo)
            
            print(f"Loaded {len(users)} users")
            return True
            
        except Exception as e:
            print(f"Failed to load users: {e}")
            return False
    
    def load_ticket_types(self):
        """Load ticket types from HaloPSA API"""
        endpoints = ['/api/TicketType', '/api/tickettype', '/api/TicketTypes', '/api/tickettypes']
        
        for endpoint in endpoints:
            try:
                url = f"{self.app_state['server_url']}{endpoint}"
                response = requests.get(url, headers={
                    'Authorization': f"Bearer {self.app_state['access_token']}",
                    'Content-Type': 'application/json'
                }, timeout=10)
                
                response.raise_for_status()
                self.app_state['ticket_types'] = response.json()
                self.root.after(0, self.populate_type_combo)
                
                print(f"Loaded ticket types from {endpoint}")
                return True
                
            except Exception as e:
                print(f"{endpoint} failed: {e}")
                continue
        
        return False
    
    def load_priorities(self):
        """Load priorities from HaloPSA API"""
        endpoints = ['/api/Priority', '/api/priority', '/api/Priorities', '/api/priorities']
        
        for endpoint in endpoints:
            try:
                url = f"{self.app_state['server_url']}{endpoint}"
                response = requests.get(url, headers={
                    'Authorization': f"Bearer {self.app_state['access_token']}",
                    'Content-Type': 'application/json'
                }, timeout=10)
                
                response.raise_for_status()
                self.app_state['priorities'] = response.json()
                self.root.after(0, self.populate_priority_combo)
                
                print(f"Loaded priorities from {endpoint}")
                return True
                
            except Exception as e:
                print(f"{endpoint} failed: {e}")
                continue
        
        return False
    
    def load_categories(self):
        """Load categories from HaloPSA API"""
        endpoints = ['/api/Category', '/api/category', '/api/Categories', '/api/categories']
        
        for endpoint in endpoints:
            try:
                url = f"{self.app_state['server_url']}{endpoint}"
                response = requests.get(url, headers={
                    'Authorization': f"Bearer {self.app_state['access_token']}",
                    'Content-Type': 'application/json'
                }, timeout=10)
                
                response.raise_for_status()
                self.app_state['categories'] = response.json()
                self.root.after(0, self.populate_category_combo)
                
                print(f"Loaded categories from {endpoint}")
                return True
                
            except Exception as e:
                print(f"{endpoint} failed: {e}")
                continue
        
        return False
    
    def populate_user_combo(self):
        """Populate user combobox"""
        values = []
        for user in self.app_state['users']:
            name = user.get('name') or f"{user.get('firstname', '')} {user.get('surname', '')}".strip()
            
            hierarchy = []
            if user.get('client_name'):
                hierarchy.append(user['client_name'])
            if user.get('site_name'):
                hierarchy.append(user['site_name'])
            
            display_text = name
            if hierarchy:
                display_text += f" ({' - '.join(hierarchy)})"
            if user.get('emailaddress'):
                display_text += f" {user['emailaddress']}"
            
            values.append(display_text)
        
        self.user_combo['values'] = values
    
    def populate_type_combo(self):
        """Populate ticket type combobox"""
        values = []
        for ticket_type in self.app_state['ticket_types']:
            name = ticket_type.get('name', str(ticket_type.get('id', 'Unknown')))
            values.append(name)
        
        self.type_combo['values'] = values
    
    def populate_priority_combo(self):
        """Populate priority combobox"""
        values = []
        for priority in self.app_state['priorities']:
            name = priority.get('name', str(priority.get('id', 'Unknown')))
            values.append(name)
        
        self.priority_combo['values'] = values
        
        # Try to select default medium priority
        medium_priority = None
        for priority in self.app_state['priorities']:
            name = priority.get('name', '')
            if 'medium' in name.lower() or 'normal' in name.lower() or 'standard' in name.lower():
                medium_priority = name
                break
        
        if medium_priority:
            self.priority_combo.set(medium_priority)
    
    def populate_category_combo(self):
        """Populate category combobox"""
        values = []
        for category in self.app_state['categories']:
            name = category.get('name', str(category.get('id', 'Unknown')))
            values.append(name)
        
        self.category_combo['values'] = values
    
    def on_user_selected(self, event=None):
        """Handle user selection and SHOW USER INFO RIGHT AFTER USER FIELD"""
        current_text = self.user_var.get()
        
        # Find matching user
        selected_user = None
        for user in self.app_state['users']:
            name = user.get('name') or f"{user.get('firstname', '')} {user.get('surname', '')}".strip()
            
            hierarchy = []
            if user.get('client_name'):
                hierarchy.append(user['client_name'])
            if user.get('site_name'):
                hierarchy.append(user['site_name'])
            
            display_text = name
            if hierarchy:
                display_text += f" ({' - '.join(hierarchy)})"
            if user.get('emailaddress'):
                display_text += f" {user['emailaddress']}"
            
            if display_text == current_text:
                selected_user = user
                break
        
        if selected_user:
            self.app_state['selected_user'] = selected_user
            
            # Clear existing user info
            for widget in self.user_info_frame.winfo_children():
                widget.destroy()
            
            # Add user info
            ttk.Label(self.user_info_frame, text=f"Name: {selected_user.get('name', 'Not provided')}", font=('Arial', 10)).pack(anchor='w')
            ttk.Label(self.user_info_frame, text=f"Email: {selected_user.get('emailaddress', 'Not provided')}", font=('Arial', 10)).pack(anchor='w')
            ttk.Label(self.user_info_frame, text=f"Client: {selected_user.get('client_name', 'Not available')}", font=('Arial', 10)).pack(anchor='w')
            ttk.Label(self.user_info_frame, text=f"Site: {selected_user.get('site_name', 'Not available')}", font=('Arial', 10)).pack(anchor='w')
            
            # Show user info frame right after user selection
            self.user_info_frame.pack(fill='x', pady=(5, 10), after=self.user_combo)
        else:
            self.user_info_frame.pack_forget()
            self.app_state['selected_user'] = None
    
    def create_ticket(self):
        """Create a new ticket"""
        if not self.app_state['access_token']:
            self.show_ticket_status("Please authenticate first", True)
            return
        
        # Check token expiry
        if datetime.now() >= self.app_state['token_expiry']:
            self.show_ticket_status("Access token expired. Please re-authenticate.", True)
            self.update_connection_status(False)
            return
        
        if not self.app_state['selected_user']:
            self.show_ticket_status("Please select a user first", True)
            return
        
        # Get form data
        summary = self.summary_var.get().strip()
        details = self.details_text.get("1.0", tk.END).strip()
        type_name = self.type_var.get()
        category_name = self.category_var.get()
        
        if not all([summary, details, type_name]):
            self.show_ticket_status("Please fill in all required fields (User, Summary, Details, and Ticket Type)", True)
            return
        
        if type_name == "Select ticket type...":
            self.show_ticket_status("Please select a valid ticket type", True)
            return
        
        # Get ticket type ID
        type_id = next((t['id'] for t in self.app_state['ticket_types'] if t['name'] == type_name), None)
        if type_id is None:
            self.show_ticket_status("Invalid ticket type selected", True)
            return
        
        # Get category ID (optional)
        category_id = None
        if category_name and category_name != "Select category (optional)...":
            category_id = next((c['id'] for c in self.app_state['categories'] if c['name'] == category_name), None)
        
        user = self.app_state['selected_user']
        
        # Build ticket data - NO PRIORITY, ensure proper data types
        ticket_data = {
            'user_id': int(user['id']),
            'client_id': int(user['client_id']),
            'site_id': int(float(user['site_id'])),  # Convert 119.0 to 119
            'summary': summary,
            'details': details,
            'tickettype_id': int(type_id),
            'status_id': 1
        }
        
        # Add category if selected
        if category_id:
            ticket_data['category_id'] = int(category_id)
        
        print(f"\n=== FINAL TICKET DATA (NO PRIORITY) ===")
        for key, value in ticket_data.items():
            print(f"  {key}: {value} (type: {type(value)})")
        
        self.ticket_btn.config(state='disabled', text="Creating ticket...")
        
        def create_thread():
            try:
                url = f"{self.app_state['server_url']}/api/Tickets"
                
                print('\n=== CREATE TICKET ===')
                print(f'URL: {url}')
                print(f'Ticket data: {ticket_data}')
                
                response = requests.post(url, json=[ticket_data], headers={
                    'Authorization': f"Bearer {self.app_state['access_token']}",
                    'Content-Type': 'application/json'
                }, timeout=30)
                
                response.raise_for_status()
                result = response.json()

                print('Ticket created successfully')
                print(f'Response: {result}')

                # Extract ticket ID
                ticket_id = result.get('id', 'Unknown')
                
                self.root.after(0, lambda: self.on_ticket_success(ticket_id))
                
            except Exception as error:
                error_data = None
                if hasattr(error, 'response') and error.response is not None:
                    try:
                        error_data = error.response.json()
                    except:
                        error_data = None
                
                print(f'Ticket creation failed: {error_data or str(error)}')
                
                if error_data and isinstance(error_data, dict):
                    error_msg = error_data.get('error', str(error))
                else:
                    error_msg = str(error)
                
                self.root.after(0, lambda: self.on_ticket_error(error_msg))
        
        threading.Thread(target=create_thread, daemon=True).start()
    
    def on_ticket_success(self, ticket_id):
        """Handle successful ticket creation"""
        self.ticket_btn.config(state='normal', text="Create Ticket")
        
        # Show success message
        self.show_ticket_status(f"Ticket #{ticket_id} created successfully!", False)
        
        # Add to history
        user = self.app_state.get('selected_user', {})
        self.add_ticket_to_history(
            ticket_id, 
            self.summary_var.get(),
            user.get('name', 'Unknown'),
            user.get('client_name', 'Unknown')
        )
        
        # CHANGE 9: AUTO-CLEAR SUCCESS MESSAGE AFTER 3 SECONDS
        def clear_and_reset():
            self.ticket_status_label.config(text="")
            self.reset_form()
        
        self.root.after(3000, clear_and_reset)
    
    def reset_form(self):
        """Reset the ticket creation form"""
        self.summary_var.set("")
        self.details_text.delete("1.0", tk.END)
        self.user_var.set("")
        self.priority_var.set("")
        self.type_var.set("")
        self.category_var.set("")
        
        # Hide user info
        self.user_info_frame.pack_forget()
        self.app_state['selected_user'] = None
        
        # Restore full dropdown values
        self.populate_user_combo()
        self.populate_type_combo()
        self.populate_priority_combo()
        self.populate_category_combo()
    
    def on_ticket_error(self, error_msg):
        """Handle ticket creation error"""
        self.ticket_btn.config(state='normal', text="Create Ticket")
        self.show_ticket_status(f"Failed to create ticket: {error_msg}", True)
    
    def add_ticket_to_history(self, ticket_id, summary, user_name, client_name):
        """Add created ticket to history"""
        ticket_info = {
            'id': ticket_id,
            'summary': summary,
            'user_name': user_name,
            'client_name': client_name,
            'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'url': f"{self.app_state['server_url']}/tickets/{ticket_id}"
        }
        
        self.created_tickets.append(ticket_info)
        self.update_history_display()
    
    def update_history_display(self):
        """Update ticket history display"""
        # Clear existing content
        for widget in self.history_content.winfo_children():
            widget.destroy()
        
        if not self.created_tickets:
            ttk.Label(self.history_content, text="No tickets created yet.", 
                     font=('Arial', 11), foreground='#666').pack(pady=50)
            return
        
        # Show tickets (most recent first)
        for ticket in reversed(self.created_tickets):
            frame = ttk.LabelFrame(self.history_content, text=f"Ticket #{ticket['id']}", padding="10")
            frame.pack(fill='x', padx=10, pady=5)
            
            ttk.Label(frame, text=f"Summary: {ticket['summary']}", font=('Arial', 10, 'bold')).pack(anchor='w')
            ttk.Label(frame, text=f"User: {ticket['user_name']} ({ticket['client_name']})", font=('Arial', 9)).pack(anchor='w')
            ttk.Label(frame, text=f"Created: {ticket['created_at']}", font=('Arial', 9), foreground='#666').pack(anchor='w')
            
            # Link to ticket
            link_frame = ttk.Frame(frame)
            link_frame.pack(fill='x', pady=(5, 0))
            
            # CLICKABLE BUTTON TO OPEN TICKET IN HALOPSA
            def open_ticket(url=ticket['url']):
                webbrowser.open(url)
            
            ttk.Button(link_frame, text="Open in HaloPSA", command=open_ticket).pack(side='left')
            
            # Show URL
            ttk.Label(link_frame, text=ticket['url'], font=('Arial', 8), 
                     foreground='#0066cc').pack(side='left', padx=(10, 0))

def main():
    # Check if keyring is available
    try:
        import keyring
    except ImportError:
        print("Warning: keyring module not available. Install with: pip install keyring")
        print("Credential saving will be disabled.")
    
    root = tk.Tk()
    app = HaloPSAApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()