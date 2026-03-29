import gradio as gr
import httpx
import pandas as pd
from dotenv import load_dotenv
import os

load_dotenv()
API_URL = os.getenv("API_URL", "http://localhost:8000")

cuisines = ["Italian", "American", "Japanese", 
            "Mexican", "Indian", "Chinese", 
            "French", "Thai", "Greek"]

categories = ["Pizza", "Burger", "Sushi", "Taco",
              "Curry", "Pasta", "Salad", "Dessert",
              "Drinks", "Starter"]

# ── Helper functions ──

def get_restaurant_choices():
    with httpx.Client() as client:
        response = client.get(f"{API_URL}/restaurants/")
        if response.status_code == 200:
            return [f"{r['name']} - {r['city']} [ID:{r['id']}]"
                    for r in response.json()]
    return []

def get_menu_item_choices():
    with httpx.Client() as client:
        response = client.get(f"{API_URL}/menu-items/")
        if response.status_code == 200:
            return [f"{i['name']} €{i['price']} [ID:{i['id']}]"
                    for i in response.json()]
    return []

# ── Restaurants functions ──

def get_all_restaurants():
    with httpx.Client() as client:
        response = client.get(f"{API_URL}/restaurants/")
        if response.status_code == 200:
            data = response.json()
            return pd.DataFrame(data) if data else pd.DataFrame()
    return pd.DataFrame()

def create_restaurant(name, cuisine, city, rating):
    if not name or not cuisine or not city:
        return "❌ Please fill all fields!", gr.update()
    data = {
        "name": name,
        "cuisine": cuisine,
        "city": city,
        "rating": float(rating)
    }
    with httpx.Client() as client:
        response = client.post(f"{API_URL}/restaurants/", json=data)
        if response.status_code == 200:
            return f"✅ Restaurant '{name}' added!", get_all_restaurants()
    return f"❌ Error: {response.text}", gr.update()

# ── Menu Items functions ──

def get_all_menu_items():
    with httpx.Client() as client:
        response = client.get(f"{API_URL}/menu-items/")
        if response.status_code == 200:
            data = response.json()
            if not data:
                return pd.DataFrame()
            # Add restaurant name
            rest_resp = client.get(f"{API_URL}/restaurants/")
            rest_map = {}
            if rest_resp.status_code == 200:
                rest_map = {r['id']: r['name'] 
                           for r in rest_resp.json()}
            for item in data:
                item['restaurant'] = rest_map.get(
                    item['restaurant_id'], 'Unknown')
            return pd.DataFrame(data)
    return pd.DataFrame()

def create_menu_item(name, price, category, restaurant_choice):
    if not name or not restaurant_choice:
        return "❌ Please fill all fields!", gr.update()
    restaurant_id = int(
        restaurant_choice.split("[ID:")[-1].replace("]", "")
    )
    data = {
        "name": name,
        "price": float(price),
        "category": category,
        "restaurant_id": restaurant_id
    }
    with httpx.Client() as client:
        response = client.post(f"{API_URL}/menu-items/", json=data)
        if response.status_code == 200:
            return f"✅ '{name}' added to menu!", get_all_menu_items()
    return f"❌ Error: {response.text}", gr.update()

# ── Orders functions ──

def get_all_orders(filter_customer=""):
    with httpx.Client() as client:
        response = client.get(f"{API_URL}/orders/")
        if response.status_code == 200:
            data = response.json()
            if not data:
                return pd.DataFrame()
            # Add item name
            items_resp = client.get(f"{API_URL}/menu-items/")
            items_map = {}
            if items_resp.status_code == 200:
                items_map = {i['id']: i['name'] 
                            for i in items_resp.json()}
            for order in data:
                order['item'] = items_map.get(
                    order['item_id'], 'Unknown')
                # Calculate total
                price = next(
                    (i['price'] for i in items_resp.json() 
                     if i['id'] == order['item_id']), 0
                )
                order['total'] = f"€{price * order['quantity']:.2f}"
            if filter_customer:
                data = [o for o in data 
                       if filter_customer.lower() in 
                       o['customer_name'].lower()]
            return pd.DataFrame(data)
    return pd.DataFrame()

def create_order(item_choice, customer_name, quantity, special_request):
    if not item_choice or not customer_name:
        return "❌ Please fill all fields!", gr.update()
    item_id = int(item_choice.split("[ID:")[-1].replace("]", ""))
    data = {
        "item_id": item_id,
        "customer_name": customer_name,
        "quantity": int(quantity),
        "special_request": special_request if special_request else None
    }
    with httpx.Client() as client:
        response = client.post(f"{API_URL}/orders/", json=data)
        if response.status_code == 200:
            return f"✅ Order placed for {customer_name}!", get_all_orders()
    return f"❌ Error: {response.text}", gr.update()

