import socket
import subprocess
import json
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

# --- Constants ---
ROUTES_FILE = "custom_routes.json" # File to store custom managed routes

# --- Data Management Functions ---
def load_routes():
    """Loads custom routes from the JSON file."""
    try:
        with open(ROUTES_FILE, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        # If the file doesn't exist, return an empty list
        return []
    except json.JSONDecodeError:
        # If the file is empty or corrupted, return an empty list and inform
        messagebox.showwarning("File Error", "Custom routes file is empty or corrupted. Starting fresh.")
        return []

def save_routes(routes):
    """Saves the current list of custom routes to the JSON file."""
    try:
        with open(ROUTES_FILE, 'w') as f:
            json.dump(routes, f, indent=2)
    except IOError as e:
        messagebox.showerror("Save Error", f"Could not save routes to file: {e}")

def add_custom_route_to_file(route_data):
    """Adds a new route entry to the internal custom routes list and saves it."""
    routes = load_routes()
    routes.append(route_data)
    save_routes(routes)

def remove_custom_route_from_file(index):
    """Removes a route entry from the internal custom routes list by index and saves it."""
    routes = load_routes()
    if 0 <= index < len(routes):
        del routes[index]
        save_routes(routes)
        return True
    return False

# --- System Interaction Functions ---
def run_route_command(command_parts):
    """
    Executes a Windows 'route' command using subprocess.
    Returns (success_boolean, output_string).
    """
    # For Windows, the 'route' command is typically available directly.
    # The '-p' flag makes the route persistent across reboots.
    full_command = ["route"] + command_parts
    try:
        result = subprocess.run(
            full_command,
            shell=True, # Use shell=True for Windows commands like 'route'
            capture_output=True,
            text=True,
            check=False # Do not raise an exception for non-zero exit codes
        )
        # Check return code for success (0 usually means success)
        success = result.returncode == 0
        output = result.stdout + result.stderr
        return success, output
    except Exception as e:
        return False, f"Error executing command: {e}"

def add_system_route(network, mask, gateway, interface=None):
    """
    Adds a route to the operating system's routing table.
    Uses the -p flag for persistence.
    """
    command_parts = ["add", network, "mask", mask, gateway, "-p"]
    if interface:
        # If an interface is specified, add 'if' and the interface ID
        command_parts.extend(["if", str(interface)])
    return run_route_command(command_parts)

def delete_system_route(network, mask=None):
    """
    Deletes a route from the operating system's routing table.
    Note: 'route delete' often only needs destination. Mask is optional but can be used.
    """
    command_parts = ["delete", network]
    if mask:
        command_parts.extend(["mask", mask])
    return run_route_command(command_parts)

def resolve_domain(domain):
    """
    Resolves a domain name to a list of IP addresses.
    Returns a list of IP strings or an empty list if resolution fails.
    """
    try:
        # gethostbyname_ex returns (hostname, aliaslist, ipaddrlist)
        _, _, ip_list = socket.gethostbyname_ex(domain)
        return ip_list
    except socket.gaierror:
        # Host not found or other DNS error
        return []
    except Exception as e:
        # Catch any other unexpected errors
        print(f"Error resolving domain {domain}: {e}")
        return []

# --- GUI Application Class ---
class RouteManagerApp:
    def __init__(self, master):
        self.master = master
        master.title("Custom Route Manager")
        master.geometry("800x600") # Set initial window size
        master.resizable(True, True) # Allow resizing

        # Configure grid for responsiveness
        master.grid_rowconfigure(1, weight=1)
        master.grid_columnconfigure(0, weight=1)
        master.grid_columnconfigure(1, weight=1)

        self.create_widgets()
        self.refresh_custom_routes_display() # Load and display routes on startup

    def create_widgets(self):
        """Creates all GUI elements (frames, labels, entries, buttons, listbox)."""
        # --- Input Frame ---
        input_frame = ttk.LabelFrame(self.master, text="Add New Route", padding="10 10 10 10")
        input_frame.grid(row=0, column=0, columnspan=2, padx=10, pady=10, sticky="ew")
        input_frame.grid_columnconfigure(1, weight=1) # Make entry fields expand

        # Labels and Entry fields for IP/Mask/Gateway/Interface
        ttk.Label(input_frame, text="Network/IP:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.network_entry = ttk.Entry(input_frame)
        self.network_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        self.network_entry.insert(0, "0.0.0.0") # Default value

        ttk.Label(input_frame, text="Mask:").grid(row=1, column=0, padx=5, pady=2, sticky="w")
        self.mask_entry = ttk.Entry(input_frame)
        self.mask_entry.grid(row=1, column=1, padx=5, pady=2, sticky="ew")
        self.mask_entry.insert(0, "0.0.0.0") # Default value

        ttk.Label(input_frame, text="Gateway:").grid(row=2, column=0, padx=5, pady=2, sticky="w")
        self.gateway_entry = ttk.Entry(input_frame)
        self.gateway_entry.grid(row=2, column=1, padx=5, pady=2, sticky="ew")

        ttk.Label(input_frame, text="Interface (Optional):").grid(row=3, column=0, padx=5, pady=2, sticky="w")
        self.interface_entry = ttk.Entry(input_frame)
        self.interface_entry.grid(row=3, column=1, padx=5, pady=2, sticky="ew")
        self.interface_entry.insert(0, "Optional (e.g., 1)") # Placeholder text

        # Buttons for IP/Mask/Gateway
        button_frame_ip = ttk.Frame(input_frame)
        button_frame_ip.grid(row=4, column=0, columnspan=2, pady=5)
        ttk.Button(button_frame_ip, text="Add Route by IP/Subnet", command=self.add_route_by_ip).pack(side="left", padx=5)

        # --- Domain Input Frame ---
        domain_frame = ttk.LabelFrame(self.master, text="Add Route by Domain", padding="10 10 10 10")
        domain_frame.grid(row=1, column=0, padx=10, pady=10, sticky="nsew") # Occupy left half, expand vertically
        domain_frame.grid_columnconfigure(1, weight=1)

        ttk.Label(domain_frame, text="Domain Name:").grid(row=0, column=0, padx=5, pady=2, sticky="w")
        self.domain_entry = ttk.Entry(domain_frame)
        self.domain_entry.grid(row=0, column=1, padx=5, pady=2, sticky="ew")
        self.domain_entry.insert(0, "example.com") # Default value

        # Buttons for Domain
        button_frame_domain = ttk.Frame(domain_frame)
        button_frame_domain.grid(row=1, column=0, columnspan=2, pady=5)
        ttk.Button(button_frame_domain, text="Add Route by Domain", command=self.add_route_by_domain).pack(side="left", padx=5)

        # --- Custom Routes Display Frame ---
        routes_display_frame = ttk.LabelFrame(self.master, text="Custom Managed Routes", padding="10 10 10 10")
        routes_display_frame.grid(row=1, column=1, padx=10, pady=10, sticky="nsew") # Occupy right half, expand vertically
        routes_display_frame.grid_rowconfigure(0, weight=1)
        routes_display_frame.grid_columnconfigure(0, weight=1)

        # Listbox to display routes
        self.routes_listbox = tk.Listbox(routes_display_frame, height=15, selectmode=tk.SINGLE,
                                         font=("Consolas", 10))
        self.routes_listbox.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)

        # Scrollbar for the listbox
        scrollbar = ttk.Scrollbar(routes_display_frame, orient="vertical", command=self.routes_listbox.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.routes_listbox.config(yscrollcommand=scrollbar.set)

        # Context menu for listbox
        self.context_menu = tk.Menu(self.master, tearoff=0)
        self.context_menu.add_command(label="Delete Selected Route", command=self.delete_selected_route)
        self.routes_listbox.bind("<Button-3>", self.show_context_menu) # Right-click binding

        # Refresh button for custom routes display
        refresh_button_frame = ttk.Frame(routes_display_frame)
        refresh_button_frame.grid(row=1, column=0, columnspan=2, pady=5)
        ttk.Button(refresh_button_frame, text="Refresh Routes", command=self.refresh_custom_routes_display).pack()

    def show_context_menu(self, event):
        """Displays the right-click context menu for the listbox."""
        try:
            self.routes_listbox.selection_clear(0, tk.END) # Clear previous selection
            self.routes_listbox.selection_set(self.routes_listbox.nearest(event.y)) # Select item under cursor
            self.routes_listbox.activate(self.routes_listbox.nearest(event.y)) # Activate item
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

    def show_message(self, title, message, is_error=False):
        """Helper to display messages to the user."""
        if is_error:
            messagebox.showerror(title, message)
        else:
            messagebox.showinfo(title, message)

    def clear_inputs(self):
        """Clears the input fields."""
        self.network_entry.delete(0, tk.END)
        self.mask_entry.delete(0, tk.END)
        self.gateway_entry.delete(0, tk.END)
        self.interface_entry.delete(0, tk.END)
        self.domain_entry.delete(0, tk.END)
        # Re-insert default values
        self.network_entry.insert(0, "0.0.0.0")
        self.mask_entry.insert(0, "0.0.0.0")
        self.domain_entry.insert(0, "example.com")
        self.interface_entry.insert(0, "Optional (e.g., 1)")

    def add_route_by_ip(self):
        """Handles adding a route using IP/Subnet, Mask, Gateway, and optional Interface."""
        network = self.network_entry.get().strip()
        mask = self.mask_entry.get().strip()
        gateway = self.gateway_entry.get().strip()
        interface = self.interface_entry.get().strip()
        if interface == "Optional (e.g., 1)":
            interface = None # Treat placeholder as no interface specified

        if not network or not mask or not gateway:
            self.show_message("Input Error", "Network/IP, Mask, and Gateway are required.", is_error=True)
            return

        # Attempt to add route to the system
        success, output = add_system_route(network, mask, gateway, interface)

        if success:
            # If successful, record it as a custom managed route
            route_data = {
                "network": network,
                "mask": mask,
                "gateway": gateway,
                "interface": interface,
                "tag": "custom managed",
                "added_date": datetime.now().isoformat(),
                "domain": None # Not added by domain
            }
            add_custom_route_to_file(route_data)
            self.refresh_custom_routes_display()
            self.show_message("Success", f"Route added successfully:\n{output}")
            self.clear_inputs()
        else:
            self.show_message("Error", f"Failed to add route:\n{output}", is_error=True)

    def add_route_by_domain(self):
        """
        Handles adding routes by resolving a domain name and adding routes for each IP.
        Uses the same Mask, Gateway, and optional Interface from the IP section.
        """
        domain = self.domain_entry.get().strip()
        mask = self.mask_entry.get().strip() # Re-use mask from IP section
        gateway = self.gateway_entry.get().strip() # Re-use gateway from IP section
        interface = self.interface_entry.get().strip()
        if interface == "Optional (e.g., 1)":
            interface = None

        if not domain or not mask or not gateway:
            self.show_message("Input Error", "Domain, Mask, and Gateway are required.", is_error=True)
            return

        # Resolve domain to IPs
        ips = resolve_domain(domain)
        if not ips:
            self.show_message("Resolution Error", f"Could not resolve domain: '{domain}'. Check domain name or network connection.", is_error=True)
            return

        all_success = True
        full_output = []
        added_ips = []

        for ip in ips:
            # Add route for each resolved IP
            success, output = add_system_route(ip, mask, gateway, interface)
            full_output.append(f"Attempting to add route for {ip}:\n{output}")
            if not success:
                all_success = False
            else:
                added_ips.append(ip)

        if all_success:
            # If all routes were added successfully, record them as custom managed
            for ip in added_ips:
                route_data = {
                    "network": ip,
                    "mask": mask,
                    "gateway": gateway,
                    "interface": interface,
                    "tag": "custom managed",
                    "added_date": datetime.now().isoformat(),
                    "domain": domain # Record the domain that led to this route
                }
                add_custom_route_to_file(route_data)
            self.refresh_custom_routes_display()
            self.show_message("Success", f"Routes added for domain '{domain}'.\nDetails:\n" + "\n".join(full_output))
            self.clear_inputs()
        else:
            self.show_message("Partial Success/Error",
                              f"Some routes for domain '{domain}' failed to add. See details:\n" + "\n".join(full_output),
                              is_error=True)

    def refresh_custom_routes_display(self):
        """Loads routes from the file and updates the Listbox display."""
        self.routes_listbox.delete(0, tk.END) # Clear existing items
        self.custom_routes = load_routes() # Reload routes from file

        if not self.custom_routes:
            self.routes_listbox.insert(tk.END, "No custom routes found.")
            return

        # Format and display each route
        for i, route in enumerate(self.custom_routes):
            network = route.get("network", "N/A")
            mask = route.get("mask", "N/A")
            gateway = route.get("gateway", "N/A")
            interface = route.get("interface", "N/A")
            domain = route.get("domain", "N/A")
            added_date = route.get("added_date", "N/A")

            display_text = (
                f"[{i}] Network: {network}, Mask: {mask}, Gateway: {gateway}, "
                f"Interface: {interface}, Domain: {domain}, Added: {added_date[:10]}"
            )
            self.routes_listbox.insert(tk.END, display_text)

    def delete_selected_route(self):
        """Deletes the selected route from both the system and the custom routes file."""
        selected_indices = self.routes_listbox.curselection()
        if not selected_indices:
            self.show_message("Selection Error", "Please select a route to delete.", is_error=True)
            return

        # Get the index of the selected item in the Listbox
        listbox_index = selected_indices[0]
        # Get the corresponding route data from our loaded custom_routes list
        route_to_delete = self.custom_routes[listbox_index]

        network = route_to_delete.get("network")
        mask = route_to_delete.get("mask") # Mask is often needed for deletion

        if not network:
            self.show_message("Error", "Selected route is missing network information.", is_error=True)
            return

        confirm = messagebox.askyesno(
            "Confirm Deletion",
            f"Are you sure you want to delete the route for '{network}' from your system and custom list?"
        )
        if not confirm:
            return

        # Attempt to delete route from the system
        success, output = delete_system_route(network, mask)

        if success:
            # If system deletion is successful, remove from our custom file
            if remove_custom_route_from_file(listbox_index):
                self.show_message("Success", f"Route for '{network}' deleted successfully:\n{output}")
                self.refresh_custom_routes_display() # Update display after deletion
            else:
                self.show_message("File Error", "Route deleted from system, but failed to remove from custom file.", is_error=True)
        else:
            self.show_message("Error", f"Failed to delete route for '{network}':\n{output}", is_error=True)


# --- Main Execution ---
if __name__ == "__main__":
    root = tk.Tk()
    app = RouteManagerApp(root)
    root.mainloop()
