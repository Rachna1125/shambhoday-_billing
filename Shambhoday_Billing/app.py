from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
import os
import json

app = Flask(__name__)

# Data save karayla file
DATA_FILE = 'pending_orders.json'

# PURA SHAMBHODAY MENU - PURE VEG
menu = {
    # STARTERS
    'Masala Papad': 30, 'Roasted Papad': 20, 'Paneer Pakoda': 140,
    'Tandoori Paneer Tikka': 150, 'Hara Bhara Kabab': 140, 'Paneer Chilli': 220,
    'Paneer Crispy': 200, 'Veg Crispy': 160, 'Paneer Bhurji': 90,

    # CHINESE
    'Veg Fried Rice Half': 90, 'Veg Fried Rice Full': 180,
    'Schezwan Fried Rice Half': 90, 'Schezwan Fried Rice Full': 180,
    'Triple Rice': 200, 'Veg Hakka Noodles Half': 90, 'Veg Hakka Noodles Full': 180,
    'Veg Schezwan Noodles Half': 90, 'Veg Schezwan Noodles Full': 180, 'Triple Noodles': 200,

    # INDIAN BREADS
    'Roti': 20, 'Butter Roti': 25, 'Chapati': 12, 'Naan': 35,
    'Butter Naan': 50, 'Cheese Naan': 55, 'Bhakari': 30, 'Laccha Paratha': 50,

    # BREAKFAST
    'Misal Pav': 80, 'Special Misal': 130, 'Pohe': 30, 'Upma': 30, 'Idli': 40,
    'Dosa': 60, 'Onion Uttappa': 80, 'Matki Bhel': 60, 'Vada Pav': 20,
    'Kanda Bhaji': 40, 'Masala Maggi': 40, 'Cheese Maggi': 50,

    # BEVERAGES
    'Special Basundi Tea': 15, 'Lemon Tea': 20, 'Black Tea': 20, 'Coffee': 25,
    'Black Coffee': 30, 'Lassi': 30, 'Masala Chaas': 20,
    'Cold Drink': 20, 'Water Bottle Small': 10, 'Water Bottle Big': 20,

    # PANEER SPECIALS
    'Paneer Kolhapuri': 190, 'Paneer Tikka Masala': 220, 'Paneer Masala': 170,
    'Paneer Angara': 270, 'Paneer Patiala': 200, 'Matar Paneer': 170,
    'Kaju Paneer': 210, 'Palak Paneer': 190, 'Paneer Butter Masala': 180, 'Paneer Handi': 260,

    # VEGETABLE SPECIALS
    'Baingan Masala': 140, 'Bhindi Masala': 130, 'Veg Kolhapuri': 170, 'Veg Kofta': 170,
    'Veg Maratha': 170, 'Shambhoday Sp. Parata': 150, 'Shambhoday Sp. Vatana': 150,
    'Dal Fry': 140, 'Dal Tadka': 140, 'Sev Bhaji': 130, 'Mix Veg': 150,

    # RICE & BIRYANI
    'Jeera Rice': 80, 'Steamed Rice': 70, 'Special Indrayani Rice': 70,
    'Veg Biryani': 170, 'Veg Pulao': 160, 'Dal Khichadi': 140,

    # SPECIAL THALI
    'Shambhoday Special Veg Thali': 250, 'Regular Thali': 180
}

# Pending orders load karne
def load_orders():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

# Pending orders save karne
def save_orders(orders):
    with open(DATA_FILE, 'w') as f:
        json.dump(orders, f)

@app.route('/')
def home():
    orders = load_orders()
    return render_template('billing.html', menu=menu, orders=orders)

@app.route('/save', methods=['POST'])
def save():
    table_no = request.form.get('table_no')
    cust_name = request.form.get('cust_name')

    order = {}
    total = 0
    for item, price in menu.items():
        qty = request.form.get(item, 0)
        if qty and int(qty) > 0:
            qty = int(qty)
            order[item] = {'qty': qty, 'price': price}
            total += qty * price

    orders = load_orders()
    orders[table_no] = {'cust_name': cust_name, 'items': order, 'total': total}
    save_orders(orders)

    return redirect(url_for('home'))

@app.route('/bill/<table_no>')
def bill(table_no):
    orders = load_orders()
    order_data = orders.get(table_no)

    if not order_data:
        return "Table cha order sapadla nahi"

    total = order_data['total']
    gst = total * 0.05
    grand_total = total + gst
    time = datetime.now().strftime("%d-%m-%Y %H:%M")

    # Bill print zalyavar pending madhun delete kara
    del orders[table_no]
    save_orders(orders)

    return render_template('bill.html',
        table_no=table_no, cust_name=order_data['cust_name'],
        order=order_data['items'], total=total, gst=gst,
        grand_total=grand_total, time=time)

@app.route('/delete/<table_no>')
def delete(table_no):
    orders = load_orders()
    if table_no in orders:
        del orders[table_no]
        save_orders(orders)
    return redirect(url_for('home'))

# NAYA EDIT WALA ROUTE
@app.route('/edit/<table_no>')
def edit(table_no):
    orders = load_orders()
    order_data = orders.get(table_no)
    if not order_data:
        return "Order not found"
    return render_template('edit.html', table_no=table_no, order_data=order_data, menu=menu)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)