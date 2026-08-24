from flask import Flask, request, jsonify
import json 

app = Flask(__name__)

@app.route("/")
def home():
    if request.method == "GET":
        data = {"flask API" : "version 1"}
        return jsonify(data), 200
    else:
        error = {"Error" : "Method not allowed"}
        return jsonify(error), 403

app.run(debug=True)