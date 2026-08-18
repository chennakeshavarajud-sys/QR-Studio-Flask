import os

from flask import (
    Flask,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
    flash,
)

from utils.qr_generator import generate_qr

from database.database import (
    init_database,
    add_qr_code,
    get_all_qr_codes,
    get_qr_by_id,
    delete_qr_code,
    clear_all_qr_codes,
)


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


QR_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "generated_qr"
)


app = Flask(__name__)

app.secret_key = "qr-nexus-development-key"


# Initialize database when application starts.
init_database()


@app.route("/")
def home():

    return render_template(
        "index.html",
        qr_image=None,
        qr_content=None,
        error=None,
        form_data={}
    )


@app.route(
    "/generate",
    methods=["POST"]
)
def generate():

    form_data = request.form.to_dict()

    try:

        filename, content = generate_qr(
            form_data,
            QR_FOLDER
        )

        qr_type = form_data.get(
            "qr_type",
            "text"
        )

        label = create_label(
            form_data,
            qr_type
        )

        add_qr_code(
            qr_type=qr_type,
            label=label,
            content=content,
            filename=filename
        )

        qr_image = (
            "/static/generated_qr/"
            + filename
        )

        return render_template(
            "index.html",
            qr_image=qr_image,
            qr_content=content,
            error=None,
            form_data=form_data
        )

    except ValueError as error:

        return render_template(
            "index.html",
            qr_image=None,
            qr_content=None,
            error=str(error),
            form_data=form_data
        )


def create_label(form_data, qr_type):
    """
    Create a readable history label.
    """

    if qr_type == "text":

        text = form_data.get(
            "text",
            ""
        ).strip()

        return text[:50] or "Text QR"


    if qr_type == "url":

        url = form_data.get(
            "url",
            ""
        ).strip()

        return url[:80] or "Website QR"


    if qr_type == "email":

        email = form_data.get(
            "email",
            ""
        ).strip()

        return email or "Email QR"


    if qr_type == "phone":

        phone = form_data.get(
            "phone",
            ""
        ).strip()

        return phone or "Phone QR"


    if qr_type == "wifi":

        ssid = form_data.get(
            "ssid",
            ""
        ).strip()

        return ssid or "Wi-Fi QR"


    if qr_type == "sms":

        phone = form_data.get(
            "sms_phone",
            ""
        ).strip()

        return phone or "SMS QR"


    if qr_type == "whatsapp":

        phone = form_data.get(
            "whatsapp_phone",
            ""
        ).strip()

        return phone or "WhatsApp QR"


    if qr_type == "contact":

        first = form_data.get(
            "first_name",
            ""
        ).strip()

        last = form_data.get(
            "last_name",
            ""
        ).strip()

        name = (
            f"{first} {last}"
        ).strip()

        return name or "Contact QR"


    return "QR Code"


@app.route("/download/<filename>")
def download(filename):

    return send_from_directory(
        QR_FOLDER,
        filename,
        as_attachment=True
    )


@app.route("/history")
def history():

    search = request.args.get(
        "search",
        ""
    ).strip()

    qr_codes = get_all_qr_codes(
        search
    )

    return render_template(
        "history.html",
        qr_codes=qr_codes,
        search=search
    )


@app.route(
    "/delete/<int:qr_id>",
    methods=["POST"]
)
def delete(qr_id):

    filename = delete_qr_code(
        qr_id
    )

    if filename:

        filepath = os.path.join(
            QR_FOLDER,
            filename
        )

        if os.path.exists(filepath):

            os.remove(filepath)

        flash(
            "QR code deleted successfully.",
            "success"
        )

    else:

        flash(
            "QR code was not found.",
            "error"
        )

    return redirect(
        url_for("history")
    )


@app.route(
    "/clear-history",
    methods=["POST"]
)
def clear_history():

    qr_codes = get_all_qr_codes()

    clear_all_qr_codes()

    for qr in qr_codes:

        filepath = os.path.join(
            QR_FOLDER,
            qr["filename"]
        )

        if os.path.exists(filepath):

            os.remove(filepath)

    flash(
        "QR history cleared successfully.",
        "success"
    )

    return redirect(
        url_for("history")
    )


@app.route("/about")
def about():

    return render_template(
        "about.html"
    )


if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )