from flask import Flask, render_template, request, flash
import csv
import requests
import pygal
from datetime import datetime

app = Flask(__name__)
app.secret_key = "project3a"
API_KEY = "CQTGP3IZCHMSUM53"

def get_symbols():
    symbols = []
    with open("stocks.csv") as f:
        reader = csv.DictReader(f)
        for row in reader:
            symbols.append(row["Symbol"])
    return symbols

def make_chart(symbol, chart_type, series_type, start_date, end_date):
    if series_type == "1":
        api_function = "TIME_SERIES_INTRADAY"
        api_result_name = "Time Series (60min)"
        intraday = True
    elif series_type == "2":
        api_function = "TIME_SERIES_DAILY"
        api_result_name = "Time Series (Daily)"
        intraday = False
    elif series_type == "3":
        api_function = "TIME_SERIES_WEEKLY"
        api_result_name = "Weekly Time Series"
        intraday = False
    else:
        api_function = "TIME_SERIES_MONTHLY"
        api_result_name = "Monthly Time Series"
        intraday = False

    url = "https://www.alphavantage.co/query"
    params = {
        "function": api_function,
        "symbol": symbol,
        "apikey": API_KEY
    }

    if intraday:
        params["interval"] = "60min"

    response = requests.get(url, params=params)
    data = response.json()

    if api_result_name not in data:
        return None, "", "Could not get data."

    raw = data[api_result_name]

    dates = []
    opens = []
    highs = []
    lows = []
    closes = []

    for date_text, values in raw.items():
        try:
            actual_date = datetime.strptime(
                date_text, "%Y-%m-%d %H:%M:%S"
            ).date()
        except:
            actual_date = datetime.strptime(date_text, "%Y-%m-%d").date()

        if start_date <= actual_date <= end_date:
            dates.append(date_text)
            opens.append(float(values["1. open"]))
            highs.append(float(values["2. high"]))
            lows.append(float(values["3. low"]))
            closes.append(float(values["4. close"]))

    if len(dates) == 0:
        return None, "", "No data in that date range."

    dates.reverse()
    opens.reverse()
    highs.reverse()
    lows.reverse()
    closes.reverse()

    if chart_type == "1":
        chart = pygal.Bar()
    else:
        chart = pygal.Line()

    chart.title = symbol + " Prices"
    chart.x_labels = dates
    chart.add("Open", opens)
    chart.add("High", highs)
    chart.add("Low", lows)
    chart.add("Close", closes)

    pic = chart.render_data_uri()
    return pic, "", None

@app.route("/", methods=["GET", "POST"])
def index():
    symbols = get_symbols()

    chart_image = None
    label = ""
    selected_symbol = ""
    chart_type = ""
    series_type = ""
    start_date = ""
    end_date = ""

    if symbols:
        selected_symbol = symbols[0]

    if request.method == "POST":
        selected_symbol = request.form.get("symbol")
        chart_type = request.form.get("chart_type")
        series_type = request.form.get("series_type")
        start_date = request.form.get("start_date")
        end_date = request.form.get("end_date")

        try:
            start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
            end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

            if end_date < start_date:
                flash("End date must be after start date.")
            else:
                chart_image, label, error = make_chart(
                    selected_symbol,
                    chart_type,
                    series_type,
                    start_date,
                    end_date,
                )
                if error:
                    flash(error)

        except Exception:
            flash("Try again.")

    return render_template(
        "index.html",
        symbols=symbols,
        selected_symbol=selected_symbol,
        chart_type=chart_type,
        series_type=series_type,
        start_date=start_date,
        end_date=end_date,
        chart_image=chart_image,
        label=label,
    )

app.run(host="0.0.0.0")