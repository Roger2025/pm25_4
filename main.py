from flask import Flask, render_template, Response
from pm25 import open_db_write_close, get_max_data_to_sql, get_avg_to_sql
import json

app = Flask(__name__)


@app.route("/")
def test():
    return "hello! roger~"


@app.route("/update-db")
def write_db():
    result = open_db_write_close()
    print(result)
    return json.dumps(result, ensure_ascii=False)


@app.route("/pm25")
def pm25():
    datas = get_max_data_to_sql()
    print(datas)
    columns = ["站點名稱", "縣市", "pm2.5", "更新時間", "單位"]
    return render_template("pm25.html", columns=columns, datas=datas)


@app.route("/avg-pm25")
def avg_pm25():
    datas = get_avg_to_sql()
    county = [i[0] for i in datas]
    pm25 = [float(i[1]) for i in datas]
    return Response(
        json.dumps({"county": county, "pm25": pm25}, ensure_ascii=False),
        mimetype="application/json",
    )


app.run(debug=True)
