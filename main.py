import os
import sentry_sdk

from flask import Flask, request, jsonify

from flask_jwt_extended import (
    JWTManager,
    jwt_required,
    create_access_token,
    get_jwt_identity
)

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from flask_bcrypt import Bcrypt

from models import (
    Base,
    User,
    Product,
    Sale,
    SaleDetail,
    Purchase,
    Payment
)



# SENTRY

sentry_sdk.init(
    dsn="https://2f4573aee1cc21e4f08671f72819a29c@o4512046177386496.ingest.us.sentry.io/4512046212710400",
    send_default_pii=True,
)



# FLASK APP

app = Flask(__name__)



# JWT CONFIGURATION

app.config["JWT_SECRET_KEY"] = os.getenv(
    "JWT_SECRET_KEY",
    "my-secret-key"
)

jwt = JWTManager(app)
bcrypt = Bcrypt(app)


# DATABASE CONNECTION

engine = create_engine(
    "sqlite:///flask_duka_api.db",
    echo=True
)


# Create database tables
Base.metadata.create_all(engine)


# Database session
session = Session(engine)



# ALLOWED METHODS

allowed_methods = [
    "GET",
    "POST",
    "PUT",
    "PATCH",
    "DELETE",
    "OPTIONS"
]



# BEFORE REQUEST

@app.before_request
def check_allowed_method():

    if request.method not in allowed_methods:

        return jsonify({
            "Error": "Method not allowed"
        }), 405



# HOME

@app.route("/", methods=allowed_methods)
def home():

    try:

        if request.method == "GET":

            return jsonify({
                "flask API": "version 1"
            }), 200

        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405

    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# REGISTER

@app.route("/register", methods=allowed_methods)
def register():

    try:

        if request.method == "POST":

            data = request.get_json()

            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400

            if (
                data.get("full_name") in ["", None]
                or data.get("email") in ["", None]
                or data.get("password") in ["", None]
            ):

                return jsonify({
                    "Error": "Ensure full_name, email and password are set"
                }), 403


            # Check whether email already exists

            query = select(User).where(
                User.email == data["email"]
            )

            existing_user = session.scalars(query).first()


            if existing_user:

                return jsonify({
                    "Error": "Email already exists"
                }), 403


            # Hash password

            hashed_password = bcrypt.generate_password_hash(
                data["password"]
            ).decode("utf-8")


            # Create user

            new_user = User(
                full_name=data["full_name"],
                email=data["email"],
                password=hashed_password
            )


            session.add(new_user)
            session.commit()


            # Create JWT

            token = create_access_token(
                identity=str(new_user.id)
            )


            return jsonify({
                "message": "User registered successfully",
                "id": new_user.id,
                "access_token": token
            }), 201


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# LOGIN

@app.route("/login", methods=allowed_methods)
def login():

    try:

        if request.method == "POST":

            data = request.get_json()

            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400


            if (
                data.get("email") in ["", None]
                or data.get("password") in ["", None]
            ):

                return jsonify({
                    "Error": "Ensure email and password are set"
                }), 403


            # Find user

            query = select(User).where(
                User.email == data["email"]
            )

            existing_user = session.scalars(query).first()


            # Check email and password

            if (
                existing_user is None
                or not bcrypt.check_password_hash(
                    existing_user.password,
                    data["password"]
                )
            ):

                return jsonify({
                    "Error": "Invalid email or password"
                }), 401


            # Create JWT

            token = create_access_token(
                identity=str(existing_user.id)
            )


            return jsonify({
                "message": "Login successful",
                "id": existing_user.id,
                "access_token": token
            }), 200


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# PRODUCTS

@app.route("/products", methods=allowed_methods)
@jwt_required()
def products():

    try:

        # GET

        if request.method == "GET":

            user_id = int(get_jwt_identity())

            query = select(Product).where(
                Product.user_id == user_id
            )

            products = session.scalars(query)

            results = []


            for prod in products:

                p = {
                    "id": prod.id,
                    "product_name": prod.product_name,
                    "buying_price": prod.buying_price,
                    "selling_price": prod.selling_price
                }

                results.append(p)


            return jsonify(results), 200


        # POST

        elif request.method == "POST":

            user_id = int(get_jwt_identity())

            data = request.get_json()


            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400


            if (
                data.get("product_name") in ["", None]
                or data.get("buying_price") in ["", None]
                or data.get("selling_price") in ["", None]
            ):

                return jsonify({
                    "Error": "Ensure all fields are set"
                }), 403


            new_product = Product(
                user_id=user_id,
                product_name=data["product_name"],
                buying_price=float(data["buying_price"]),
                selling_price=float(data["selling_price"])
            )


            session.add(new_product)
            session.commit()


            return jsonify({
                "message": "A new product has been added successfully"
            }), 201


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# SALES

