import os
import sys
import time
import math
import json
import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog, ttk, colorchooser


from asterism import Asterism
from asterism_btns import AsterismBtns
from thought import Thought
from connection import Connection

THEMES = {
    "Dark":{
        "window":"#1E1E2E",
        "header":"#181825",
        "toolbar":"#313244",
        "canvas":"#11111B",
        "statusbar":"#313244",
        "text":"#CDD6FE",
        "accent":"#89B4FA",
        "highlight":"#E8F1FF",
        "fill":"#45475A",
        "line":"#377B7D"
    },
    "Light":{
        "window":"#F5F5F5",
        "header": "#E5E5E5",
        "toolbar": "#D6D6D6",
        "canvas": "#FFFFFF",
        "statusbar": "#D6D6D6",
        "text": "#222222",
        "accent": "#24303B",
        "highlight":"#D9D9D9",
        "fill":"#C7BAB1",
        "line":"#343A40"
    },
    "Ocean": {
        "window": "#152238",
        "header": "#101B2D",
        "toolbar": "#203653",
        "canvas": "#0D1929",
        "statusbar": "#203653",
        "text": "#D6ECFF",
        "accent": "#3894BA",
        "highlight":"#48A892",
        "fill":"#1C385C",
        "line":"#0D5D75"
    },
    "Forest": {
        "window": "#1B2922",
        "header": "#142019",
        "toolbar": "#293D32",
        "canvas": "#101B15",
        "statusbar": "#293D32",
        "text": "#E0F0E5",
        "accent": "#8FBC8F",
        "highlight":"#72CC72",
        "fill":"#254735",
        "line":"#48A389"
    }
}

# Allows icon to be bundled
def resource_path(relative_path):
    """Get absolute path to resource, works for dev and for PyInstaller."""
    base_path = getattr(sys, '_MEIPASS', os.path.abspath("."))
    return os.path.join(base_path, relative_path)

