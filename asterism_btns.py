import tkinter as tk
from tkinter import ttk


# noinspection unbound-local-variable
class AsterismBtns:

    def __init__(self, gui):

        self.gui = gui
        self.canvas = gui.canvas

        self.create_thought_menu()
        self.create_connection_menu()
        self.create_memory_menu()

        # Setup style
        self.style = ttk.Style()
        self.style.theme_use("clam")

        # -- Standard Button Styling --#
        self.style.configure(
            "TButton",
            font = ("Arial", 10),
            relief = "flat",
            foreground = "#CDD6FE",
            background = "#1E1E2E",
            width = 10,
            padding = 2
        )
        self.style.map(
            'TButton',
            relief = [("pressed", "flat")],
            foreground = [("pressed", "#1E1E2E")],
            background = [("pressed", "#CDD6FE")],
        )

        self.style.configure(
            "ConMenu.TButton",
            width = 15
        )

        #-- Delete Button --#
        self.style.configure(
            "Delete.TButton",
            foreground = "#E3C5BF",
            background = "#AB3318",
        )
        self.style.map(
            'Delete.TButton',
            foreground = [("pressed", "#F5F5F5")],
            background = [("pressed", "#FF4117")],
        )

        #-- Scrollbar --#
        self.style.configure(
            "TScrollbar",
            width = 10,
        )


    # ------------------------------
    # THOUGHT MENU
    # ------------------------------

    def create_thought_menu(self):

        self.thought_menu = tk.Frame(
            self.canvas,
            bg = "#313244",
            highlightbackground = "#CDD6FE",
            highlightcolor = "#CDD6FE",
            highlightthickness = 2,
            width = 0,      # Width simply needs to exist
        )
        self.thought_menu.place_forget()

        # Allows customization of thought color
        tho_color_btn = ttk.Button(
            self.thought_menu,
            text = "Color",
            command = self.gui.change_color
        )
        tho_color_btn.grid(row= 0, column= 0, padx = 4, pady = 4, sticky="nsew")

        # Allows you to rename thought
        self.thought_name_slot = tk.Entry(
            self.thought_menu,
            width = 10,
            font = ("Arial", 10, "bold"),
            relief = "flat",
            justify = "center",
            fg = "#CDD6FE",
            bg = "#1E1E2E",
            insertbackground="#CDD6FE"
        )
        self.thought_name_slot.grid(row=0, column=1, ipadx = 3, ipady = 3,padx = (0, 4), pady = 4, sticky="nsew")
        self.thought_name_slot.bind("<KeyRelease>", self.gui.update_name)

        # Focus on this thought, revealing all connections splayed out. stub
        reset_btn = ttk.Button(
            self.thought_menu,
            text = "Reset Color",
            command = self.gui.reset_color
        )
        reset_btn.grid(row=1, column=0, padx = 4, pady = (0, 4), sticky="nsew")


        # Deletes this thought, will add a confirmation prompt later
        tho_del_btn = ttk.Button(
            self.thought_menu,
            text = "Delete",
            command = self.gui.delete_thought,
            style = "Delete.TButton"
        )
        tho_del_btn.grid(row=1, column=1, padx = (0, 4), pady = (0, 4), sticky="nsew")


        # Text box for a thoughts description/details
        self.description_text = tk.Text(self.thought_menu, width= 20, height=7, wrap="word", takefocus= False)
        self.description_text.grid(row= 2,column= 0, columnspan= 2, pady= (0, 4))

        # Bind key release to save text
        self.description_text.bind("<KeyRelease>", self.gui.update_desc)


    # ------------------------------
    # CONNECTION MENU
    # ------------------------------

    def create_connection_menu(self):

        self.connection_menu = tk.Frame(
            self.canvas,
            bg="#313244",
            highlightbackground="#CDD6FE",
            highlightcolor="#CDD6FE",
            highlightthickness=2,
            width=0,  # Width simply needs to exist
        )
        self.connection_menu.place_forget()

        self.connection_name_slot = tk.Entry(
            self.connection_menu,
            width=15,
            font=("Arial", 10, "bold"),
            relief="flat",
            justify="center",
            fg="#CDD6FE",
            bg="#1E1E2E",
            insertbackground = "#CDD6FE"
        )
        self.connection_name_slot.grid(row=0, column=0, ipadx=3, ipady=3, padx=4, pady=4, sticky="w")
        self.connection_name_slot.bind("<KeyRelease>", self.gui.update_name)

        # Allows customization of thought color
        color_btn = ttk.Button(
            self.connection_menu,
            text="Color",
            style = "ConMenu.TButton",
            command = self.gui.change_color
        )
        color_btn.grid(row=1, column=0, padx=4, pady=(0, 4), sticky="w")

        # Reset color customization
        reset_btn = ttk.Button(
            self.connection_menu,
            text="Reset Color",
            command=self.gui.reset_color,
            style="ConMenu.TButton",
        )
        reset_btn.grid(row=2, column=0, padx=4, pady=(0, 4), sticky="w")

        # Deletes this connection, will add a confirmation prompt later
        con_del_btn = ttk.Button(
            self.connection_menu,
            text = "Delete",
            command = self.gui.delete_connection,
            style = "Delete.TButton",
            width=15
        )
        con_del_btn.grid(row=3, column=0, padx =4, pady =(0, 4), sticky="w")


        # Text box for a connections description/details
        self.con_description_text = tk.Text(self.connection_menu, width= 14, height=3, wrap="word", takefocus= False)
        self.con_description_text.grid(row= 4,column= 0, padx=3, pady= (0, 4), sticky="w")

        # Bind key release to save text
        self.con_description_text.bind("<KeyRelease>", self.gui.update_desc)

    def create_memory_menu(self):

        # Frame for whole menu
        self.memory_menu = tk.Frame(
            self.canvas,
            highlightthickness=2,
            width = 0
        )
        self.memory_menu.place_forget()

        self.prompt_label = tk.Label(
            self.memory_menu,
            text = "Create Connection",
            font = ("Arial", 10, "bold"),
            fg="#cdd6f4",
            bg="#181825"
        )
        self.prompt_label.grid(row=0, column=0, padx=4, pady=(0, 4), sticky="w")

        # Frame for connection memory
        self.memory_frame = tk.Frame(
            self.memory_menu,
            width = 90,
            height = 140
        )
        self.memory_frame.grid(row = 1, column = 0, rowspan = 4, padx = 4, pady = 4, sticky = "nsew")
        self.memory_frame.grid_propagate(False)     # Fix size

        # Canvas holds scrollbar and inner frame
        self.memory_canvas = tk.Canvas(
            self.memory_frame,
            width = 0,
            height = 80,
            highlightthickness = 0
        )
        self.memory_canvas.grid(row = 0, column = 0, sticky = "nsew")

        self.memory_scrollbar = ttk.Scrollbar(
            self.memory_frame,
            orient = "vertical",

            command = self.memory_canvas.yview
        )
        self.memory_scrollbar.grid(row = 0, column = 1, sticky = "ns")

        self.memory_frame.grid_rowconfigure(0, weight=1)
        self.memory_frame.grid_columnconfigure(0, weight=1)

        # Set bar to scroll inner frame
        self.memory_canvas.configure(
            yscrollcommand=self.memory_scrollbar.set
        )

        # Inner frame holds your memory widgets
        self.memory_connections = tk.Frame(
            self.memory_canvas,
        )


        self.memory_connections_window = self.memory_canvas.create_window(
             (0, 0),
             window=self.memory_connections,
             anchor="nw"
         )

        # Update scroll region whenever the inner frame changes size
        self.memory_connections.bind(
            "<Configure>",
            lambda event: self.memory_canvas.configure(
                scrollregion=self.memory_canvas.bbox("all")
            )
        )

        self.memory_canvas.bind(
            "<MouseWheel>",
            lambda event: self.memory_canvas.yview_scroll(
                -1 * (event.delta // 120),
                "units"
            )
        )

        self.new_name_slot = tk.Entry(
            self.memory_menu,
            width=10,
            font=("Arial", 10, "bold"),
            relief="flat",
            justify="center",
            fg="#CDD6FE",
            bg="#1E1E2E",
            insertbackground="#CDD6FE"
        )
        self.new_name_slot.grid(row=1, column=1, ipadx=3, ipady=3, padx= (0, 4), pady=4, sticky="ew")

        # Allows customization of thought color
        color_btn = ttk.Button(
            self.memory_menu,
            text="Color",
            command = self.gui.set_color
        )
        color_btn.grid(row=2, column=1, padx= (0, 4), pady=(0, 4), sticky="ew")
        set_btn = ttk.Button(
            self.memory_menu,
            text="Cancel",
            command=self.gui.cancel_connection
        )
        set_btn.grid(row=3, column=1, padx=(0, 4), pady=(0, 4), sticky="ew")
        set_btn = ttk.Button(
            self.memory_menu,
            text="Create",
            command=self.gui.create_connection
        )
        set_btn.grid(row=4, column=1, padx= (0, 4), pady=(0, 4), sticky="ew")

    # ------------------------------
    # MENU SHOW AND HIDE
    # ------------------------------
    
    def show_thought_menu(self, bubble):
        
        self.thought_menu.place(x = bubble.x + 65, y = bubble.y - 50)

        # Change name and description to match current bubble
        self.thought_name_slot.delete(0, tk.END)
        self.thought_name_slot.insert(0, bubble.name)

        self.description_text.delete("1.0", "end")
        self.description_text.insert("1.0", bubble.description)

    def hide_thought_menu(self):

        self.thought_menu.place_forget()



    def show_connection_menu(self, connection):

        self.connection_menu.place(x = connection.x + 65, y = connection.y - 50)

        # Change name and description to match current connection
        self.connection_name_slot.delete(0, tk.END)
        self.connection_name_slot.insert(0, connection.name)

        self.con_description_text.delete("1.0", "end")
        self.con_description_text.insert("1.0", connection.description)

    def hide_connection_menu(self):

        self.connection_menu.place_forget()



    def show_memory_menu(self, memories):

        for widget in self.memory_connections.winfo_children():
            widget.destroy()

        for i, memory in enumerate(memories):
            label = tk.Label(
                self.memory_connections,
                width = 2,
                height = 1,
                bg=memory.rgb
            )
            label.grid(row = i, column = 1, padx = 2, pady = (0,2), sticky = "nsew")
            button = ttk.Button(
                self.memory_connections,
                text = memory.name,
                command = lambda m = memory: self.gui.set_memory_connection(m)
            )
            button.grid(row = i, column = 0, pady = (0,2), sticky = "w")

        self.memory_menu.place(x = self.canvas.winfo_width() / 2, y = self.canvas.winfo_height() / 2)


    def hide_memory_menu(self):
        self.memory_menu.place_forget()



    # Changes colors of menus to those of the selected theme
    def configure_colors(self, text, window, statusbar):
        self.style.configure(
            "TButton",
            foreground = text,
            background = window
        )
        self.style.map(
            "TButton",
            foreground = [("pressed", window)],
            background = [("pressed", text)]
        )
        self.thought_menu.configure(
            bg = statusbar,
            highlightbackground = text,
            highlightcolor = text
        )
        self.thought_name_slot.configure(
            fg = text,
            bg = window,
            insertbackground= text
        )
        self.description_text.configure(
            fg = statusbar,
            bg = text,
            insertbackground=statusbar
        )
        self.connection_menu.configure(
            bg = statusbar,
            highlightbackground = text,
            highlightcolor = text
        )
        self.connection_name_slot.configure(
            fg=text,
            bg=window,
            insertbackground=text
        )
        self.con_description_text.configure(
            fg=statusbar,
            bg=text,
            insertbackground=statusbar
        )
        self.memory_menu.configure(
            bg = statusbar,
            highlightbackground = text,
            highlightcolor = text
        )
        self.prompt_label.configure(
            bg = statusbar,
            fg = text,
        )
        self.new_name_slot.configure(
            fg = self.gui.connection_color,
            bg = text,
            insertbackground=statusbar
        )
        self.memory_frame.configure(
            bg = statusbar,
        )
        self.memory_connections.configure(
            bg = statusbar,
        )
        self.memory_canvas.configure(
            bg = statusbar,
        )