@app.route("/sales", methods=allowed_methods)
@jwt_required()
def sales():

    try:

        # GET

        if request.method == "GET":

            user_id = int(get_jwt_identity())

            query = select(Sale).where(
                Sale.user_id == user_id
            )

            sales = session.scalars(query)

            results = []


            for sale in sales:

                s = {
                    "id": sale.id,
                    "user_id": sale.user_id,
                    "total_amount": sale.total_amount
                }

                results.append(s)


            return jsonify(results), 200


        # POST

        elif request.method == "POST":

            user_id = int(get_jwt_identity())

            data = request.get_json()


            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400


            if data.get("total_amount") in ["", None]:

                return jsonify({
                    "Error": "Ensure total_amount is set"
                }), 403


            new_sale = Sale(
                user_id=user_id,
                total_amount=float(data["total_amount"])
            )


            session.add(new_sale)
            session.commit()


            return jsonify({
                "message": "A new sale has been added successfully"
            }), 201


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# PURCHASES


@app.route("/purchases", methods=allowed_methods)
@jwt_required()
def purchases():

    try:

        # GET

        if request.method == "GET":

            user_id = int(get_jwt_identity())

            query = select(Purchase).where(
                Purchase.user_id == user_id
            )

            purchases = session.scalars(query)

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


        # POST

        elif request.method == "POST":

            user_id = int(get_jwt_identity())

            data = request.get_json()


            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400


            if (
                data.get("product_id") in ["", None]
                or data.get("quantity") in ["", None]
                or data.get("total_cost") in ["", None]
            ):

                return jsonify({
                    "Error": "Ensure all fields are set"
                }), 403


            new_purchase = Purchase(
                user_id=user_id,
                product_id=int(data["product_id"]),
                quantity=int(data["quantity"]),
                total_cost=float(data["total_cost"])
            )


            session.add(new_purchase)
            session.commit()


            return jsonify({
                "message": "A new purchase has been added successfully"
            }), 201


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# PAYMENTS

@app.route("/payments", methods=allowed_methods)
@jwt_required()
def payments():

    try:

        # GET

        if request.method == "GET":

            user_id = int(get_jwt_identity())


            query = (
                select(Payment)
                .join(Sale)
                .where(Sale.user_id == user_id)
            )


            payments = session.scalars(query)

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


        # POST

        elif request.method == "POST":

            user_id = int(get_jwt_identity())

            data = request.get_json()


            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400


            if (
                data.get("sale_id") in ["", None]
                or data.get("amount") in ["", None]
                or data.get("payment_method") in ["", None]
            ):

                return jsonify({
                    "Error": "Ensure all fields are set"
                }), 403


            # Make sure sale belongs to logged-in user

            sale_query = select(Sale).where(
                Sale.id == int(data["sale_id"]),
                Sale.user_id == user_id
            )


            sale = session.scalars(sale_query).first()


            if sale is None:

                return jsonify({
                    "Error": "Sale not found"
                }), 404


            new_payment = Payment(
                sale_id=int(data["sale_id"]),
                amount=float(data["amount"]),
                payment_method=data["payment_method"]
            )


            session.add(new_payment)
            session.commit()


            return jsonify({
                "message": "A new payment has been added successfully"
            }), 201


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# SALES DETAILS

@app.route("/sales-details", methods=allowed_methods)
@jwt_required()
def sales_details():

    try:

        # GET

        if request.method == "GET":

            user_id = int(get_jwt_identity())


            query = (
                select(SaleDetail)
                .join(Sale)
                .where(Sale.user_id == user_id)
            )


            sale_details = session.scalars(query)

            results = []


            for detail in sale_details:

                d = {
                    "id": detail.id,
                    "sale_id": detail.sale_id,
                    "product_id": detail.product_id,
                    "quantity": detail.quantity
                }

                results.append(d)


            return jsonify(results), 200


        # POST

        elif request.method == "POST":

            user_id = int(get_jwt_identity())

            data = request.get_json()


            if not data:

                return jsonify({
                    "Error": "Request body is required"
                }), 400


            if (
                data.get("sale_id") in ["", None]
                or data.get("product_id") in ["", None]
                or data.get("quantity") in ["", None]
            ):

                return jsonify({
                    "Error": "Ensure all fields are set"
                }), 403


            # Make sure sale belongs to logged-in user

            sale_query = select(Sale).where(
                Sale.id == int(data["sale_id"]),
                Sale.user_id == user_id
            )


            sale = session.scalars(sale_query).first()


            if sale is None:

                return jsonify({
                    "Error": "Sale not found"
                }), 404


            # Make sure product belongs to logged-in user

            product_query = select(Product).where(
                Product.id == int(data["product_id"]),
                Product.user_id == user_id
            )


            product = session.scalars(product_query).first()


            if product is None:

                return jsonify({
                    "Error": "Product not found"
                }), 404


            new_sale_detail = SaleDetail(
                sale_id=int(data["sale_id"]),
                product_id=int(data["product_id"]),
                quantity=int(data["quantity"])
            )


            session.add(new_sale_detail)
            session.commit()


            return jsonify({
                "message": "A new sale detail has been added successfully"
            }), 201


        else:

            return jsonify({
                "Error": "Method not allowed"
            }), 405


    except Exception as e:

        sentry_sdk.capture_exception(e)

        return jsonify({
            "Error": "Something went wrong"
        }), 500



# RUN APPLICATION

if __name__ == "__main__":

    app.run(debug=True)