class AsterismGUI:

    def __init__(self, root):

        # Window attributes
        self.root = root
        self.root.title("Asterism")
        self.root.geometry("1100x700")
        self.root.minsize(600,450)
        self.current_theme = "Dark"
        self.colors = THEMES[self.current_theme]
        self.root.configure(bg=self.colors["window"])

        # Set Icon
        icon_path = resource_path("AsterismIcon.png")
        icon = tk.PhotoImage(file=icon_path)
        root.iconphoto(True, icon)

        # Asterism Object
        self.map = Asterism()

        # Draw Loop variables
        self.running = True
        self.last_frame = 0
        self.frame_interval = 16        # 1000/interval = fps
        self.enabled_canvas = True

        # Bubble and connection ID
        self.bubble_id = {}
        self.connection_id = {}
        self.connection_memory = {}
        self.connection_color = None

        # variables for temp line and placement ring
        self.connection_line = None
        self.placement_guide = {}

        # Selected bubble for various use applications
        self.clicked_bubble = None
        self.selected_bubble = None
        self.selected_connection = None
        self.connecting = False
        
        # Mouse click variables
        self.left_click_timer = None
        self.left_is_holding = False
        self.right_click_timer = None
        self.right_is_holding = False

        # Mouse coordinates
        self.mouse_x = 0
        self.mouse_y = 0

        # Variable used to track bubble/connection/map positions at the beginning of movement. total movement tracked by view offset.
        # Canvas panning vars
        self.view_offset_x = 0
        self.view_offset_y = 0
        self.offset_start_x = 0
        self.offset_start_y = 0

        # Bubble / connection start values
        self.bubble_start_x = []
        self.bubble_start_y = []
        self.connection_start_x = []
        self.connection_start_y = []


        # ------------------------------
        # HEADER
        # ------------------------------

        self.header = tk.Frame(root, bg="#181825", height=65)
        self.header.pack(fill="x")

        self.title = tk.Label(
            self.header,
            text="Concept Asterism",
            font=("Arial", 22, "bold"),
            fg="#cdd6f4",
            bg="#181825"
        )
        self.title.pack(side="left", padx=20, pady=12)

        self.layer_title = tk.Label(
            self.header,
            text= self.map.layer_names[self.map.current_layer],
            font = ("Arial", 20, "bold"),
            fg = "#cdd6f4",
            bg = "#181825",
            justify = "center"
        )
        self.layer_title.pack(side="right", padx=15, pady=12)

        # ------------------------------
        # TOOLBAR
        # ------------------------------

        # Allows theme and layer manipulation

        self.toolbar = tk.Frame(root, bg="#313244", height=50)
        self.toolbar.pack(fill="x")

        self.theme_selector = ttk.Combobox(
            self.toolbar,
            values=list(THEMES.keys()),
            state="readonly",
            width=10
        )

        self.theme_selector.set(self.current_theme)
        self.theme_selector.pack(side="left", ipady = 2, padx=10, pady=8)

        self.theme_selector.bind(
            "<<ComboboxSelected>>",
            self.change_theme
        )

        tk.Button(
            self.toolbar,
            text="Cycle Layer",
            command=self.cycle_layer
        ).pack(side="left", padx=5, pady=8)

        tk.Button(
            self.toolbar,
            text="Add Layer",
            command=self.add_layer
        ).pack(side="left", padx=5, pady=8)

        tk.Button(
            self.toolbar,
            text="Remove Layer",
            command=self.delete_layer
        ).pack(side="left", padx=5, pady=8)

        tk.Button(
            self.toolbar,
            text="Save Map",
            command=self.save_map
        ).pack(side="right", padx=5, pady=8)

        tk.Button(
            self.toolbar,
            text="Load Map",
            command=self.load_map
        ).pack(side="right", padx=5, pady=8)

        # ------------------------------
        # STATUS BAR
        # ------------------------------

        self.statusbar = tk.Frame(root, bg="#313244", height=20)
        self.statusbar.pack(fill="x",side="bottom")

        self.status = tk.Label(
            self.statusbar,
            text="Ready",
            fg="#cdd6f4",
            bg="#313244"
        )
        self.status.pack(side="left", padx=3)

        self.coordinates = tk.Label(
            self.statusbar,
            text="0,0",
            fg="#cdd6f4",
            bg="#313244"
        )
        self.coordinates.pack(side="right", padx=3)

        tk.Button(
            self.statusbar,
            text = "Reset Position",
            command = self.reset_position,
        ).pack(side="right", padx = 5)

        # ------------------------------
        # CANVAS
        # ------------------------------

        self.canvas = tk.Canvas(
            root,
            bg="#11111b",
            highlightthickness=0
        )

        self.canvas.pack(
            fill="both",
            expand=True,
            padx=10,
            pady=10
        )

        # ------------------------------
        # MENUS
        # ------------------------------

        # Creates button layouts when modifying either a bubble or connection
        self.menus = AsterismBtns(self)

        # ------------------------------
        # Temporary canvas objects
        # ------------------------------

        self.connection_line = self.canvas.create_line(
            0,0,0,0,
            fill = "#5C5F72",
            width = 2,
            state = "hidden",
            smooth = True
        )


        placement_ring = self.canvas.create_oval(
            0, 0, 0, 0,
            fill = "#799ED9",
            state = "hidden"
        )
        inner_bubble = self.canvas.create_oval(
            0, 0, 0, 0,
            fill = "#9DA4B0",
            outline = "#89B4FA",
            width = 3,
            state = "hidden"
        )

        self.placement_guide = {
            "pr": placement_ring,
            "inner": inner_bubble
        }



        # ------------------------------
        # Button Binds
        # ------------------------------

        # Mouse binds for single, double clicks, & hold for left clicks
        self.canvas.bind("<Button-1>", self.left_click_press)
        self.canvas.bind("<ButtonRelease-1>", self.left_click_release)
        self.canvas.bind("<B1-Motion>", self.on_left_hold)

        # Mouse binds for single, double clicks, & hold for right clicks
        self.canvas.bind("<Button-3>", self.right_click_press)
        self.canvas.bind("<ButtonRelease-3>", self.right_click_release)
        self.canvas.bind("<B3-Motion>", self.on_right_hold)

        # Binds mouse movements to check for mouse coordinates
        self.canvas.bind("<Motion>", self.on_mouse_move)

        # Rename layer
        self.layer_title.bind("<Button-3>", self.rename_layer)

        # ------------------------------
        # TEST DATA
        # ------------------------------

        self.map.add_bubble("Hello", "#45475a", "wow", 400, 250, 48)
        self.map.add_bubble("World", "#45475a", "bop", 680, 250, 48)

        self.map.add_connection(self.map.bubbles[0], self.map.bubbles[1], "Winner", "#1C5FC9", 0)
        self.map.connections[0].modified = True

        self.start_cycle()

        self.change_theme()
        
    # ------------------------------
    # HANDLE CANVAS CLICK
    # ------------------------------

    # Checks coordinates of mouse
    def on_mouse_move(self, event):
        # set mouse coords
        self.mouse_x = event.x
        self.mouse_y = event.y
        self.coordinates.config(
            text=f"{self.mouse_x - self.view_offset_x}, {self.mouse_y - self.view_offset_y}"
        )


    # ------------------------------
    # Left Click Checker
    # ------------------------------

    def left_click_press(self, event):

        # Do nothing if canvas is disabled
        if not self.enabled_canvas:
            return

        # Reset hold and timer values. hide menus.
        self.left_is_holding = False
        self.connecting = False
        self.menus.hide_thought_menu()
        self.menus.hide_connection_menu()

        # Select bubbles or connections at this location
        self.clicked_bubble = self.find_bubble_at(event.x, event.y, 48, True)
        self.selected_connection = self.find_connection_at(event.x, event.y)

        self.left_click_timer = time.perf_counter()

    def left_click_release(self, event):

        if not self.enabled_canvas:
            return

        # single click -> connection mode
        if not self.left_is_holding:
            self.left_click_timer = None
            self.on_left_click(event)

        # hold click -> move bubble / move connection / create bubble
        else:

            self.selected_bubble = self.clicked_bubble

            # Move bubble
            if self.selected_bubble:
                # Check if drop location already has a nearby bubble, move will be canceled if so
                clicked = self.find_bubble_at(event.x, event.y, 192, False)

                # Set bubble location if drop location is not too close to another bubble
                # Change status if drop fails
                if clicked is None:

                    self.selected_bubble.x = event.x
                    self.selected_bubble.y = event.y

                    # Reset the midpoint of all connections linked to this thought
                    for connection in self.map.connections:
                        if connection.node_one == self.selected_bubble or connection.node_two == self.selected_bubble:
                            connection.reset_midpoint()
                            clicked = self.find_bubble_at(connection.x, connection.y, 48, True)
                            if clicked:
                                self.bump_connection(connection.x, connection.y, connection)

                    self.status.config(
                        text=f"Movement of {self.selected_bubble.name} completed."
                    )

                else:
                    self.status.config(
                        text=f"Movement of {self.selected_bubble.name} canceled: too close to {clicked.name}."
                    )
                # Reset Variables
                self.reset_selected()

            # Move connection
            elif self.selected_connection:

                self.bump_connection(event.x, event.y, self.selected_connection)

                self.reset_selected()

            # Create thought
            else:
                clicked = self.find_bubble_at(event.x, event.y, 192, False)

                if clicked:
                    self.status.config(
                        text=f"Could not create thought: Too close to {clicked.name}."
                    )
                    self.left_is_holding = False
                    return

                # Prompt bubble name
                name = simpledialog.askstring(
                    "New Thought",
                    "Name your new thought:"
                )

                if not name or not name.strip():
                    self.left_is_holding = False
                    return

                # Draw bubble
                self.map.add_bubble(name.capitalize(), self.colors["fill"], "Base Thought", event.x, event.y, 48)

        self.left_is_holding = False

    # ------------------------------
    # Left Click Functions
    # ------------------------------

    # Single left click function call
    # Allows for connection making.
    def on_left_click(self, event):

        if self.clicked_bubble is None:
            self.reset_selected()
            return

        # First click: select source
        if self.selected_bubble is None:
            self.selected_bubble = self.clicked_bubble

            self.connecting = True

            self.status.config(
                text=f"Source: {self.selected_bubble.name}. "
                     "Now select the DESTINATION thought."
            )

            return

        # Second click: select destination
        source = self.selected_bubble
        destination = self.clicked_bubble

        # Prevent self-connections
        if source is destination:
            messagebox.showwarning(
                "Invalid Connection",
                "A thought cannot connect to itself."
            )

            self.reset_selected()
            return

        for connection in self.map.connections:
            if connection.layer == self.map.current_layer:
                if (connection.node_one == source and connection.node_two == destination) or (connection.node_two == source and connection.node_one == destination):
                    messagebox.showwarning(
                        "Invalid Connection",
                        "A connection already exists for these thoughts."
                    )
                    self.reset_selected()
                    self.clicked_bubble = None
                    return

        # Ask user to name connection, Reset color info
        self.update_memory()
        self.connection_color = self.colors["line"]
        self.menus.new_name_slot.configure(fg = self.colors["text"], bg = self.colors["line"])
        self.menus.show_memory_menu(self.connection_memory)
        self.enabled_canvas = False


    # Left click & hold function call
    # Uses its own button bind. Allows moving thoughts.
    def on_left_hold(self, event):

        #set mouse coords
        self.mouse_x = event.x
        self.mouse_y = event.y
        self.coordinates.config(
            text=f"{self.mouse_x - self.view_offset_x}, {self.mouse_y - self.view_offset_y}"
        )

        return


    # ------------------------------
    # Right Click Checker
    # ------------------------------

    def right_click_press(self, event):

        # Do nothing if canvas is disabled
        if not self.enabled_canvas:
            return

        # Reset hold and timer values. hide menus.
        self.right_is_holding = False
        self.connecting = False

        self.menus.hide_thought_menu()
        self.menus.hide_connection_menu()

        # Select bubbles or connections at this location
        self.selected_bubble = self.find_bubble_at(event.x, event.y, 48, True)
        self.selected_connection = self.find_connection_at(event.x, event.y)

        # Set offset start values to where you clicked
        self.offset_start_x = event.x
        self.offset_start_y = event.y

        # Get initial xy values of each bubble and connection
        self.bubble_start_x.clear()
        self.bubble_start_y.clear()
        for bubble in self.map.bubbles:
            self.bubble_start_x.append(bubble.x)
            self.bubble_start_y.append(bubble.y)

        self.connection_start_x.clear()
        self.connection_start_y.clear()
        for connection in self.map.connections:
            self.connection_start_x.append(connection.x)
            self.connection_start_y.append(connection.y)

        # Start a timer
        self.right_click_timer = time.perf_counter()

    def right_click_release(self, event):

        if not self.enabled_canvas:
            return

        # single click -> bring bubble/connection menu
        if not self.right_is_holding:
            self.right_click_timer = None
            self.on_right_click()

        else:

            self.view_offset_x = self.view_offset_x + (event.x - self.offset_start_x)
            self.view_offset_y = self.view_offset_y + (event.y - self.offset_start_y)

            index = 0
            for bubble in self.map.bubbles:
                bubble.x = self.bubble_start_x[index] + (event.x - self.offset_start_x)
                bubble.y = self.bubble_start_y[index] + (event.y - self.offset_start_y)

                index += 1

            index = 0
            for connection in self.map.connections:
                connection.x = self.connection_start_x[index] + (event.x - self.offset_start_x)
                connection.y = self.connection_start_y[index] + (event.y - self.offset_start_y)

                index += 1




        self.right_is_holding = False
        self.right_click_timer = None


    # ------------------------------
    # Right Click Functions
    # ------------------------------

    # Single right click function call
    # When you click on a thought, pull up thought menu*            *incomplete
    def on_right_click(self):

        # if bubble selected, show menu
        if self.selected_bubble:
            self.menus.show_thought_menu(self.selected_bubble)
            return

        if self.selected_connection:
            self.menus.show_connection_menu(self.selected_connection)
            return

    # Right click & hold function call
    #
    def on_right_hold(self, event):

        #self.canvas.scan_dragto(event.x - self.offset_start_x, event.y - self.offset_start_y, gain=1)
        # Update bubble / connection positions based on mouse movement

        if self.right_is_holding:
            index = 0
            for bubble in self.map.bubbles:
                bubble.x = self.bubble_start_x[index] + (event.x - self.offset_start_x)
                bubble.y = self.bubble_start_y[index] + (event.y - self.offset_start_y)

                index += 1

            index = 0
            for connection in self.map.connections:
                connection.x = self.connection_start_x[index] + (event.x - self.offset_start_x)
                connection.y = self.connection_start_y[index] + (event.y - self.offset_start_y)

                index += 1

        return

    # ------------------------------
    # FIND BUBBLE OR CONNECTION UNDER MOUSE
    # ------------------------------

    # Find the bubble nearest the mouse within a given radius
    #
    def find_bubble_at(self, x, y, radius, check_self):

        # Radius standard is 48, though it may be increased if you want to avoid being too close
        greatest_distance = radius + 1
        closest_bubble = None

        # Will allow checking your own node
        if check_self:
            for bubble in reversed(self.map.bubbles):

                # Get distance
                distance = math.hypot(
                    x - bubble.x, y - bubble.y
                )

                # Find the shortest distance within the radius
                if distance <= radius and distance < greatest_distance:
                    greatest_distance = distance
                    closest_bubble = bubble

        # Will only check other non-selected thoughts
        else:
            for bubble in reversed(self.map.bubbles):

                if bubble is not self.selected_bubble:
                    # Get distance
                    distance = math.hypot(
                        x - bubble.x, y - bubble.y
                    )

                    # Find the shortest distance within the radius
                    if distance <= radius and distance < greatest_distance:
                        greatest_distance = distance
                        closest_bubble = bubble

        return closest_bubble

    def find_connection_at(self, x, y):

        greatest_distance = 41
        closest_connection = None

        for connection in reversed(self.map.connections):
            distance = math.hypot(
                x - connection.x, y - connection.y
            )

            # Find the shortest distance within the radius
            if distance <= 40 and distance < greatest_distance:
                if connection.layer == self.map.current_layer:
                    greatest_distance = distance
                    closest_connection = connection

        return closest_connection

    # ------------------------------
    # CONNECTION ADD METHODS
    # ------------------------------

    # Copy existing connection from memory
    def set_memory_connection(self, memory):

        connection = self.map.add_connection(
            self.selected_bubble,
            self.clicked_bubble,
            memory.name,
            memory.rgb,
            self.map.current_layer
        )

        self.menus.hide_memory_menu()

        # Change status message
        self.status.config(
            text=f"Created: {self.selected_bubble.name} → "
                 f"{self.clicked_bubble.name}"
        )
        if connection.rgb != self.colors["line"]:
            connection.modified = True

        self.reset_selected()
        self.clicked_bubble = None
        self.enabled_canvas = True

    # Set new connection color
    def set_color(self):

        new_color = colorchooser.askcolor(title="Change connection color")
        self.menus.new_name_slot.configure(bg = new_color[1])
        self.menus.new_name_slot.configure()
        self.connection_color = new_color[1]

    # Cancel connection creation
    def cancel_connection(self):

        self.menus.hide_memory_menu()

        self.reset_selected()
        self.clicked_bubble = None
        self.enabled_canvas = True

    # Create connection with given name and color
    def create_connection(self):

        connection = self.map.add_connection(
            self.selected_bubble,
            self.clicked_bubble,
            self.menus.new_name_slot.get().capitalize(),
            self.connection_color,
            self.map.current_layer
        )

        if self.connection_color != self.colors["line"]:
            connection.modified = True

        self.menus.hide_memory_menu()

        self.reset_selected()
        self.clicked_bubble = None
        self.enabled_canvas = True

    # Add a new layer
    def add_layer(self):
        name = simpledialog.askstring(
            "New Layer",
            "Name new layer:"
        )

        if not name or not name.strip():
            self.left_is_holding = False
            return


        self.map.current_layer = len(self.map.layer_names)
        self.map.layer_names.append(name.capitalize())


    # ------------------------------
    # ELEMENT REMOVAL
    # ------------------------------

    # Deletes the selected bubble.
    def delete_thought(self):
        # Check for selected bubble
        if self.selected_bubble is None:
            return

        # Delete bubble ids
        ids = self.bubble_id.pop(self.selected_bubble)
        self.canvas.delete(ids["oval"])
        self.canvas.delete(ids["text"])

        # Delete bubble from map, reset variables
        for connection in reversed(self.map.connections):
            if connection.node_one == self.selected_bubble or connection.node_two == self.selected_bubble:
                ids = self.connection_id.pop(connection)
                self.canvas.delete(ids["line"])
                self.canvas.delete(ids["text"])

        self.map.remove_bubble(self.selected_bubble)
        self.reset_selected()

        self.menus.hide_thought_menu()

    # Deletes the selected connection
    def delete_connection(self):

        if self.selected_connection is None:
            return

        # Delete connection ids
        ids = self.connection_id.pop(self.selected_connection)
        self.canvas.delete(ids["line"])
        self.canvas.delete(ids["text"])

        self.map.remove_connection(self.selected_connection)
        self.reset_selected()

        self.menus.hide_connection_menu()

    # Delete layer, remove all connections in that layer, then backup a layer
    def delete_layer(self):

        # Check for last layer -> fails if so
        if len(self.map.layer_names) <= 1:
            self.status.config(
                text=f"Failed to remove {self.map.layer_names[0]} layer. Can't remove last layer"
            )
            return

        # Delete connections in layer
        for connection in self.map.connections[:]:
            if connection.layer > self.map.current_layer:
                connection.layer -= 1
            elif connection.layer == self.map.current_layer:
                ids = self.connection_id.pop(connection)
                self.canvas.delete(ids["line"])
                self.canvas.delete(ids["text"])
                self.map.remove_connection(connection)

        # Pop layer
        self.map.layer_names.pop(self.map.current_layer)

        # Set current layer 1 lower if possible
        if self.map.current_layer!= 0:
            self.map.current_layer -= 1

    # ------------------------------
    # Utility Methods
    # ------------------------------

    # Move connection if inside bubble
    def bump_connection(self, event_x, event_y, connection):
        clicked = self.find_bubble_at(event_x, event_y, 80, True)

        if clicked:
            multiplier = 80 / math.hypot(
                clicked.x - event_x,
                clicked.y - event_y
            )

            # Adjust the selected connection coords outside the bubble
            connection.x = clicked.x + ((
                     event_x - clicked.x)) * multiplier
            connection.y = clicked.y + ((
                     event_y - clicked.y)) * multiplier

        else:
            connection.x = event_x
            connection.y = event_y

    # Change description of a given thought on keystroke
    def update_desc(self, event):
        if self.selected_bubble:
            self.selected_bubble.description = self.menus.description_text.get("1.0", "end-1c")
        elif self.selected_connection:
            self.selected_connection.description = self.menus.con_description_text.get("1.0", "end-1c")

    # Change the selected thought name on keystroke
    def update_name(self, event):
        if self.selected_bubble:
            self.selected_bubble.name = self.menus.thought_name_slot.get().capitalize()
        elif self.selected_connection:
            self.selected_connection.name = self.menus.connection_name_slot.get().capitalize()

    def change_color(self):
        new_color = colorchooser.askcolor(title = "Change connection color")
        if new_color:
            if self.selected_bubble:
                self.selected_bubble.rgb = new_color[1]
                self.selected_bubble.modified = True
            elif self.selected_connection:
                self.selected_connection.rgb = new_color[1]
                self.selected_connection.modified = True

    def reset_color(self):
        if self.selected_bubble:
            self.selected_bubble.rgb = self.colors["fill"]
            self.selected_bubble.modified = False
        if self.selected_connection:
            self.selected_connection.rgb = self.colors["line"]
            self.selected_connection.modified = False


    # Reset variable values if you use a different function midway
    # This function needs a bit of a rework. Don't mind it yet.
    def reset_selected(self):
        self.selected_bubble = None
        self.selected_connection = None

    # sets 'camera' back to base position
    def reset_position(self):
        for bubble in self.map.bubbles:
            bubble.x = bubble.x - self.view_offset_x
            bubble.y = bubble.y - self.view_offset_y
        for connection in self.map.connections:
            connection.x = connection.x - self.view_offset_x
            connection.y = connection.y - self.view_offset_y

        self.view_offset_x = 0
        self.view_offset_y = 0

    def cycle_layer(self):
        if self.map.current_layer >= len(self.map.layer_names) - 1:
            self.map.current_layer = 0

        else: self.map.current_layer += 1

    def rename_layer(self, event):
        name = simpledialog.askstring(
            "Rename layer:",
            "Rename layer:"
        )
        if not name or not name.strip():
            return

        self.map.layer_names[self.map.current_layer] = name.capitalize()

    # ------------------------------
    # CHANGE THEME
    # ------------------------------

    # Modifies Asterism color theme to the chosen theme
    def change_theme(self, event = None):
        self.current_theme = self.theme_selector.get()

        self.colors = THEMES[self.current_theme]

        self.connection_color = self.colors["line"]

        self.root.configure(bg = self.colors["window"])                                 # Canvas colors
        self.canvas.configure(bg = self.colors["canvas"])

        self.header.configure(bg = self.colors["header"])                               # Header and titles
        self.title.configure(fg = self.colors["text"], bg = self.colors["header"])
        self.layer_title.configure(fg = self.colors["text"], bg = self.colors["header"])

        self.toolbar.configure(bg = self.colors["toolbar"])                             # Toolbar and buttons

        self.statusbar.configure(bg = self.colors["statusbar"])                         # Statusbar and info
        self.status.configure(fg = self.colors["text"], bg = self.colors["statusbar"])
        self.coordinates.configure(fg = self.colors["text"], bg = self.colors["statusbar"])

        self.canvas.itemconfigure(self.connection_line, fill = self.colors["fill"])     # Suggestion line / circle
        self.canvas.itemconfigure(self.connection_line, fill=self.colors["fill"])
        self.canvas.itemconfigure(self.placement_guide["pr"], fill=self.colors["window"])
        self.canvas.itemconfigure(self.placement_guide["inner"], outline = self.colors["accent"],fill=self.colors["fill"])

        self.menus.configure_colors(
            self.colors["text"],
            self.colors["window"],
            self.colors["statusbar"]
        )

        # Retheme bubbles
        for bubble in self.map.bubbles:
            ids = self.bubble_id[bubble]
            if not bubble.modified:
                bubble.rgb = self.colors["fill"]
            self.canvas.itemconfigure(
                ids["text"],
                fill = self.colors["text"]
            )

        # Retheme connections
        for connection in self.map.connections:
            ids = self.connection_id[connection]
            if not connection.modified:
                connection.rgb = self.colors["line"]
            self.canvas.itemconfigure(
                ids["text"],
                fill = self.colors["text"]
            )



    # ------------------------------
    # DRAW FUNCTIONS
    # ------------------------------

    def draw_map(self):

        # Set layer name to current layer
        self.layer_title.config(
            text=self.map.layer_names[self.map.current_layer]
        )

        # Draw thought connection line
        if self.connecting:
            # Update temp line
            self.canvas.coords(
                self.connection_line,
                self.selected_bubble.x,
                self.selected_bubble.y,
                self.mouse_x,
                self.mouse_y
            )

            self.canvas.itemconfigure(
                self.connection_line,
                state="normal"
            )

        # Shows Line as you are moving it
        elif self.selected_connection and self.left_is_holding:
            # Show end line
            self.canvas.coords(
                self.connection_line,
                self.selected_connection.node_one.x,
                self.selected_connection.node_one.y,
                ((self.mouse_x * 2 + self.selected_connection.node_one.x) / 3),
                ((self.mouse_y * 2 + self.selected_connection.node_one.y) / 3),
                self.mouse_x,
                self.mouse_y,
                ((self.mouse_x * 2 + self.selected_connection.node_two.x) / 3),
                ((self.mouse_y * 2 + self.selected_connection.node_two.y) / 3),
                self.selected_connection.node_two.x,
                self.selected_connection.node_two.y,
            )
            self.canvas.itemconfigure(
                self.connection_line,
                state="normal"
            )
        else:
            self.canvas.itemconfigure(
                self.connection_line,
                state="hidden"
            )


        ids = self.placement_guide

        # Draw bubble placement and minimum distance ring
        if self.left_is_holding and self.selected_connection is None:

            # Placement Ring - How close a bubble can be placed to another
            self.canvas.coords(
                ids["pr"],
                self.mouse_x - 144, self.mouse_y - 144,
                self.mouse_x + 144, self.mouse_y + 144
            )
            self.canvas.itemconfigure(
                ids["pr"],
                state="normal"
            )

            self.canvas.coords(
                ids["inner"],
                self.mouse_x - 48, self.mouse_y - 48,
                self.mouse_x + 48, self.mouse_y + 48
            )
            self.canvas.itemconfigure(
                ids["inner"],
                state="normal"
            )
        else:
            self.canvas.itemconfigure(
                ids["pr"],
                state="hidden"
            )
            self.canvas.itemconfigure(
                ids["inner"],
                state="hidden"
            )

        # Draw connections first.
        for connection in self.map.connections:

            self.bump_connection(connection.x, connection.y, connection)
            # If connection does not have a set of IDs, create them
            if connection not in self.connection_id:
                self.id_connection(connection)

            # Filter out connections not in this layer.
            if connection.layer == self.map.current_layer:

                # Update connection IDs, then use them
                self.update_connection(connection)
                ids = self.connection_id[connection]

                # Reveal connections in current layer
                self.canvas.itemconfigure(ids["line"], state = "normal")
                self.canvas.itemconfigure(ids["text"], state = "normal")

            elif connection in self.connection_id:

                ids = self.connection_id[connection]

                # Hide connections outside of current layer
                self.canvas.itemconfigure(ids["line"], state="hidden")
                self.canvas.itemconfigure(ids["text"], state="hidden")

        for bubble in self.map.bubbles:

            if bubble not in self.bubble_id:
                self.id_bubble(bubble)

            self.update_bubble(bubble)



    # Adds rendered objects for new bubble
    def id_bubble(self, bubble):

        # Create oval object
        oval = self.canvas.create_oval(
            bubble.x - bubble.radius,
            bubble.y - bubble.radius,
            bubble.x - bubble.radius,
            bubble.y - bubble.radius,
            fill = bubble.rgb,
            outline = "#89B4FA",
            width = 3
        )

        # Create text object
        text = self.canvas.create_text(
            bubble.x,
            bubble.y,
            text = bubble.name,
            fill = self.colors["text"],
            font = ("Arial", 11, "bold"),
            width = 85
        )

        # Set bubble ids
        self.bubble_id[bubble] = {
            "oval": oval,
            "text": text
        }

    # Update existing bubble rendering object
    def update_bubble(self, bubble):

        ids = self.bubble_id[bubble]

        # Update oval position
        self.canvas.coords(
            ids["oval"],
            bubble.x - bubble.radius,
            bubble.y - bubble.radius,
            bubble.x + bubble.radius,
            bubble.y + bubble.radius,
        )

        # Update text position
        self.canvas.coords(
            ids["text"],
            bubble.x,
            bubble.y
        )

        # Change outline if selected
        if bubble is self.selected_bubble or bubble is self.clicked_bubble:
            outline = self.colors["highlight"]
            width = 5
        else:
            outline = self.colors["accent"]
            width = 3

        # Update oval color
        self.canvas.itemconfigure(
            ids["oval"],
            fill = bubble.rgb,
            outline = outline,
            width = width
        )

        # Update text
        self.canvas.itemconfigure(
            ids["text"],
            text = bubble.name
        )

    # Adds rendered objects for new connection
    def id_connection(self, connection):

        x1 = connection.node_one.x
        y1 = connection.node_one.y
        x2 = connection.node_two.x
        y2 = connection.node_two.y

        # Get the midpoints
        midpoint_x = int((x1 + x2) / 2)
        midpoint_y = int((y1 + y2) / 2)

        points = [x1, y1, midpoint_x, midpoint_y, x2, y2]
        # Create line object
        line = self.canvas.create_line(
            points,
            fill = connection.rgb,
            width = 2,
            arrow = tk.LAST,
            splinesteps= 60,
            smooth = True,
        )



        # Create text object at midpoints
        text = self.canvas.create_text(
            midpoint_x,
            midpoint_y,
            text = connection.name,
            fill = "#A6ADC8",
            font = ("Arial", 11, "bold"),
        )

        self.connection_id[connection] = {
            "line": line,
            "text": text
        }

    # Changes connections based on coordinates of the original in the map
    def update_connection(self, connection):

        ids = self.connection_id[connection]

        # Gather x-y coords of each node.
        # adding midpoints 1 and 3 makes the curve less smooth so the names stay close to the line.
        x1 = connection.node_one.x
        y1 = connection.node_one.y
        mid_x1 = (connection.x * 2 + connection.node_one.x) / 3
        mid_y1 = (connection.y * 2 + connection.node_one.y) / 3
        mid_x2 = connection.x
        mid_y2 = connection.y
        mid_x3 = (connection.x * 2 + connection.node_two.x) / 3
        mid_y3 = (connection.y * 2 + connection.node_two.y) / 3
        x2 = connection.node_two.x
        y2 = connection.node_two.y

        # Update line position
        self.canvas.coords(
            ids["line"],
            x1, y1, mid_x1, mid_y1, mid_x2, mid_y2, mid_x3, mid_y3, x2, y2
        )

        # Update text position
        self.canvas.coords(
            ids["text"],
            mid_x2,
            mid_y2
        )

        # Update line
        self.canvas.itemconfigure(
            ids["line"],
            fill = connection.rgb
        )

        # Update text
        self.canvas.itemconfigure(
            ids["text"],
            text = connection.name
        )

        # This prevents it from laying on top of thoughts
        self.canvas.tag_lower(ids["line"])
        self.canvas.tag_raise(ids["line"], self.placement_guide["pr"])
        self.canvas.tag_raise(ids["text"])

    # Check for each unique connection name / color combo
    def update_memory(self):

        current_layer_connections = []
        for connection in self.map.connections:
            if connection.layer == self.map.current_layer:
                current_layer_connections.append(connection)

        self.connection_memory = self.add_memory(current_layer_connections)

    # Recursively reduce the remaining list til you only have unique connections left
    def add_memory(self, connections):

        if not connections:
            return []

        first_connection = connections[0]

        remaining_connections = [
            connection
            for connection in connections[1:]
                if connection.name != first_connection.name
                   or connection.rgb != first_connection.rgb]

        return [first_connection] + self.add_memory(remaining_connections)


    # ------------------------------
    # DRAW CYCLE FUNCTIONS
    # ------------------------------

    # Starts animation cycle
    def start_cycle(self):
        self.last_frame = time.perf_counter()
        self.draw_cycle()

    # Starts an animation cycle currently 60 fps
    def draw_cycle(self):
        if not self.running:
            return

        current_time = time.perf_counter()

        if self.left_click_timer:       # Check for hold
            if current_time - self.left_click_timer > 0.1:
                self.left_is_holding = True
                self.left_click_timer = None

        if self.right_click_timer:      # Check for hold
            if current_time - self.right_click_timer > 0.1:
                self.right_is_holding = True
                self.right_click_timer = None

        dt = current_time - self.last_frame
        self.last_frame = current_time

        # Draws canvas
        self.draw_map()
        self.root.after(self.frame_interval, self.draw_cycle)


    # ------------------------------
    # SAVE / LOAD
    # ------------------------------

    def save_map(self):

        data = {
            "current_layer": self.map.current_layer,
            "layers": self.map.layer_names,
            "theme": self.current_theme,
            "x_offset": self.view_offset_x,
            "y_offset": self.view_offset_y,
            "thoughts": [],
            "connections": []
        }

        # Save thoughts
        for i, thought in enumerate(self.map.bubbles):
            data["thoughts"].append({
                "id": i,
                "name": thought.name,
                "rgb": thought.rgb,
                "description": thought.description,
                "x": thought.x,
                "y": thought.y,
                "radius": thought.radius,
                "modified": thought.modified
            })

        # Save connections
        for connection in self.map.connections:
            data["connections"].append({
                "name": connection.name,
                "rgb": connection.rgb,
                "description": connection.description,
                "layer": connection.layer,
                "node_one": self.map.bubbles.index(connection.node_one),
                "node_two": self.map.bubbles.index(connection.node_two),
                "x": connection.x,
                "y": connection.y,
                "modified": connection.modified
            })

        filepath = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[
                ("Map files", "*.json"),
                ("All files", "*.*")
            ]
        )

        if not filepath:
            return

        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4)

    def load_map(self):

        filepath = filedialog.askopenfilename(
            filetypes=[
                ("Map files", "*.json"),
                ("All files", "*.*")
            ]
        )

        if not filepath:
            return

        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)

        # Clear map and canvas ids
        self.map.bubbles.clear()
        self.map.connections.clear()
        self.bubble_id.clear()
        self.connection_id.clear()
        self.canvas.delete("all")

        self.map.layer_names = data["layers"]

        # Redraw Temp objects
        self.connection_line = self.canvas.create_line(
            0, 0, 0, 0,
            fill="#5C5F72",
            width=2,
            state="hidden",
            smooth=True
        )

        placement_ring = self.canvas.create_oval(
            0, 0, 0, 0,
            fill="#799ED9",
            state="hidden"
        )
        inner_bubble = self.canvas.create_oval(
            0, 0, 0, 0,
            fill="#9DA4B0",
            outline="#89B4FA",
            width=3,
            state="hidden"
        )

        self.placement_guide = {
            "pr": placement_ring,
            "inner": inner_bubble
        }

        # Set to saved layer
        self.map.current_layer = data["current_layer"]

        # Set theme
        self.theme_selector.set(data["theme"])

        # Set offset
        self.view_offset_x = data["x_offset"]
        self.view_offset_y = data["y_offset"]

        # Recreate thoughts
        for saved_thought in data["thoughts"]:
            thought = Thought(
                name=saved_thought["name"],
                rgb=saved_thought["rgb"],
                description=saved_thought["description"],
                x=saved_thought["x"],
                y=saved_thought["y"],
                radius=saved_thought["radius"],
            )

            thought.modified = saved_thought.get("modified", False)

            self.map.bubbles.append(thought)

            self.id_bubble(thought)

        # Recreate connections
        for saved_connection in data["connections"]:
            node_one = self.map.bubbles[saved_connection["node_one"]]
            node_two = self.map.bubbles[saved_connection["node_two"]]

            connection = Connection(
                node_one=node_one,
                node_two=node_two,
                name=saved_connection["name"],
                rgb=saved_connection["rgb"],
                layer=saved_connection["layer"]
            )

            connection.description = saved_connection["description"]
            connection.modified = saved_connection.get("modified", False)

            # Restore connection's saved position
            connection.x = saved_connection["x"]
            connection.y = saved_connection["y"]

            self.map.connections.append(connection)

            self.id_connection(connection)

        self.change_theme()