import os
from datetime import datetime

import requests
from dotenv import load_dotenv
from flask import Flask, abort, flash, redirect, render_template, request, url_for

from page_analyzer.db import (
    get_all_urls,
    get_connection,
    get_url_by_id,
    get_url_by_name,
    get_url_checks,
    insert_url,
    insert_url_check,
)
from page_analyzer.page_parser import parse_html
from page_analyzer.url_validator import normalize_and_validate

load_dotenv()

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY")


@app.route("/")
def index():
    return render_template("index.html")


@app.errorhandler(404)
def not_found(e):
    return render_template("404.html"), 404


@app.errorhandler(500)
def server_error(e):
    return render_template("500.html"), 500


@app.get("/urls")
def urls_index():
    with get_connection() as conn:
        urls = get_all_urls(conn)
    return render_template("urls.html", urls=urls)


@app.post("/urls")
def urls_post():
    raw_url = request.form.get("url", "").strip()
    normalized_url = normalize_and_validate(raw_url)

    if not normalized_url:
        flash("URL no válido", "danger")
        return render_template("index.html", url=raw_url), 422

    with get_connection() as conn:
        existing = get_url_by_name(conn, normalized_url)
        if existing:
            flash("La página ya existe", "info")
            return redirect(url_for("url_show", url_id=existing["id"]))

        url_id = insert_url(conn, normalized_url, datetime.now())
        flash("La página se agregó correctamente", "success")
        return redirect(url_for("url_show", url_id=url_id))


@app.get("/urls/<int:url_id>")
def url_show(url_id):
    with get_connection() as conn:
        url = get_url_by_id(conn, url_id)
        if not url:
            abort(404)
        checks = get_url_checks(conn, url_id)
    return render_template("url.html", url=url, checks=checks)


@app.post("/urls/<int:url_id>/checks")
def url_check_post(url_id):
    with get_connection() as conn:
        url = get_url_by_id(conn, url_id)
        if not url:
            abort(404)

        try:
            response = requests.get(url["name"], timeout=10)
            response.raise_for_status()
        except requests.RequestException:
            flash("Ocurrió un error durante la verificación", "danger")
            return redirect(url_for("url_show", url_id=url_id))

        seo_data = parse_html(response.text)
        insert_url_check(
            conn,
            url_id,
            datetime.now(),
            status_code=response.status_code,
            h1=seo_data["h1"],
            title=seo_data["title"],
            description=seo_data["description"],
        )

    flash("La página fue verificada correctamente", "success")
    return redirect(url_for("url_show", url_id=url_id))