# ── Build UI ──

with gr.Blocks(title="🍕 Food & Restaurant Manager") as demo:

    gr.Markdown("# 🍕 Food & Restaurant Manager")
    gr.Markdown("Manage restaurants, menus and orders!")

    # ── RESTAURANTS TAB ──
    with gr.Tab("🏪 Restaurants"):
        r_refresh = gr.Button("🔄 Refresh", variant="secondary")
        r_table = gr.DataFrame(
            label="Restaurants",
            value=get_all_restaurants()
        )
        with gr.Accordion("➕ Add new restaurant", open=False):
            with gr.Row():
                r_name = gr.Textbox(
                    label="Name *",
                    placeholder="e.g. Pizza Palace"
                )
                r_cuisine = gr.Dropdown(
                    choices=cuisines,
                    label="Cuisine *",
                    value="Italian"
                )
            with gr.Row():
                r_city = gr.Textbox(
                    label="City *",
                    placeholder="e.g. Brussels"
                )
                r_rating = gr.Slider(
                    minimum=1.0, maximum=5.0,
                    step=0.1, value=4.0,
                    label="Rating (1-5) *"
                )
            r_create_btn = gr.Button(
                "Add Restaurant", variant="primary"
            )
            r_result = gr.Textbox(label="Result")

        r_refresh.click(fn=get_all_restaurants, outputs=r_table)
        r_create_btn.click(
            fn=create_restaurant,
            inputs=[r_name, r_cuisine, r_city, r_rating],
            outputs=[r_result, r_table]
        )

    # ── MENU ITEMS TAB ──
    with gr.Tab("🍽️ Menu Items"):
        m_refresh = gr.Button("🔄 Refresh", variant="secondary")
        m_table = gr.DataFrame(
            label="Menu Items",
            value=get_all_menu_items()
        )
        with gr.Accordion("➕ Add new menu item", open=False):
            with gr.Row():
                m_name = gr.Textbox(
                    label="Item Name *",
                    placeholder="e.g. Margherita Pizza"
                )
                m_category = gr.Dropdown(
                    choices=categories,
                    label="Category *",
                    value="Pizza"
                )
            with gr.Row():
                m_price = gr.Number(
                    label="Price (€) *",
                    value=9.99
                )
                m_restaurant = gr.Dropdown(
                    choices=get_restaurant_choices(),
                    label="Restaurant *"
                )
            with gr.Row():
                m_refresh_rest = gr.Button("🔄 Refresh restaurants")
                m_create_btn = gr.Button(
                    "Add Menu Item", variant="primary"
                )
            m_result = gr.Textbox(label="Result")

        m_refresh.click(fn=get_all_menu_items, outputs=m_table)
        m_refresh_rest.click(
            fn=get_restaurant_choices, outputs=m_restaurant
        )
        m_create_btn.click(
            fn=create_menu_item,
            inputs=[m_name, m_price, m_category, m_restaurant],
            outputs=[m_result, m_table]
        )

    # ── ORDERS TAB ──
    with gr.Tab("🛒 Orders"):
        with gr.Row():
            o_filter = gr.Textbox(
                label="Filter by customer name",
                placeholder="e.g. Alice"
            )
            o_refresh = gr.Button("🔄 Refresh", variant="secondary")
        o_table = gr.DataFrame(
            label="Orders",
            value=get_all_orders()
        )
        with gr.Accordion("➕ Place new order", open=False):
            with gr.Row():
                o_item = gr.Dropdown(
                    choices=get_menu_item_choices(),
                    label="Menu Item *"
                )
                o_refresh_items = gr.Button("🔄 Refresh items")
            with gr.Row():
                o_customer = gr.Textbox(
                    label="Your Name *",
                    placeholder="e.g. Alice"
                )
                o_quantity = gr.Slider(
                    minimum=1, maximum=20,
                    step=1, value=1,
                    label="Quantity *"
                )
            o_special = gr.Textbox(
                label="Special Request (optional)",
                placeholder="e.g. Extra cheese, No onions"
            )
            o_create_btn = gr.Button(
                "Place Order 🛒", variant="primary"
            )
            o_result = gr.Textbox(label="Result")

        o_refresh.click(
            fn=get_all_orders,
            inputs=o_filter,
            outputs=o_table
        )
        o_filter.change(
            fn=get_all_orders,
            inputs=o_filter,
            outputs=o_table
        )
        o_refresh_items.click(
            fn=get_menu_item_choices, outputs=o_item
        )
        o_create_btn.click(
            fn=create_order,
            inputs=[o_item, o_customer, o_quantity, o_special],
            outputs=[o_result, o_table]
        )

demo.launch()