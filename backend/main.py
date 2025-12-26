from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import db_helper
import generic_helper

app = FastAPI()

# temporary cart storage
inprogress_orders = {}


@app.post("/webhook")
async def handle_request(request: Request):
    payload = await request.json()

    intent = payload["queryResult"]["intent"]["displayName"]
    parameters = payload["queryResult"]["parameters"]
    output_contexts = payload["queryResult"]["outputContexts"]

    session_id = generic_helper.extract_session_id(output_contexts[0]["name"])

    intent_handler_dict = {
        "order.add - context: ongoing-order": add_to_order,
        "order.remove - context: ongoing-order": remove_from_order,
        "order.complete - context: ongoing-order": complete_order,
        "track.order": track_order,
        "track.order - context: ongoing-tracking": track_order
    }

    if intent not in intent_handler_dict:
        return JSONResponse(content={
            "fulfillmentText": f"Intent {intent} not handled in backend."
        })

    return intent_handler_dict[intent](parameters, session_id)


# ---------------- ADD ITEMS ----------------
def add_to_order(parameters: dict, session_id: str):
    food_items = parameters.get("food_item", [])
    quantities = parameters.get("number", [])
    quantities = [int(q) for q in quantities]

    if not food_items or len(food_items) != len(quantities):
        return JSONResponse(content={
            "fulfillmentText": "Please mention food items with quantities clearly."
        })

    if session_id not in inprogress_orders:
        inprogress_orders[session_id] = {}

    for item, qty in zip(food_items, quantities):
        inprogress_orders[session_id][item] = (
            inprogress_orders[session_id].get(item, 0) + qty
        )

    total_price = 0
    for item, qty in inprogress_orders[session_id].items():
        price = db_helper.get_item_price(item)
        total_price += price * int(qty)

    order_str = generic_helper.get_str_from_food_dict(
        inprogress_orders[session_id]
    )

    return JSONResponse(content={
        "fulfillmentText": (
            f"So far you have: {order_str}. "
            f"Total price is ₹{total_price}. "
            f"Anything else?"
        )
    })


# ---------------- REMOVE ITEMS ----------------
def remove_from_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders or not inprogress_orders[session_id]:
        return JSONResponse(content={
            "fulfillmentText": "Your cart is empty. Please add items first."
        })


    cart = inprogress_orders[session_id]
    food_items = parameters.get("food_item", [])

    removed_items = []
    not_found_items = []

    for item in food_items:
        if item in cart:
            removed_items.append(item)
            del cart[item]
        else:
            not_found_items.append(item)

    total_price = 0
    for item, qty in cart.items():
        total_price += db_helper.get_item_price(item) * int(qty)

    order_str = (
        generic_helper.get_str_from_food_dict(cart)
        if cart else "nothing"
    )

    if not_found_items:
        return JSONResponse(content={
            "fulfillmentText": (
                f"You don't have {', '.join(not_found_items)} in your cart. "
                f"You currently have: {order_str}. "
                f"Total price is ₹{total_price}. "
                f"Say confirm to place the order."
            )
        })

    return JSONResponse(content={
        "fulfillmentText": (
            f"Removed {', '.join(removed_items)} from your cart. "
            f"Now you have: {order_str}. "
            f"Final price is ₹{total_price}. "
            f"Anything else?"
        )
    })


# ---------------- CONFIRM ORDER ----------------
def complete_order(parameters: dict, session_id: str):
    if session_id not in inprogress_orders or not inprogress_orders[session_id]:
        return JSONResponse(content={
            "fulfillmentText": "Your cart is empty. Please add items before confirming."
        })

    order = inprogress_orders[session_id]

    try:
        order_id = db_helper.get_next_order_id()

        for item, qty in order.items():
            db_helper.insert_order_item(item, qty, order_id)

        db_helper.insert_order_tracking(order_id, "in progress")
        total_price = db_helper.get_total_order_price(order_id)

    except Exception as e:
        print("❌ DB error:", e)
        return JSONResponse(content={
            "fulfillmentText": "Sorry, we couldn't place your order. Please try again."
        })

    del inprogress_orders[session_id]

    return JSONResponse(content={
        "fulfillmentText": (
            f"Order confirmed! 🎉 "
            f"Your order ID is {order_id}. "
            f"Total amount is ₹{total_price}. "
            f"You can pay at delivery."
        )
    })


# ---------------- TRACK ORDER ----------------
def track_order(parameters: dict, session_id: str):
    # Dialogflow may send order id in different keys
    order_id = None

    if "order_id" in parameters and parameters["order_id"]:
        order_id = int(parameters["order_id"])
    elif "number" in parameters and parameters["number"]:
        order_id = int(parameters["number"])

    if not order_id:
        return JSONResponse(content={
            "fulfillmentText": "Please provide a valid order id."
        })

    order_status = db_helper.get_order_status(order_id)

    if order_status:
        fulfillment_text = (
            f"The order status for order id {order_id} is {order_status}."
        )
    else:
        fulfillment_text = (
            f"No order found with order id {order_id}."
        )

    return JSONResponse(content={
        "fulfillmentText": fulfillment_text
    })

