# app.py - launches the multi-page Dash app

import dash
from dash import html

app = dash.Dash(
    __name__,
    use_pages=True,
    title="Illinois HMDA 2024",
)

# the WSGI server that gunicorn runs in production
server = app.server

app.layout = html.Div([
    dash.page_container,
], className="page-wrapper")


if __name__ == "__main__":
    app.run(debug=True)