import tkinter as tk
from tkinter import messagebox, filedialog, ttk
from PIL import Image, ImageTk
from db import connect_db
import hashlib
import secrets
import hmac
import os

# APPLICATION SETTINGS AND Screen design=========================================================

root = tk.Tk()
root.title("Taxi Booking System")

# Get the screen dimensions for positioning and background image sizing
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()

# Open in a maximized window while keeping the Windows title bar visible
root.state("zoomed")
root.resizable(True, True)

DARK = "#101827"
FIELD = "#1F2937"
YELLOW = "#FFBF00"
WHITE = "#FFFFFF"
GRAY = "#B8C0D0"
SIDEBAR = "#080F1D"

IMAGE_FOLDER = "images"



# PASSWORD SECURITY =========================================================

def hash_password(password, salt=None):
    """Create a salted PBKDF2 password hash."""
    if salt is None:
        salt = secrets.token_hex(16)

    password_hash = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        bytes.fromhex(salt),
        200000
    ).hex()

    return password_hash, salt


def verify_password(password, stored_hash, salt):
    """Check an entered password against the stored hash."""
    calculated_hash, _ = hash_password(password, salt)
    return hmac.compare_digest(calculated_hash, stored_hash)



# GENERALIZATION / INHERITANCE=========================================================

class User:
    def __init__(self, username="", password=""):
        self.username = username
        self.password = password


class Customer(User):
    pass


class Driver(User):
    pass


class Admin(User):
    pass


selected_role = "Customer"
selected_user = Customer()



# BACKGROUND IMAGE=========================================================

background_path = os.path.join(IMAGE_FOLDER, "background.png")

if not os.path.exists(background_path):
    messagebox.showerror(
        "Missing Image",
        "The file images/background.png was not found."
    )
    root.destroy()
    raise SystemExit

background = Image.open(background_path)
background = background.resize(
    (screen_width, screen_height),
    Image.Resampling.LANCZOS
)
background_image = ImageTk.PhotoImage(background)

background_label = tk.Label(root, image=background_image)
background_label.place(
    x=0, y=0, width=screen_width, height=screen_height
)



# LOGIN CARD=========================================================

card_width = int(screen_width * 0.42)
card_height = int(screen_height * 0.88)

login_frame = tk.Frame(root, bg=DARK)
login_frame.place(
    x=int(screen_width * 0.52),
    y=int(screen_height * 0.06),
    width=card_width,
    height=card_height
)
login_frame.pack_propagate(False)



# ROLE TAB FRAME AND PNG ICONS =========================================================

tab_frame = tk.Frame(login_frame, bg=FIELD)
tab_frame.pack(fill="x", padx=25, pady=(20, 15))


