from flask import Flask

app = Flask(__name__)


@app.route("/")
def test():
    return "hello! roger~"


# @app.route("")


app.run(debug=True)
