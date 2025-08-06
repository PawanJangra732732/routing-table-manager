# routing-table-manager
The routing table manager is the central repository of routing information for all routing protocols that operate under the Routing and Remote Access Service (RRAS). It notifies clients when changes have occurred, and allows clients to exchange private information


This Python script provides a **graphical user interface (GUI)** tool for managing network routes on Windows.

### How to Use the Tool

1.  **Save the Code:** Save the code above as a Python file (e.g., `route_manager.py`).
2.  **Run as Administrator:** **You must run this script with Administrator privileges** because adding or deleting network routes requires elevated permissions on Windows.
    * **Windows:** Right-click on your `route_manager.py` file and select "Run as administrator" if you have a Python launcher, or open Command Prompt/PowerShell as Administrator, navigate to the directory where you saved the file, and run `python route_manager.py`.
3.  **Interface:**
    * **Add New Route:**
        * **Network/IP:** Enter the destination IP address or network (e.g., `192.168.1.0` or `8.8.8.8`).
        * **Mask:** Enter the subnet mask (e.g., `255.255.255.0` or `255.255.255.255` for a single host).
        * **Gateway:** Enter the IP address of the gateway for this route.
        * **Interface (Optional):** You can specify an interface ID (e.g., `1` for a specific network adapter). This is optional.
        * Click **"Add Route by IP/Subnet"** to add the route.
    * **Add Route by Domain:**
        * **Domain Name:** Enter a domain name (e.g., `google.com`).
        * **Mask, Gateway, Interface:** These fields will use the values from the "Add New Route" section. Ensure they are correctly filled.
        * Click **"Add Route by Domain"**. The tool will resolve the domain to its IP addresses and attempt to add a route for each resolved IP.
    * **Custom Managed Routes:**
        * This section displays all routes you've added using this tool.
        * Right-click on any listed route to bring up a context menu with the option to **"Delete Selected Route"**. This will attempt to remove the route from your system and from the tool's persistent storage.
        * Click **"Refresh Routes"** to reload the list of custom routes from the `custom_routes.json` file.

### Key Features and Implementation Details

* **GUI (Tkinter):** The application uses `tkinter` for its user interface, providing input fields, buttons, and a listbox to display information.
* **Persistence (JSON):** All routes added through the tool are saved to a file named `custom_routes.json` in the same directory as the script. This allows the tool to remember your custom routes even after closing and reopening.
* **Domain Resolution (`socket`):** The `resolve_domain` function uses `socket.gethostbyname_ex()` to look up all IP addresses associated with a given domain name.
* **System Routing (`subprocess`):**
    * The `add_system_route` and `delete_system_route` functions use `subprocess.run()` to execute the `route add` and `route delete` commands on Windows.
    * The `-p` flag is included in `route add` commands to make the routes **persistent** across system reboots.
    * Error output from the `route` command is captured and displayed to the user.
* **Error Handling:** The code includes `try-except` blocks for file operations, domain resolution, and `subprocess` calls to gracefully handle errors and provide informative messages to the user via `messagebox`.
* **User Feedback:** Success and error messages are displayed using `tkinter.messagebox` to keep the user informed about the outcome of their actions.
* **Route Management:** You can delete routes directly from the "Custom Managed Routes" list by right-clicking on an entry and selecting "Delete Selected Route." This removes the route from both the system and the `custom_routes.json` file.

This tool provides a solid foundation for managing your custom routes. You can further expand it by adding features like editing existing routes, importing/exporting routes, or more advanced validation of IP addresses and masks.