def load_role_icon(filename):
    image_path = os.path.join(IMAGE_FOLDER, filename)

    if not os.path.exists(image_path):
        raise FileNotFoundError(
            f"Required image was not found: {image_path}"
        )

    image = Image.open(image_path).convert("RGBA")
    image = image.resize((32, 32), Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(image)


try:
    customer_icon = load_role_icon("customer_simple.png")
    admin_icon = load_role_icon("admin_simple.png")
    driver_icon = load_role_icon("driver_simple.png")
except Exception as error:
    messagebox.showerror("Image Error", str(error))
    root.destroy()
    raise SystemExit



# LOGIN TITLE AND SUBTITLE =========================================================

login_title = tk.Label(
    login_frame,
    text="Customer Login",
    font=("Arial", 30, "bold"),
    fg=WHITE,
    bg=DARK
)
login_title.pack(pady=(5, 0))

subtitle = tk.Label(
    login_frame,
    text="Access your customer account",
    font=("Arial", 14),
    fg=GRAY,
    bg=DARK
)
subtitle.pack(pady=(0, 20))



# SEPARATE CUSTOMER, DRIVER AND ADMIN DASHBOARDS =========================================================

def open_dashboard(user):
    """
    Open a different dashboard depending on the logged-in user's role.
    The dashboard pages below are interface pages.
    """

    root.withdraw()

    role = user["role"]
    name = user["full_name"]

    dashboard = tk.Toplevel(root)
    dashboard.title(f"TaxiRide - {role} Dashboard")
    dashboard.configure(bg=DARK)
    # Open the dashboard maximized with minimize, maximize and close buttons
    dashboard.state("zoomed")
    dashboard.resizable(True, True)

    # ---------------- LOGOUT ----------------

    def logout():
        answer = messagebox.askyesno(
            "Logout",
            "Are you sure you want to logout?",
            parent=dashboard
        )

        if answer:
            dashboard.destroy()

            # Restore the login window in maximized mode after logout
            root.deiconify()
            root.state("zoomed")
            root.resizable(True, True)
            root.lift()

    dashboard.protocol("WM_DELETE_WINDOW", logout)

    # ---------------- MAIN LAYOUT ----------------

    main_frame = tk.Frame(dashboard, bg=DARK)
    main_frame.pack(fill="both", expand=True)

    sidebar = tk.Frame(main_frame, bg=SIDEBAR, width=220)
    sidebar.pack(side="left", fill="y")
    sidebar.pack_propagate(False)

    content_area = tk.Frame(main_frame, bg=DARK)
    content_area.pack(side="left", fill="both", expand=True)

    # ---------------- SIDEBAR BRAND ----------------

    logo = tk.Label(
        sidebar,
        text="🚕\nTaxiRide",
        font=("Arial", 23, "bold"),
        fg=YELLOW,
        bg=SIDEBAR,
        justify="center"
    )
    logo.pack(pady=(30, 35))

    # ---------------- HEADER ----------------

    header = tk.Frame(content_area, bg=DARK, height=85)
    header.pack(fill="x", padx=25, pady=(12, 5))
    header.pack_propagate(False)

    heading = tk.Label(
        header,
        text=f"Welcome, {name}!",
        font=("Arial", 24, "bold"),
        fg=WHITE,
        bg=DARK
    )
    heading.pack(side="left", pady=15)

    role_label = tk.Label(
        header,
        text=f"{role} Account",
        font=("Arial", 12, "bold"),
        fg=YELLOW,
        bg=DARK
    )
    role_label.pack(side="right", pady=20)

    # ---------------- PAGE CONTENT AREA ----------------

    page_area = tk.Frame(content_area, bg=DARK)
    page_area.pack(fill="both", expand=True, padx=25, pady=15)

    def clear_page():
        for widget in page_area.winfo_children():
            widget.destroy()

    def page_title(title, subtitle_text=""):
        tk.Label(
            page_area,
            text=title,
            font=("Arial", 24, "bold"),
            fg=WHITE,
            bg=DARK
        ).pack(anchor="w", pady=(5, 5))

        if subtitle_text:
            tk.Label(
                page_area,
                text=subtitle_text,
                font=("Arial", 12),
                fg=GRAY,
                bg=DARK
            ).pack(anchor="w", pady=(0, 20))

    def create_card(parent, title, value, description=""):
        card = tk.Frame(
            parent,
            bg=FIELD,
            highlightbackground="#34415C",
            highlightthickness=1
        )

        tk.Label(
            card,
            text=title,
            font=("Arial", 13, "bold"),
            fg=GRAY,
            bg=FIELD
        ).pack(anchor="w", padx=18, pady=(18, 8))

        tk.Label(
            card,
            text=value,
            font=("Arial", 23, "bold"),
            fg=YELLOW,
            bg=FIELD
        ).pack(anchor="w", padx=18, pady=5)

        tk.Label(
            card,
            text=description,
            font=("Arial", 10),
            fg=GRAY,
            bg=FIELD
        ).pack(anchor="w", padx=18, pady=(5, 18))

        return card

    
    # CUSTOMER PAGES =====================================================

    def customer_home():
        clear_page()
        page_title("Home", "Where do you want to go today?")

        booking_box = tk.Frame(page_area, bg=FIELD, padx=20, pady=20)
        booking_box.pack(fill="x", pady=15)

        tk.Label(
            booking_box,
            text="Book Your Ride",
            font=("Arial", 19, "bold"),
            fg=YELLOW,
            bg=FIELD
        ).pack(anchor="w", pady=(0, 15))

        tk.Label(
            booking_box,
            text="Pickup Location",
            font=("Arial", 12, "bold"),
            fg=WHITE,
            bg=FIELD
        ).pack(anchor="w")

        pickup_entry = tk.Entry(
            booking_box,
            font=("Arial", 13),
            bg=WHITE,
            fg="#111111"
        )
        pickup_entry.pack(fill="x", ipady=10, pady=(5, 15))

        tk.Label(
            booking_box,
            text="Drop Location",
            font=("Arial", 12, "bold"),
            fg=WHITE,
            bg=FIELD
        ).pack(anchor="w")

        drop_entry = tk.Entry(
            booking_box,
            font=("Arial", 13),
            bg=WHITE,
            fg="#111111"
        )
        drop_entry.pack(fill="x", ipady=10, pady=(5, 15))

        def find_ride():
            pickup = pickup_entry.get().strip()
            drop = drop_entry.get().strip()

            if not pickup or not drop:
                messagebox.showwarning(
                    "Missing Information",
                    "Please enter both pickup and drop locations.",
                    parent=dashboard
                )
                return

            connection = None
            cursor = None

            try:
                # Get the logged-in customer's ID
                customer_id = user.get("user_id")

                if customer_id is None:
                    messagebox.showerror(
                        "Ride Search Error",
                        "Customer ID was not found. Please log in again.",
                        parent=dashboard
                    )
                    return

                # Connect to MySQL
                connection = connect_db()

                if connection is None:
                    messagebox.showerror(
                        "Database Error",
                        "Unable to connect to the database.",
                        parent=dashboard
                    )
                    return

                cursor = connection.cursor()

                # Save the ride request in the bookings table
                query = """
                    INSERT INTO bookings (
                        customer_id,
                        pickup_location,
                        drop_location,
                        ride_type
                    )
                    VALUES (%s, %s, %s, %s)
                """

                values = (
                    customer_id,
                    pickup,
                    drop,
                    "Normal Ride"
                )

                cursor.execute(query, values)
                connection.commit()

                messagebox.showinfo(
                    "Ride Search",
                    "Your ride request has been saved successfully!",
                    parent=dashboard
                )

                # Clear the locations after a successful request
                pickup_entry.delete(0, tk.END)
                drop_entry.delete(0, tk.END)

            except Exception as error:
                if connection is not None:
                    connection.rollback()

                messagebox.showerror(
                    "Ride Search Error",
                    f"Your ride request could not be saved.\\n\\n{error}",
                    parent=dashboard
                )

            finally:
                if cursor is not None:
                    cursor.close()

                if connection is not None:
                    connection.close()

        tk.Button(
            booking_box,
            text="🔍  Find Ride",
            font=("Arial", 14, "bold"),
            bg=YELLOW,
            fg="black",
            relief="flat",
            cursor="hand2",
            command=find_ride
        ).pack(fill="x", ipady=10, pady=(5, 0))

        tk.Label(
            page_area,
            text="Quick Actions",
            font=("Arial", 18, "bold"),
            fg=WHITE,
            bg=DARK
        ).pack(anchor="w", pady=(20, 10))

        actions = tk.Frame(page_area, bg=DARK)
        actions.pack(fill="x")

        quick_actions = [
            ("🚕 Book Ride", "Book Ride"),
            ("🕒 My Trips", "My Trips"),
            ("👤 Profile", "Profile")
        ]

        for button_text, page_name in quick_actions:
            tk.Button(
                actions,
                text=button_text,
                font=("Arial", 13, "bold"),
                bg=FIELD,
                fg=WHITE,
                activebackground=YELLOW,
                relief="flat",
                cursor="hand2",
                command=lambda selected_page=page_name: show_page(selected_page)
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=5,
                ipady=20
            )

        recent = tk.Frame(page_area, bg=FIELD)
        recent.pack(fill="x", pady=25)

        tk.Label(
            recent,
            text="Recent Trips",
            font=("Arial", 17, "bold"),
            fg=WHITE,
            bg=FIELD
        ).pack(anchor="w", padx=18, pady=18)

        tk.Label(
            recent,
            text="Your recent bookings will appear here after "
                 "the bookings table is connected.",
            font=("Arial", 12),
            fg=GRAY,
            bg=FIELD
        ).pack(anchor="w", padx=18, pady=(0, 20))

    def customer_book_ride():
        clear_page()
        page_title("Book a Ride", "Enter your pickup and destination.")

        booking_box = tk.Frame(page_area, bg=FIELD, padx=20, pady=20)
        booking_box.pack(fill="x", pady=15)

        tk.Label(
            booking_box,
            text="Ride Booking",
            font=("Arial", 19, "bold"),
            fg=YELLOW,
            bg=FIELD
        ).pack(anchor="w", pady=15)

        tk.Label(
            booking_box,
            text="Pickup Location",
            fg=WHITE,
            bg=FIELD
        ).pack(anchor="w")

        pickup = tk.Entry(booking_box, font=("Arial", 13))
        pickup.pack(fill="x", pady=8, ipady=9)

        tk.Label(
            booking_box,
            text="Destination",
            fg=WHITE,
            bg=FIELD
        ).pack(anchor="w")

        destination = tk.Entry(booking_box, font=("Arial", 13))
        destination.pack(fill="x", pady=8, ipady=9)

        tk.Label(
            booking_box,
            text="Choose Ride Type",
            fg=WHITE,
            bg=FIELD
        ).pack(anchor="w", pady=(10, 5))

        ride_type = ttk.Combobox(
            booking_box,
            values=["Normal Ride", "Premium Ride", "XL Ride"],
            state="readonly",
            font=("Arial", 12)
        )
        ride_type.set("Normal Ride")
        ride_type.pack(fill="x", pady=8, ipady=5)

        def confirm_booking():
            # Get the values entered by the customer
            pickup_location = pickup.get().strip()
            drop_location = destination.get().strip()
            selected_ride = ride_type.get()

            # Check that both locations have been entered
            if not pickup_location or not drop_location:
                messagebox.showwarning(
                    "Missing Information",
                    "Enter both pickup and destination.",
                    parent=dashboard
                )
                return

            connection = None
            cursor = None

            try:
                # Get the logged-in customer's ID
                customer_id = user.get("user_id")

                if customer_id is None:
                    messagebox.showerror(
                        "Booking Error",
                        "Customer ID was not found. Please log in again.",
                        parent=dashboard
                    )
                    return

                # Connect to MySQL
                connection = connect_db()

                if connection is None:
                    messagebox.showerror(
                        "Database Error",
                        "Unable to connect to the database.",
                        parent=dashboard
                    )
                    return

                cursor = connection.cursor()

                # Save booking information into the bookings table
                query = """
                    INSERT INTO bookings (
                        customer_id,
                        pickup_location,
                        drop_location,
                        ride_type
                    )
                    VALUES (%s, %s, %s, %s)
                """

                values = (
                    customer_id,
                    pickup_location,
                    drop_location,
                    selected_ride
                )

                cursor.execute(query, values)
                connection.commit()

                messagebox.showinfo(
                    "Booking Successful",
                    "Your ride has been booked successfully!",
                    parent=dashboard
                )

                # Clear the form after a successful booking
                pickup.delete(0, tk.END)
                destination.delete(0, tk.END)
                ride_type.set("Normal Ride")

            except Exception as error:
                if connection is not None:
                    connection.rollback()

                messagebox.showerror(
                    "Booking Error",
                    f"Your booking could not be saved.\n\n{error}",
                    parent=dashboard
                )

            finally:
                if cursor is not None:
                    cursor.close()

                if connection is not None:
                    connection.close()


        tk.Button(
            booking_box,
            text="Confirm Booking",
            bg=YELLOW,
            fg="black",
            font=("Arial", 14, "bold"),
            relief="flat",
            cursor="hand2",
            command=confirm_booking
        ).pack(fill="x", pady=20, ipady=10)

    def customer_trips():
        clear_page()
        page_title("My Trips", "Your ride history and booking information.")

        tk.Label(
            page_area,
            text="Your trip records will appear here after "
                 "the bookings table is connected.",
            font=("Arial", 14),
            fg=GRAY,
            bg=DARK
        ).pack(anchor="w", pady=25)

    
    # COMMON PROFILE PAGE=====================================================

    def profile_page():
        clear_page()
        page_title("My Profile", "Your personal account information.")

        profile = tk.Frame(page_area, bg=FIELD, padx=25, pady=25)
        profile.pack(fill="x", pady=15)

        profile_details = [
            ("Full Name", user.get("full_name", "")),
            ("Email", user.get("email", "")),
            ("User ID", user.get("user_id", "")),
            ("Account Type", role)
        ]

        for label_text, value in profile_details:
            tk.Label(
                profile,
                text=label_text,
                font=("Arial", 12, "bold"),
                fg=YELLOW,
                bg=FIELD
            ).pack(anchor="w", pady=(10, 3))

            tk.Label(
                profile,
                text=str(value),
                font=("Arial", 13),
                fg=WHITE,
                bg=FIELD
            ).pack(anchor="w", pady=(0, 5))

    
    # DRIVER PAGES =====================================================

    def driver_home():
        clear_page()
        page_title("Driver Dashboard", "Drive smart. Earn more!")

        cards = tk.Frame(page_area, bg=DARK)
        cards.pack(fill="x", pady=20)

        for title, value, description in [
            ("Total Rides", "0", "Completed rides"),
            ("Total Earnings", "NPR 0", "Your earnings"),
        ]:
            card = create_card(cards, title, value, description)
            card.pack(side="left", expand=True, fill="both", padx=7)

        ride_box = tk.Frame(page_area, bg=FIELD, padx=20, pady=20)
        ride_box.pack(fill="x", pady=20)

        tk.Label(
            ride_box,
            text="Available Rides",
            font=("Arial", 19, "bold"),
            fg=YELLOW,
            bg=FIELD
        ).pack(anchor="w", pady=10)

        tk.Label(
            ride_box,
            text="New ride requests will appear here after "
                 "the booking system is connected.",
            font=("Arial", 13),
            fg=GRAY,
            bg=FIELD
        ).pack(anchor="w", pady=10)

    def driver_active_ride():
        clear_page()
        page_title("Active Ride", "Manage your current passenger ride.")

        box = tk.Frame(page_area, bg=FIELD, padx=25, pady=25)
        box.pack(fill="x", pady=20)

        tk.Label(
            box,
            text="No Active Ride",
            font=("Arial", 21, "bold"),
            fg=YELLOW,
            bg=FIELD
        ).pack(anchor="w", pady=10)

        tk.Label(
            box,
            text="When you accept a ride, passenger and journey "
                 "details will appear here.",
            font=("Arial", 13),
            fg=WHITE,
            bg=FIELD,
            wraplength=700,
            justify="left"
        ).pack(anchor="w", pady=10)

    def driver_history():
        clear_page()
        page_title("Ride History", "Review your previous rides.")

        tk.Label(
            page_area,
            text="Your completed rides will appear here after "
                 "the booking system is connected.",
            font=("Arial", 14),
            fg=GRAY,
            bg=DARK
        ).pack(anchor="w", pady=20)

    def driver_earnings():
        clear_page()
        page_title("Earnings", "Track your income from completed rides.")

        cards = tk.Frame(page_area, bg=DARK)
        cards.pack(fill="x", pady=20)

        for title, value, description in [
            ("Total Earnings", "NPR 0", "All time"),
            ("Total Rides", "0", "Completed rides"),
            ("Average Fare", "NPR 0", "Per ride")
        ]:
            card = create_card(cards, title, value, description)
            card.pack(side="left", expand=True, fill="both", padx=7)

 
    # ADMIN PAGES =====================================================

    def admin_home():
        clear_page()
        page_title("Admin Dashboard", "Manage your Taxi Booking System.")

        total_users = 0
        total_customers = 0
        total_drivers = 0

        connection = None
        cursor = None

        try:
            connection = connect_db()

            if connection:
                cursor = connection.cursor()

                cursor.execute("SELECT COUNT(*) FROM users")
                total_users = cursor.fetchone()[0]

                cursor.execute(
                    "SELECT COUNT(*) FROM users WHERE role = 'Customer'"
                )
                total_customers = cursor.fetchone()[0]

                cursor.execute(
                    "SELECT COUNT(*) FROM users WHERE role = 'Driver'"
                )
                total_drivers = cursor.fetchone()[0]

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=dashboard
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

        cards = tk.Frame(page_area, bg=DARK)
        cards.pack(fill="x", pady=20)

        for title, value, description in [
            ("Total Users", str(total_users), "Registered accounts"),
            ("Customers", str(total_customers), "Customer accounts"),
            ("Drivers", str(total_drivers), "Driver accounts")
        ]:
            card = create_card(cards, title, value, description)
            card.pack(side="left", expand=True, fill="both", padx=7)

        tk.Label(
            page_area,
            text="System Overview",
            font=("Arial", 19, "bold"),
            fg=WHITE,
            bg=DARK
        ).pack(anchor="w", pady=(25, 10))

        tk.Label(
            page_area,
            text="Use the sidebar to manage users, drivers and bookings.",
            font=("Arial", 13),
            fg=GRAY,
            bg=DARK
        ).pack(anchor="w")

    def admin_users():
        clear_page()
        page_title("Manage Users", "View registered accounts in your system.")

        table_frame = tk.Frame(page_area, bg=FIELD)
        table_frame.pack(fill="both", expand=True, pady=15)

        columns = ("ID", "Name", "Email", "Role")

        table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings"
        )

        for column in columns:
            table.heading(column, text=column)
            table.column(column, width=150)

        table.pack(fill="both", expand=True, padx=10, pady=10)

        connection = None
        cursor = None

        try:
            connection = connect_db()

            if connection:
                cursor = connection.cursor(dictionary=True)

                cursor.execute("""
                    SELECT user_id, full_name, email, role
                    FROM users
                    ORDER BY user_id DESC
                """)

                for record in cursor.fetchall():
                    table.insert(
                        "",
                        "end",
                        values=(
                            record["user_id"],
                            record["full_name"],
                            record["email"],
                            record["role"]
                        )
                    )

        except Exception as error:
            messagebox.showerror(
                "Database Error",
                str(error),
                parent=dashboard
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    def admin_bookings():
        clear_page()
        page_title("Manage Bookings", "View and manage customer ride bookings.")

        tk.Label(
            page_area,
            text="Booking management will appear here after "
                 "the bookings table is created and connected.",
            font=("Arial", 13),
            fg=GRAY,
            bg=DARK,
            wraplength=700
        ).pack(anchor="w", pady=20)

    
    # ROLE-BASED PAGE ACCESS or NAVIGATION =====================================================

    if role == "Customer":
        pages = {
            "Home": customer_home,
            "Book Ride": customer_book_ride,
            "My Trips": customer_trips,
            "Profile": profile_page
        }

    elif role == "Driver":
        pages = {
            "Dashboard": driver_home,
            "Active Ride": driver_active_ride,
            "Ride History": driver_history,
            "Earnings": driver_earnings,
            "Profile": profile_page
        }

    elif role == "Admin":
        pages = {
            "Dashboard": admin_home,
            "Manage Users": admin_users,
            "Manage Drivers": admin_users,
            "Bookings": admin_bookings,
            "Profile": profile_page
        }

    else:
        messagebox.showerror(
            "Account Error",
            "This account has an unrecognized role.",
            parent=dashboard
        )
        dashboard.destroy()
        root.deiconify()
        root.state("zoomed")
        root.resizable(True, True)
        root.lift()
        return

    
    # SIDEBAR NAVIGATION =====================================================

    navigation_buttons = {}

    def show_page(page_name):
        if page_name not in pages:
            return

        for button_name, button in navigation_buttons.items():
            if button_name == page_name:
                button.config(bg=YELLOW, fg="black")
            else:
                button.config(bg=SIDEBAR, fg=WHITE)

        pages[page_name]()

    for page_name in pages:
        button = tk.Button(
            sidebar,
            text=page_name,
            font=("Arial", 12, "bold"),
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=YELLOW,
            activeforeground="black",
            relief="flat",
            anchor="w",
            padx=20,
            cursor="hand2",
            command=lambda name=page_name: show_page(name)
        )
        button.pack(fill="x", padx=10, pady=5, ipady=12)
        navigation_buttons[page_name] = button

    logout_button = tk.Button(
        sidebar,
        text="↪   Logout",
        font=("Arial", 12, "bold"),
        bg=SIDEBAR,
        fg=WHITE,
        activebackground=YELLOW,
        activeforeground="black",
        relief="flat",
        anchor="w",
        padx=20,
        cursor="hand2",
        command=logout
    )
    logout_button.pack(side="bottom", fill="x", padx=10, pady=25, ipady=12)

    # Open the correct starting page for the logged-in role
    if role == "Customer":
        show_page("Home")
    elif role == "Driver":
        show_page("Dashboard")
    elif role == "Admin":
        show_page("Dashboard")



# LOGIN FUNCTION (checks whether a user can log in)=========================================================

def login_user():
    email_or_name = username_entry.get().strip()
    password = password_entry.get()

    if email_or_name in ("", "Email Address"):
        messagebox.showwarning(
            "Missing Information",
            "Please enter your email."
        )
        username_entry.focus_set()
        return

    if password in ("", "Enter Password"):
        messagebox.showwarning(
            "Missing Information",
            "Please enter your password."
        )
        password_entry.focus_set()
        return

    connection = None
    cursor = None

    try:
        connection = connect_db()    #This searches the database for an account matching the entered email.

        if connection is None:
            messagebox.showerror(
                "Database Error",
                "Unable to connect to the database."
            )
            return

        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT user_id, full_name, email, password_hash, password_salt, role
            FROM users
            WHERE email = %s
        """
        cursor.execute(query, (email_or_name,)) #Account verification
        user = cursor.fetchone()

        if user is None:     #Does the email exist in the database? If not, show an error message.
            messagebox.showerror(
                "Login Failed",
                "Email address was not found."
            )
            return

        if user["role"] != selected_role:  # does the account role match the selected role? If not, show an error message.
            messagebox.showerror(
                "Wrong Account Type",
                f"This account is registered as {user['role']}, "
                f"not {selected_role}."
            )
            return

        if not verify_password(  #Is the entered password correct? If not, show an error message.
            password,
            user["password_hash"],
            user["password_salt"]
        ):
            messagebox.showerror(
                "Login Failed",
                "Incorrect password."
            )
            return

        messagebox.showinfo(
            "Login Successful",
            f"Welcome {user['full_name']}!"
        )

        open_dashboard(user) 

    except Exception as error:
        messagebox.showerror("Login Error", str(error))

    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None:
            connection.close()



# REGISTRATION WINDOW =========================================================

#Creates the registration window and scrolling area.
def register_user():
    registration_window = tk.Toplevel(root)
    registration_window.title(f"{selected_role} Registration")
    registration_window.geometry("850x750")
    registration_window.configure(bg=DARK)
    registration_window.resizable(True, True)

    outer_frame = tk.Frame(registration_window, bg=DARK)
    outer_frame.pack(fill="both", expand=True)
    
    
    #	Stores form fields
    form_canvas = tk.Canvas(
        outer_frame,
        bg=DARK,
        highlightthickness=0
    )
    scrollbar = tk.Scrollbar(
        outer_frame,
        orient="vertical",
        command=form_canvas.yview
    )
    form_frame = tk.Frame(form_canvas, bg=DARK)

    form_frame.bind(
        "<Configure>",
        lambda event: form_canvas.configure(
            scrollregion=form_canvas.bbox("all")
        )
    )

    form_canvas.create_window(
        (0, 0),
        window=form_frame,
        anchor="nw",
        width=810
    )
    form_canvas.configure(yscrollcommand=scrollbar.set)
    form_canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    entries = {}
    uploaded_files = {
        "profile_photo": "",
        "vehicle_document": ""
    }

    #Display the heading and instructions for the registration form.
    heading = tk.Label(
        form_frame,
        text=f"{selected_role} Registration",
        font=("Arial", 25, "bold"),
        fg=YELLOW,
        bg=DARK
    )
    heading.pack(pady=(25, 8))

    instruction = tk.Label(
        form_frame,
        text="Please complete the information below.",
        font=("Arial", 12),
        fg=GRAY,
        bg=DARK
    )
    instruction.pack(pady=(0, 18))
    
    
    # creates reusable text entry fields for the registration form, with optional labels and password masking.
    def add_entry(label_text, field_name, optional=False, show=None):
        if optional:
            label_text += " (Optional)"

        label = tk.Label(
            form_frame,
            text=label_text,
            font=("Arial", 12, "bold"),
            fg=WHITE,
            bg=DARK,
            anchor="w"
        )
        label.pack(fill="x", padx=35, pady=(8, 3))

        entry = tk.Entry(
            form_frame,
            font=("Arial", 13),
            bg=FIELD,
            fg=WHITE,
            insertbackground=WHITE,
            relief="flat",
            show=show
        )
        entry.pack(fill="x", padx=35, ipady=9)
        entries[field_name] = entry
        return entry

    def add_gender_field():
        label = tk.Label(
            form_frame,
            text="Gender (Optional)",
            font=("Arial", 12, "bold"),
            fg=WHITE,
            bg=DARK,
            anchor="w"
        )
        label.pack(fill="x", padx=35, pady=(8, 3))
        
        # Creates the gender dropdown menu for the registration form, allowing users to select their gender from predefined options.
        gender_box = ttk.Combobox(
            form_frame,
            values=["Male", "Female", "Other", "Prefer not to say"],
            state="readonly",
            font=("Arial", 12)
        )
        gender_box.pack(fill="x", padx=35, ipady=5)
        entries["gender"] = gender_box

    def add_upload_field(label_text, file_key, file_types, optional=False):
        display_text = label_text + (" (Optional)" if optional else "")

        label = tk.Label(
            form_frame,
            text=display_text,
            font=("Arial", 12, "bold"),
            fg=WHITE,
            bg=DARK,
            anchor="w"
        )
        label.pack(fill="x", padx=35, pady=(12, 3))

        file_label = tk.Label(
            form_frame,
            text="No file selected",
            font=("Arial", 10),
            fg=GRAY,
            bg=DARK,
            anchor="w"
        )
        file_label.pack(fill="x", padx=35, pady=(0, 4))
        
        
        # Creates file-upload fields for the registration form, allowing users to select and upload files (e.g., profile photos or vehicle documents) with specified file types.
        def choose_file():
            selected_file = filedialog.askopenfilename(
                parent=registration_window,
                title=f"Select {label_text}",
                filetypes=file_types
            )
            if selected_file:
                uploaded_files[file_key] = selected_file
                file_label.config(
                    text=os.path.basename(selected_file),
                    fg=YELLOW
                )

        upload_button = tk.Button(
            form_frame,
            text=f"Upload {label_text}",
            font=("Arial", 11, "bold"),
            bg=FIELD,
            fg=WHITE,
            activebackground=YELLOW,
            relief="flat",
            cursor="hand2",
            command=choose_file
        )
        upload_button.pack(anchor="w", padx=35, pady=(0, 5))

    # Common fields :- Display fields according to the selected role (Customer, Driver, Admin) in the registration form.
    add_entry("Full Name", "full_name")
    add_entry("Phone Number", "phone_number")
    add_entry("Address", "address", optional=True)
    add_gender_field()
    add_entry("Email Address", "email")
    add_entry("Password", "password", show="*")
    add_entry("Confirm Password", "confirm_password", show="*")

    # Customer-specific fields
    if selected_role == "Customer":
        add_upload_field(
            "Profile Photo",
            "profile_photo",
            [
                ("Image files", "*.png *.jpg *.jpeg *.gif"),
                ("All files", "*.*")
            ],
            optional=True
        )

    # Driver-specific fields
    elif selected_role == "Driver":
        add_entry("Driver License Number", "driver_license_number")
        add_entry("Vehicle Registration Number", "vehicle_registration_number")
        add_entry("Vehicle Model", "vehicle_model")
        add_entry("Vehicle Type", "vehicle_type")
        add_entry("Vehicle Color", "vehicle_color")

        add_upload_field(
            "Profile Photo",
            "profile_photo",
            [
                ("Image files", "*.png *.jpg *.jpeg *.gif"),
                ("All files", "*.*")
            ],
            optional=True
        )
        add_upload_field(
            "Vehicle Documents",
            "vehicle_document",
            [
                ("Documents and images", "*.pdf *.png *.jpg *.jpeg"),
                ("All files", "*.*")
            ]
        )

    # Admin-specific fields
    elif selected_role == "Admin":
        add_entry("Admin ID", "admin_id")
        add_entry("Admin Security Code", "admin_security_code", show="*")
        add_entry("Nationality", "nationality")
        add_entry("National ID", "national_id")

        add_upload_field(
            "Profile Photo",
            "profile_photo",
            [
                ("Image files", "*.png *.jpg *.jpeg *.gif"),
                ("All files", "*.*")
            ],
            optional=True
        )

    
    def submit_registration():
        required_fields = [
            "full_name",
            "phone_number",
            "email",
            "password",
            "confirm_password"
        ]

        if selected_role == "Driver":
            required_fields.extend([
                "driver_license_number",
                "vehicle_registration_number",
                "vehicle_model",
                "vehicle_type",
                "vehicle_color"
            ])

        elif selected_role == "Admin":
            required_fields.extend([
                "admin_id",
                "admin_security_code",
                "nationality",
                "national_id"
            ])

        for field_name in required_fields:
            if entries[field_name].get().strip() == "":
                messagebox.showwarning(
                    "Missing Information",
                    f"Please enter {field_name.replace('_', ' ').title()}.",
                    parent=registration_window
                )
                entries[field_name].focus_set()
                return
            
        #checks required informations and passwords
        password = entries["password"].get()
        confirm_password = entries["confirm_password"].get()

        if password != confirm_password:
            messagebox.showerror(
                "Password Mismatch",
                "Password and Confirm Password do not match.",
                parent=registration_window
            )
            entries["confirm_password"].focus_set()
            return

        if len(password) < 8:
            messagebox.showwarning(
                "Weak Password",
                "Please use a password with at least 8 characters.",
                parent=registration_window
            )
            entries["password"].focus_set()
            return

        if selected_role == "Driver" and not uploaded_files["vehicle_document"]:
            messagebox.showwarning(
                "Missing Document",
                "Please upload your vehicle documents.",
                parent=registration_window
            )
            return

        password_hash, password_salt = hash_password(password)
        
        #hashes passwords and admin security code for secure storage in the database.
        admin_code_hash = None
        admin_code_salt = None

        if selected_role == "Admin":
            admin_code_hash, admin_code_salt = hash_password(
                entries["admin_security_code"].get()
            )

        connection = None
        cursor = None

        #Connect to MySQl and saves registration data to the database, handling errors and closing the connection properly.
        try:
            connection = connect_db()

            if connection is None:
                messagebox.showerror(
                    "Database Error",
                    "Unable to connect to the database.",
                    parent=registration_window
                )
                return

            cursor = connection.cursor()

            query = """
                INSERT INTO users (
                    full_name, phone_number, address, gender, email,
                    password_hash, password_salt, role, profile_photo,
                    driver_license_number, vehicle_registration_number,
                    vehicle_model, vehicle_type, vehicle_color,
                    vehicle_document, admin_id, admin_security_code_hash,
                    admin_security_code_salt, nationality, national_id
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s,
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s, %s, %s
                )
            """

            def get_value(field_name):
                if field_name in entries:
                    return entries[field_name].get().strip() or None
                return None

            values = (
                get_value("full_name"),
                get_value("phone_number"),
                get_value("address"),
                get_value("gender"),
                get_value("email"),
                password_hash,
                password_salt,
                selected_role,
                uploaded_files["profile_photo"] or None,
                get_value("driver_license_number"),
                get_value("vehicle_registration_number"),
                get_value("vehicle_model"),
                get_value("vehicle_type"),
                get_value("vehicle_color"),
                uploaded_files["vehicle_document"] or None,
                get_value("admin_id"),
                admin_code_hash,
                admin_code_salt,
                get_value("nationality"),
                get_value("national_id")
            )

            cursor.execute(query, values)
            
            #get the newly created user's ID
            user_id = cursor.lastrowid
            
            #insert customer-specific information
            if selected_role == "Customer":
                cursor.execute(
                    "INSERT INTO customers (user_id) VALUES (%s)",
                    (user_id,)
                )
            connection.commit()  # This saves the changes permanently to the database.

            messagebox.showinfo(
                "Registration Successful",
                f"{selected_role} account has been saved to the database.",
                parent=registration_window
            )
            registration_window.destroy()

        except Exception as error:
            if connection is not None:
                connection.rollback()

            messagebox.showerror(
                "Registration Error",
                str(error),
                parent=registration_window
            )

        finally:
            if cursor is not None:
                cursor.close()
            if connection is not None:
                connection.close()


    #Creates Submit and Close buttons for the registration form, allowing users to submit their registration data or close the registration window.
    submit_button = tk.Button(
        form_frame,
        text=f"Submit {selected_role} Registration",
        font=("Arial", 15, "bold"),
        bg=YELLOW,
        fg="black",
        activebackground="#FFD633",
        relief="flat",
        cursor="hand2",
        command=submit_registration
    )
    submit_button.pack(fill="x", padx=35, pady=(25, 12), ipady=10)

    close_button = tk.Button(
        form_frame,
        text="Close",
        font=("Arial", 12, "bold"),
        bg=FIELD,
        fg=WHITE,
        activebackground=FIELD,
        relief="flat",
        cursor="hand2",
        command=registration_window.destroy
    )
    close_button.pack(pady=(0, 25), ipadx=25, ipady=6)



# SELECT LOGIN ROLE =========================================================

def select_role(role):
    global selected_role, selected_user

    selected_role = role

    if role == "Customer":
        selected_user = Customer()
    elif role == "Driver":
        selected_user = Driver()
    elif role == "Admin":
        selected_user = Admin()

    customer_button.config(bg=FIELD, fg=WHITE)
    admin_button.config(bg=FIELD, fg=WHITE)
    driver_button.config(bg=FIELD, fg=WHITE)

    if role == "Customer":
        customer_button.config(bg=YELLOW, fg="black")
        login_title.config(text="Customer Login")
        subtitle.config(text="Access your customer account")
    elif role == "Admin":
        admin_button.config(bg=YELLOW, fg="black")
        login_title.config(text="Admin Login")
        subtitle.config(text="Access your administrator account")
    elif role == "Driver":
        driver_button.config(bg=YELLOW, fg="black")
        login_title.config(text="Driver Login")
        subtitle.config(text="Access your driver account")

    login_button.config(text=f"↪    Login as {role}")
    register_button.config(text=f"♟    Register as {role}")



# ROLE BUTTONS =========================================================

customer_button = tk.Button(
    tab_frame,
    text="Customer",
    image=customer_icon,
    compound="top",
    font=("Arial", 12, "bold"),
    bg=YELLOW,
    fg="black",
    activebackground=YELLOW,
    relief="flat",
    cursor="hand2",
    command=lambda: select_role("Customer")
)
customer_button.pack(side="left", expand=True, fill="both", ipady=7)

admin_button = tk.Button(
    tab_frame,
    text="Admin",
    image=admin_icon,
    compound="top",
    font=("Arial", 12, "bold"),
    bg=FIELD,
    fg=WHITE,
    activebackground=FIELD,
    relief="flat",
    cursor="hand2",
    command=lambda: select_role("Admin")
)
admin_button.pack(side="left", expand=True, fill="both", ipady=7)

driver_button = tk.Button(
    tab_frame,
    text="Driver",
    image=driver_icon,
    compound="top",
    font=("Arial", 12, "bold"),
    bg=FIELD,
    fg=WHITE,
    activebackground=FIELD,
    relief="flat",
    cursor="hand2",
    command=lambda: select_role("Driver")
)
driver_button.pack(side="left", expand=True, fill="both", ipady=7)


# =========================================================
# EMAIL FIELD
# =========================================================

username_frame = tk.Frame(login_frame, bg=FIELD)
username_frame.pack(fill="x", padx=30, pady=(28, 8))

email_icon = tk.Label(
    username_frame,
    text="✉",
    font=("Arial", 18),
    fg=GRAY,
    bg=FIELD
)
email_icon.pack(side="left", padx=(15, 10))

username_entry = tk.Entry(
    username_frame,
    font=("Arial", 14),
    bg=FIELD,
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat"
)
username_entry.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=14,
    padx=(0, 10)
)
username_entry.insert(0, "Email Address")


def username_focus_in(event):
    if username_entry.get() == "Email Address":
        username_entry.delete(0, tk.END)


def username_focus_out(event):
    if username_entry.get() == "":
        username_entry.insert(0, "Email Address")


username_entry.bind("<FocusIn>", username_focus_in)
username_entry.bind("<FocusOut>", username_focus_out)


# =========================================================
# PASSWORD FIELD
# =========================================================

password_frame = tk.Frame(login_frame, bg=FIELD)
password_frame.pack(fill="x", padx=30, pady=8)

lock_icon = tk.Label(
    password_frame,
    text="🔒",
    font=("Arial", 15),
    fg=GRAY,
    bg=FIELD
)
lock_icon.pack(side="left", padx=(15, 10))

password_entry = tk.Entry(
    password_frame,
    font=("Arial", 14),
    bg=FIELD,
    fg=WHITE,
    insertbackground=WHITE,
    relief="flat",
    show="*"
)
password_entry.pack(
    side="left",
    fill="x",
    expand=True,
    ipady=14,
    padx=(0, 5)
)
password_entry.insert(0, "Enter Password")


def password_focus_in(event):
    if password_entry.get() == "Enter Password":
        password_entry.delete(0, tk.END)


def password_focus_out(event):
    if password_entry.get() == "":
        password_entry.insert(0, "Enter Password")


password_entry.bind("<FocusIn>", password_focus_in)
password_entry.bind("<FocusOut>", password_focus_out)


# =========================================================
# SHOW / HIDE PASSWORD
# =========================================================

def toggle_password():
    if password_entry.cget("show") == "*":
        password_entry.config(show="")
        eye_button.config(text="◉")
    else:
        password_entry.config(show="*")
        eye_button.config(text="◉̸")


eye_button = tk.Button(
    password_frame,
    text="◉̸",
    font=("Arial", 15),
    bg=FIELD,
    fg=GRAY,
    relief="flat",
    cursor="hand2",
    command=toggle_password
)
eye_button.pack(side="right", padx=12)


# =========================================================
# REMEMBER ME / FORGOT PASSWORD
# =========================================================

options_frame = tk.Frame(login_frame, bg=DARK)
options_frame.pack(fill="x", padx=30, pady=8)

remember_var = tk.BooleanVar()

remember_check = tk.Checkbutton(
    options_frame,
    text="Remember Me",
    variable=remember_var,
    font=("Arial", 12),
    fg=WHITE,
    bg=DARK,
    selectcolor=YELLOW,
    activebackground=DARK,
    activeforeground=WHITE
)
remember_check.pack(side="left")

forgot_button = tk.Button(
    options_frame,
    text="Forgot Password?",
    font=("Arial", 12),
    fg=YELLOW,
    bg=DARK,
    activebackground=DARK,
    activeforeground=YELLOW,
    relief="flat",
    cursor="hand2",
    command=lambda: messagebox.showinfo(
        "Forgot Password",
        "Please contact the system administrator to reset your password."
    )
)
forgot_button.pack(side="right")


# =========================================================
# LOGIN BUTTON
# =========================================================

login_button = tk.Button(
    login_frame,
    text="↪    Login as Customer",
    font=("Arial", 16, "bold"),
    bg=YELLOW,
    fg="black",
    activebackground="#FFD633",
    relief="flat",
    cursor="hand2",
    command=login_user
)
login_button.pack(fill="x", padx=30, pady=(18, 12), ipady=12)


# =========================================================
# OR DIVIDER
# =========================================================

or_frame = tk.Frame(login_frame, bg=DARK)
or_frame.pack(fill="x", padx=30, pady=5)

left_line = tk.Frame(or_frame, bg=GRAY, height=2)
left_line.pack(side="left", fill="x", expand=True, pady=10)

or_label = tk.Label(
    or_frame,
    text=" OR ",
    font=("Arial", 12, "bold"),
    fg=GRAY,
    bg=DARK
)
or_label.pack(side="left", padx=10)

right_line = tk.Frame(or_frame, bg=GRAY, height=2)
right_line.pack(side="left", fill="x", expand=True, pady=10)


# =========================================================
# REGISTER BUTTON
# =========================================================

register_button = tk.Button(
    login_frame,
    text="♟    Register as Customer",
    font=("Arial", 15, "bold"),
    bg=DARK,
    fg=WHITE,
    activebackground=FIELD,
    activeforeground=WHITE,
    relief="solid",
    bd=1,
    highlightbackground=YELLOW,
    highlightcolor=YELLOW,
    cursor="hand2",
    height=2,
    command=register_user
)
register_button.pack(fill="x", padx=30, pady=(12, 20), ipady=12)


# =========================================================
# START WITH CUSTOMER SELECTED
# =========================================================

select_role("Customer")
root.mainloop()
