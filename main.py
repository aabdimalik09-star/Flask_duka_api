from flask import Flask, request, jsonify
import json 
from sqlalchemy import create_engine,select
from sqlalchemy.orm import Session
from models import Base,User,Product,Sale,SaleDetail,Purchase,Payment


app = Flask(__name__)
# create a connection to the database using sqlalchemy engine
engine = create_engine("sqlite:///flask_duka_api.db", echo=True)

#create tables in to the database using sqlalchemy
Base.metadata.create_all(engine)

#
Session = Session(engine)

user = {"id": "1",
        "full_name":"abdimalik","email":"aabdimalik09@gmail.com",
        "password":"abdi1234","phone_number":"0733333333"}

@app.before_request
def before_request():
    try:
        print("A request is coming in!")
        new_user = user(user)
        Session.add(new_user)
        Session.commit()

        return jsonify({"message":"user added successfuly"}), 201
    except:
        print("Error found")    


app.route("/")
def home():
    if request.method == "GET":
        data = {"flask API" : "version 1"}
        return jsonify(data), 200
    else:
        error = {"Error" : "Method not allowed"}
        return jsonify(error), 403


@app.route("/products", methods=["GET", "POST"])
def products():
    if request.method =="GET":
        # fetch data from the database
        query = select(Product)
        products = Session.scalars(query)

        results = []
        for prod in products:
            p = {"id":prod.id,
                 "product_name":prod.product_name,
                  "buying_price":prod.buying_price,
                  "selling_price":prod.selling_price}
            results.append(p)

        return jsonify(results), 200
            
    elif request.method =="POST":
        data = request.get_json()
        if data["product_name"] =="" or data["buying_price"] =="" or data["selling_price"] == "":
            error = {"Error":"Ensure all fields are set"}
            return jsonify(error), 403
        else:
            # store in the database
            new_product = Product(
               user_id = user["id"], 
               product_name = data["product_name"],
               buying_price = float(data["buying_price"]),
               selling_price = float(data["selling_price"]),
            )
            Session.add(new_product)
            Session.commit()

            return jsonify({"message": "A new product has been added successfully"}),201

                
            

    


@app.route("/sales", methods=["GET", "POST"])
def sales():
    if request.method == "GET":
        query = select(Sale)
        sales = Session.scalars(query)

        results = []

        for sale in sales:
            s = {
                "id": sale.id,
                "user_id": sale.user_id,
                "total_amount": sale.total_amount
            }
            results.append(s)

        return jsonify(results), 200

    elif request.method == "POST":
        data = request.get_json()

        if data["user_id"] == "" or data["total_amount"] == "":
            return jsonify({
                "Error": "Ensure all fields are set"
            }), 403

        new_sale = Sale(
            user_id=int(data["user_id"]),
            total_amount=float(data["total_amount"])
        )

        Session.add(new_sale)
        Session.commit()

        return jsonify({
            "message": "A new sale has been added successfully"
        }), 201



@app.route("/purchases", methods=["GET", "POST"])
def purchases():
    if request.method == "GET":
        query = select(Purchase)
        purchases = Session.scalars(query)

        results = []

        for purchase in purchases:
            p = {
                "id": purchase.id,
                "product_id": purchase.product_id,
                "quantity": purchase.quantity,
                "total_cost": purchase.total_cost
            }
            results.append(p)

        return jsonify(results), 200

    elif request.method == "POST":
        data = request.get_json()

        if (
            data["product_id"] == ""
            or data["quantity"] == ""
            or data["total_cost"] == ""
        ):
            return jsonify({
                "Error": "Ensure all fields are set"
            }), 403

        new_purchase = Purchase(
            product_id=int(data["product_id"]),
            quantity=int(data["quantity"]),
            total_cost=float(data["total_cost"])
        )

        Session.add(new_purchase)
        Session.commit()

        return jsonify({
            "message": "A new purchase has been added successfully"
        }), 201




@app.route("/payments", methods=["GET", "POST"])
def payments():
    if request.method == "GET":
        query = select(Payment)
        payments = Session.scalars(query)

        results = []

        for payment in payments:
            p = {
                "id": payment.id,
                "sale_id": payment.sale_id,
                "amount": payment.amount,
                "payment_method": payment.payment_method
            }
            results.append(p)

        return jsonify(results), 200

    elif request.method == "POST":
        data = request.get_json()

        if (
            data["sale_id"] == ""
            or data["amount"] == ""
            or data["payment_method"] == ""
        ):
            return jsonify({
                "Error": "Ensure all fields are set"
            }), 403

        new_payment = Payment(
            sale_id=int(data["sale_id"]),
            amount=float(data["amount"]),
            payment_method=data["payment_method"]
        )

        Session.add(new_payment)
        Session.commit()

        return jsonify({
            "message": "A new payment has been added successfully"
        }), 201



@app.route("/sales-details", methods=["GET", "POST"])
def sales_details():
    if request.method == "GET":
        query = select(SaleDetail)
        sale_details = Session.scalars(query)

        results = []

        for detail in sale_details:
            d = {
                "id": detail.id,
                "sale_id": detail.sale_id,
                "product_id": detail.product_id,
                "quantity": detail.quantity,
                "unit_price": detail.unit_price
            }
            results.append(d)

        return jsonify(results), 200

    elif request.method == "POST":
        data = request.get_json()

        if (
            data["sale_id"] == ""
            or data["product_id"] == ""
            or data["quantity"] == ""
            or data["unit_price"] == ""
        ):
            return jsonify({
                "Error": "Ensure all fields are set"
            }), 403

        new_sale_detail = SaleDetail(
            sale_id=int(data["sale_id"]),
            product_id=int(data["product_id"]),
            quantity=int(data["quantity"]),
            unit_price=float(data["unit_price"])
        )

        Session.add(new_sale_detail)
        Session.commit()

        return jsonify({
            "message": "A new sale detail has been added successfully"
        }), 201

app.run(debug=True)