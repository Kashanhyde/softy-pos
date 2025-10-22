import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import datetime
import os
import tempfile
import win32print
import win32api

class SoftyKulfiPOS:
    def __init__(self, root):
        self.root = root
        self.root.title("🍦 SOFTY ICE CREAM POS")
        self.root.geometry("1000x800")
        self.root.configure(bg="#ffffff")

        # Shop Info
        self.shop_info = {
            "name": "SOFTY ICE CREAM",
            "slogan": "SCOOP IT LOVE IT REPEAT IT",
            "address": "A-527 Gulshan-e-Hadeed Phase 2, Karachi",
            "phone": "+92 3353928752",
            "cashier": "Cashier: Kumail"
        }

        self.cart = []
        self.total_price = tk.IntVar(value=0)
        self.order_counter = 1  # Changed to start from 01

        # KULFI ITEMS ONLY
        self.kulfis = [
            {"name": "Crunch Delight", "price": 180, "img": "images/crunch.jpg", "quantity": 0},
            {"name": "Pista Royal", "price": 160, "img": "images/pista.jpg", "quantity": 0},
            {"name": "Mango Magic", "price": 200, "img": "images/mango_kulfi.jpg", "quantity": 0},
            {"name": "Choco Fantasy", "price": 220, "img": "images/choco.jpg", "quantity": 0}
        ]

        self.printer_name = "BC-98AC"
        self.setup_gui()

    def setup_gui(self):
        # ... (keep all your existing GUI code exactly the same) ...
        header = tk.Frame(self.root, bg="#FF6B9D", height=120)
        header.pack(fill="x")
        header.pack_propagate(False)

        # Logo + Title
        try:
            logo = Image.open("images/logo.png")
            logo = logo.resize((90, 90))
            logo_photo = ImageTk.PhotoImage(logo)
            logo_label = tk.Label(header, image=logo_photo, bg="#FF6B9D")
            logo_label.image = logo_photo
            logo_label.pack(side="left", padx=20, pady=10)
        except:
            pass

        title = tk.Label(
            header,
            text=f"{self.shop_info['name']}  |  {self.shop_info['slogan']}",
            font=("Arial", 24, "bold"),
            fg="white",
            bg="#FF6B9D",
        )
        title.pack(side="left", padx=10)

        main_frame = tk.Frame(self.root, bg="#ffffff")
        main_frame.pack(fill="both", expand=True, padx=15, pady=15)

        left = tk.Frame(main_frame, bg="#ffffff")
        left.pack(side="left", fill="both", expand=True)

        right = tk.Frame(main_frame, bg="#f8f9fa", width=300, relief="raised", bd=2)
        right.pack(side="right", fill="y", padx=10)
        right.pack_propagate(False)

        self.create_kulfi_section(left)
        self.create_cart_section(right)

    def create_kulfi_section(self, parent):
        # ... (keep all your existing product section code) ...
        tk.Label(
            parent,
            text="🍧 PREMIUM KULFI COLLECTION",
            font=("Arial", 20, "bold"),
            fg="#FF6B9D",
            bg="#ffffff",
        ).pack(pady=15)

        grid = tk.Frame(parent, bg="#ffffff")
        grid.pack(fill="both", expand=True)

        for i, kulfi in enumerate(self.kulfis):
            card = self.create_product_card(kulfi, grid)
            card.grid(row=i // 2, column=i % 2, padx=15, pady=15, sticky="nsew")

        for i in range(2):
            grid.grid_columnconfigure(i, weight=1)

    def create_product_card(self, product, parent):
        # ... (keep all your existing product card code) ...
        card = tk.Frame(parent, bg="#FFE5EE", relief="raised", bd=3)

        try:
            img = Image.open(product["img"])
            img = img.resize((180, 130))
            photo = ImageTk.PhotoImage(img)
            product["photo"] = photo
            tk.Label(card, image=photo, bg="#FFE5EE").pack(pady=8)
        except:
            tk.Label(card, text="No Image", bg="#FFE5EE").pack(pady=30)

        tk.Label(card, text=product["name"], font=("Arial", 14, "bold"), fg="#D63484", bg="#FFE5EE").pack()
        tk.Label(card, text=f"Rs. {product['price']}", font=("Arial", 12, "bold"), fg="#2E8B57", bg="#FFE5EE").pack(pady=5)

        qty_frame = tk.Frame(card, bg="#FFE5EE")
        qty_frame.pack(pady=5)

        tk.Button(qty_frame, text="➖", bg="#FF6B9D", fg="white", width=3,
                  command=lambda: self.update_qty(product, -1)).pack(side="left", padx=3)
        product["qty_var"] = tk.StringVar(value="0")
        tk.Label(qty_frame, textvariable=product["qty_var"], width=3, font=("Arial", 12, "bold"),
                 bg="white", relief="sunken").pack(side="left")
        tk.Button(qty_frame, text="➕", bg="#32CD32", fg="white", width=3,
                  command=lambda: self.update_qty(product, 1)).pack(side="left", padx=3)

        tk.Button(card, text="🛒 ADD TO CART", bg="#FF6B9D", fg="white", font=("Arial", 12, "bold"),
                  command=lambda: self.add_to_cart(product)).pack(pady=8)

        return card

    def update_qty(self, product, change):
        q = max(0, int(product["qty_var"].get()) + change)
        product["qty_var"].set(str(q))
        product["quantity"] = q

    def add_to_cart(self, product):
        q = product["quantity"]
        if q == 0:
            messagebox.showwarning("Select Quantity", "Please select quantity first.")
            return

        existing = next((i for i in self.cart if i["name"] == product["name"]), None)
        if existing:
            existing["quantity"] += q
        else:
            self.cart.append({"name": product["name"], "price": product["price"], "quantity": q})

        self.total_price.set(self.total_price.get() + (product["price"] * q))
        product["qty_var"].set("0")
        product["quantity"] = 0
        self.update_cart()
        messagebox.showinfo("Added", f"{q} x {product['name']} added to cart!")

    def create_cart_section(self, parent):
        # ... (keep all your existing cart section code) ...
        tk.Label(parent, text="🛒 YOUR ORDER", font=("Arial", 18, "bold"), fg="#FF6B9D", bg="#f8f9fa").pack(pady=10)
        self.cart_box = tk.Text(parent, height=20, bg="white", fg="black", font=("Arial", 11))
        self.cart_box.pack(fill="both", expand=True, padx=10, pady=10)

        total_frame = tk.Frame(parent, bg="#f8f9fa")
        total_frame.pack(pady=5)
        tk.Label(total_frame, text="Total: Rs.", font=("Arial", 14, "bold"), bg="#f8f9fa").pack(side="left")
        tk.Label(total_frame, textvariable=self.total_price, font=("Arial", 16, "bold"), fg="#2E8B57", bg="#f8f9fa").pack(side="left")

        btn_frame = tk.Frame(parent, bg="#f8f9fa")
        btn_frame.pack(fill="x", padx=15, pady=10)
        
        tk.Button(btn_frame, text="🧾 PRINT RECEIPT + OPEN DRAWER", bg="#FF6B9D", fg="white",
                  font=("Arial", 12, "bold"), pady=8, command=self.print_receipt_and_open_drawer).pack(fill="x", pady=5)
        
        tk.Button(btn_frame, text="💰 TEST CASH DRAWER", bg="#32CD32", fg="white",
                  font=("Arial", 12, "bold"), pady=8, command=self.open_cash_drawer).pack(fill="x", pady=5)
        
        tk.Button(btn_frame, text="🗑 CLEAR CART", bg="#666", fg="white",
                  font=("Arial", 12, "bold"), pady=8, command=self.clear_cart).pack(fill="x", pady=5)

    def update_cart(self):
        self.cart_box.delete(1.0, tk.END)
        if not self.cart:
            self.cart_box.insert(tk.END, "Cart is empty.\n")
            return
            
        self.cart_box.insert(tk.END, "YOUR ORDER:\n")
        self.cart_box.insert(tk.END, "-" * 40 + "\n")
        for item in self.cart:
            line = f"{item['name']} x{item['quantity']} = Rs.{item['price'] * item['quantity']}\n"
            self.cart_box.insert(tk.END, line)
        self.cart_box.insert(tk.END, "-" * 40 + "\n")
        self.cart_box.insert(tk.END, f"TOTAL: Rs.{self.total_price.get()}\n")

    def clear_cart(self):
        self.cart.clear()
        self.total_price.set(0)
        self.update_cart()

    def generate_receipt_text(self):
        now = datetime.datetime.now().strftime("%d-%m-%Y %I:%M %p")
        total = sum(i["price"] * i["quantity"] for i in self.cart)
        self.order_counter += 1
        order_no = f"SOFTY-{self.order_counter:02d}"  # Changed to 02d for 01, 02, etc.
        
        lines = []
        
        # Header - SIMPLE TEXT ONLY (no emojis, no special characters)
        lines.append("=" * 42)
        lines.append("SOFTY ICE CREAM".center(42))
        lines.append("SCOOP IT LOVE IT REPEAT IT".center(42))
        lines.append("=" * 42)
        lines.append("ORDER RECEIPT".center(42))
        lines.append("=" * 42)
        lines.append("")
        
        # Order info
        lines.append(f"Order No: {order_no}")  # Removed # before SOFTY
        lines.append(f"Date: {now}")
        lines.append("")
        
        # Column headers - FIXED ALIGNMENT
        lines.append(f"{'ITEM':<20} {'QTY':>5} {'TOTAL':>10}")
        lines.append("-" * 42)
        
        # Items
        for item in self.cart:
            name = item['name'][:18]  # Limit name length
            qty = item['quantity']
            item_total = item['price'] * qty
            lines.append(f"{name:<20} {qty:>5} {item_total:>10}")
        
        lines.append("-" * 42)
        
        # Total
        lines.append(f"{'TOTAL:':<25} {total:>10}")
        lines.append("=" * 42)
        lines.append("")
        
        # Footer information - CHANGED ORDER
        lines.append(self.shop_info['cashier'])
        lines.append(f"Phone: {self.shop_info['phone']}")  # Phone below cashier
        lines.append("")
        lines.append("Shop Address:")
        lines.append(self.shop_info['address'])
        lines.append("Karachi")
        lines.append("")
        lines.append("=" * 42)
        lines.append("Thank You! Visit Again".center(42))
        lines.append("=" * 42)
        
        # PAPER CUT COMMANDS - Add multiple line feeds and cut command
        lines.append("\n" * 8)  # Push paper out for cutting
        
        return "\n".join(lines)

    def print_receipt_direct(self):
        """Print receipt directly to printer with proper encoding"""
        try:
            printer_handle = win32print.OpenPrinter(self.printer_name)
            
            try:
                # Start print job
                job_info = win32print.StartDocPrinter(printer_handle, 1, ("Receipt", None, "RAW"))
                win32print.StartPagePrinter(printer_handle)
                
                # Get receipt text
                receipt_text = self.generate_receipt_text()
                
                # Convert to bytes with proper encoding
                receipt_bytes = receipt_text.encode('utf-8')
                
                # Send to printer
                win32print.WritePrinter(printer_handle, receipt_bytes)
                
                # Add paper cut command (ESC m - partial cut)
                cut_command = b'\x1B\x6D'
                win32print.WritePrinter(printer_handle, cut_command)
                
                win32print.EndPagePrinter(printer_handle)
                win32print.EndDocPrinter(printer_handle)
                
                return True
                
            except Exception as e:
                messagebox.showerror("Print Error", f"Print failed: {str(e)}")
                return False
            finally:
                win32print.ClosePrinter(printer_handle)
                
        except Exception as e:
            messagebox.showerror("Printer Error", f"Cannot access printer: {str(e)}")
            return False

    def open_cash_drawer(self):
        """Open cash drawer using ESC/POS commands"""
        try:
            printer_handle = win32print.OpenPrinter(self.printer_name)
            
            try:
                job_info = win32print.StartDocPrinter(printer_handle, 1, ("Cash Drawer", None, "RAW"))
                win32print.StartPagePrinter(printer_handle)
                
                # Cash drawer commands (try different ones)
                cash_drawer_commands = [
                    b'\x1B\x70\x00\x19\xFA',  # Pulse pin 2
                    b'\x1B\x70\x01\x19\xFA',  # Pulse pin 5
                ]
                
                for cmd in cash_drawer_commands:
                    try:
                        win32print.WritePrinter(printer_handle, cmd)
                    except:
                        continue
                
                win32print.EndPagePrinter(printer_handle)
                win32print.EndDocPrinter(printer_handle)
                
                messagebox.showinfo("Success", "Cash drawer command sent!")
                
            except Exception as e:
                messagebox.showerror("Error", f"Failed to send command: {str(e)}")
            finally:
                win32print.ClosePrinter(printer_handle)
                
        except Exception as e:
            messagebox.showerror("Printer Error", f"Cannot access printer: {str(e)}")

    def print_receipt_and_open_drawer(self):
        if not self.cart:
            messagebox.showwarning("Empty", "Cart is empty!")
            return
            
        try:
            if self.print_receipt_direct():
                self.open_cash_drawer()
                self.clear_cart()
                messagebox.showinfo("Success", "Receipt printed and cash drawer opened!")
                
        except Exception as e:
            messagebox.showerror("Error", f"Operation failed: {str(e)}")

    def test_printer_connection(self):
        try:
            printers = [p[2] for p in win32print.EnumPrinters(win32print.PRINTER_ENUM_LOCAL)]
            if self.printer_name in printers:
                return True
            else:
                available_printers = "\n".join(printers)
                messagebox.showerror("Printer Error", f"Printer '{self.printer_name}' not found!\nAvailable printers:\n{available_printers}")
                return False
        except Exception as e:
            messagebox.showerror("Printer Error", f"Cannot access printers: {str(e)}")
            return False

if __name__ == "__main__":
    if not os.path.exists("images"):
        os.makedirs("images")
        print("Created 'images' directory. Please add your product images there.")
    
    root = tk.Tk()
    app = SoftyKulfiPOS(root)
    app.test_printer_connection()
    root.mainloop()