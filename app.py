import os
import secrets
import string

from flask import (
    Flask,
    render_template,
    request,
    send_from_directory,
    redirect,
    url_for,
    flash
)

from utils.qr_generator import generate_qr
from datetime import datetime
from database.database import (
    init_database,

    init_analytics_table,

    add_qr_code,

    get_all_qr_codes,

    delete_qr_code,

    clear_all_qr_codes,

    add_dynamic_qr,

    get_dynamic_qr,

    increment_scan_count,

    update_dynamic_destination,

    update_dynamic_status,

    record_scan,

    get_scan_count,

    get_today_scan_count,

    get_recent_scans,

    get_device_statistics,

    get_browser_statistics,

    get_os_statistics,

    get_daily_statistics
)


# =========================================================
# APP CONFIGURATION
# =========================================================

BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)


QR_FOLDER = os.path.join(
    BASE_DIR,
    "static",
    "generated_qr"
)


app = Flask(__name__)

app.secret_key = (
    "qr-nexus-development-secret-key"
)


# Create database tables
init_database()


# =========================================================
# HOME
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html",
        qr_image=None,
        qr_content=None,
        error=None,
        form_data={}
    )


# =========================================================
# GENERATE QR
# =========================================================

@app.route(
    "/generate",
    methods=["POST"]
)
def generate():

    form_data = request.form.to_dict()

    qr_type = form_data.get(
        "qr_type",
        "text"
    )

    dynamic_enabled = (
        form_data.get(
            "dynamic_qr"
        )
        == "on"
    )

    try:

        # -------------------------------------------------
        # DYNAMIC QR
        # -------------------------------------------------

        if (
            dynamic_enabled
            and qr_type == "url"
        ):

            destination = form_data.get(
                "url",
                ""
            ).strip()


            if not destination:

                raise ValueError(
                    "Please enter a destination URL."
                )


            if not (
                destination.startswith(
                    "http://"
                )
                or
                destination.startswith(
                    "https://"
                )
            ):

                destination = (
                    "https://"
                    + destination
                )


            # Generate unique identity
            identity = generate_identity()


            # QR contains our redirect URL
            dynamic_url = url_for(
                "dynamic_redirect",
                identity=identity,
                _external=True
            )


            # Generate QR image
            filename, content = generate_qr(
                form_data,
                QR_FOLDER,
                content_override=dynamic_url
            )


            label = create_label(
                form_data,
                qr_type
            )


            # Save normal QR history
            qr_id = add_qr_code(
                qr_type=qr_type,
                label=label,
                content=destination,
                filename=filename
            )


            # Save Dynamic QR information
            add_dynamic_qr(
                identity=identity,
                qr_code_id=qr_id,
                destination=destination
            )


            qr_image = (
                "/static/generated_qr/"
                + filename
            )


            return render_template(
                "index.html",
                qr_image=qr_image,
                qr_content=destination,
                dynamic_identity=identity,
                dynamic_url=dynamic_url,
                dynamic=True,
                error=None,
                form_data=form_data
            )


        # -------------------------------------------------
        # NORMAL STATIC QR
        # -------------------------------------------------

        filename, content = generate_qr(
            form_data,
            QR_FOLDER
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
            dynamic=False,
            error=None,
            form_data=form_data
        )


    except ValueError as error:

        return render_template(
            "index.html",
            qr_image=None,
            qr_content=None,
            dynamic=False,
            error=str(error),
            form_data=form_data
        )


# =========================================================
# CREATE QR LABEL
# =========================================================

def create_label(
    form_data,
    qr_type
):

    if qr_type == "text":

        value = form_data.get(
            "text",
            ""
        ).strip()

        return value[:50] or "Text QR"


    if qr_type == "url":

        value = form_data.get(
            "url",
            ""
        ).strip()

        return value[:80] or "Website QR"


    if qr_type == "email":

        value = form_data.get(
            "email",
            ""
        ).strip()

        return value or "Email QR"


    if qr_type == "phone":

        value = form_data.get(
            "phone",
            ""
        ).strip()

        return value or "Phone QR"


    if qr_type == "wifi":

        value = form_data.get(
            "ssid",
            ""
        ).strip()

        return value or "Wi-Fi QR"


    if qr_type == "sms":

        value = form_data.get(
            "sms_phone",
            ""
        ).strip()

        return value or "SMS QR"


    if qr_type == "whatsapp":

        value = form_data.get(
            "whatsapp_phone",
            ""
        ).strip()

        return value or "WhatsApp QR"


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


# =========================================================
# GENERATE UNIQUE QR IDENTITY
# =========================================================

def generate_identity():

    characters = (
        string.ascii_uppercase
        + string.digits
    )

    while True:

        random_part = "".join(
            secrets.choice(characters)
            for _ in range(6)
        )

        identity = (
            "QR-"
            + random_part
        )


        existing = get_dynamic_qr(
            identity
        )


        if not existing:

            return identity


# =========================================================
# DOWNLOAD
# =========================================================

@app.route(
    "/download/<filename>"
)
def download(filename):

    return send_from_directory(
        QR_FOLDER,
        filename,
        as_attachment=True
    )


# =========================================================
# HISTORY
# =========================================================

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


# =========================================================
# DELETE
# =========================================================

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


# =========================================================
# CLEAR HISTORY
# =========================================================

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


# =========================================================
# DYNAMIC QR REDIRECT
# =========================================================
@app.route(
    "/r/<identity>"
)
def dynamic_redirect(identity):

    dynamic_qr = get_dynamic_qr(
        identity
    )




    # =====================================================
    # QR NOT FOUND
    # =====================================================

    if not dynamic_qr:

        return render_template(
            "dynamic_error.html",
            title="QR Not Found",
            message=(
                "This QR Identity does not exist."
            )
        ), 404


    # =====================================================
    # QR PAUSED
    # =====================================================

    if dynamic_qr["status"] != "active":

        return render_template(
            "dynamic_error.html",
            title="QR Paused",
            message=(
                "This QR code is currently "
                "paused by its owner."
            )
        ), 403


    


    # =====================================================
    # REQUEST INFORMATION
    # =====================================================

    user_agent = request.headers.get(
        "User-Agent",
        ""
    )

    ip_address = (
        request.headers.get(
            "X-Forwarded-For"
        )
        or
        request.remote_addr
        or
        "Unknown"
    )

    referrer = request.referrer or "Direct"


    # =====================================================
    # DETECT DEVICE
    # =====================================================

    device_type = detect_device(
        user_agent
    )


    # =====================================================
    # DETECT BROWSER
    # =====================================================

    browser = detect_browser(
        user_agent
    )


    # =====================================================
    # DETECT OPERATING SYSTEM
    # =====================================================

    operating_system = detect_operating_system(
        user_agent
    )


    # =====================================================
    # SAVE ANALYTICS
    # =====================================================

    record_scan(
        identity=identity,
        ip_address=ip_address,
        user_agent=user_agent,
        device_type=device_type,
        browser=browser,
        operating_system=operating_system,
        referrer=referrer
    )


    # Keep existing scan counter updated
    increment_scan_count(
        identity
    )


    # =====================================================
    # REDIRECT
    # =====================================================

    return redirect(
        dynamic_qr["destination"]
    )

# =========================================================
# MANAGE DYNAMIC QR
# =========================================================
@app.route(
    "/manage/<identity>",
    methods=["GET", "POST"]
)
def manage_qr(identity):

    dynamic_qr = get_dynamic_qr(
        identity
    )


    if not dynamic_qr:

        return render_template(
            "dynamic_error.html",
            title="QR Not Found",
            message=(
                "The requested QR Identity "
                "does not exist."
            )
        ), 404


    # =====================================================
    # POST ACTIONS
    # =====================================================

    if request.method == "POST":

        action = request.form.get(
            "action"
        )
    


        # -------------------------------------------------
        # UPDATE DESTINATION
        # -------------------------------------------------

        if action == "update":

            destination = request.form.get(
                "destination",
                ""
            ).strip()


            if not destination:

                flash(
                    "Destination cannot be empty.",
                    "error"
                )

            else:

                if not (
                    destination.startswith(
                        "http://"
                    )
                    or
                    destination.startswith(
                        "https://"
                    )
                ):

                    destination = (
                        "https://"
                        + destination
                    )


                update_dynamic_destination(
                    identity,
                    destination
                )


                flash(
                    "Destination updated successfully.",
                    "success"
                )


            return redirect(
                url_for(
                    "manage_qr",
                    identity=identity
                )
            )


        # -------------------------------------------------
        # TOGGLE STATUS
        # -------------------------------------------------

        if action == "toggle":

            if dynamic_qr["status"] == "active":

                new_status = "paused"

            else:

                new_status = "active"


            update_dynamic_status(
                identity,
                new_status
            )


            flash(
                f"QR is now {new_status}.",
                "success"
            )


            return redirect(
                url_for(
                    "manage_qr",
                    identity=identity
                )
            )


    # =====================================================
    # REFRESH DATA
    # =====================================================

    dynamic_qr = get_dynamic_qr(
        identity
    )


    # =====================================================
    # ANALYTICS
    # =====================================================

    total_scans = get_scan_count(
        identity
    )


    today_scans = get_today_scan_count(
        identity
    )


    recent_scans = get_recent_scans(
        identity,
        10
    )


    device_statistics = get_device_statistics(
        identity
    )


    browser_statistics = get_browser_statistics(
        identity
    )


    os_statistics = get_os_statistics(
        identity
    )


    daily_statistics = get_daily_statistics(
        identity,
        7
    )


    # =====================================================
    # DYNAMIC URL
    # =====================================================

    dynamic_url = url_for(
        "dynamic_redirect",
        identity=identity,
        _external=True
    )


    # =====================================================
    # DASHBOARD
    # =====================================================

    return render_template(
        "manage_qr.html",

        qr=dynamic_qr,

        dynamic_url=dynamic_url,

        total_scans=total_scans,

        today_scans=today_scans,

        recent_scans=recent_scans,

        device_statistics=device_statistics,

        browser_statistics=browser_statistics,

        os_statistics=os_statistics,

        daily_statistics=daily_statistics
    )
# =========================================================
# ABOUT
# =========================================================

@app.route("/about")
def about():

    return render_template(
        "about.html"
    )

# =========================================================
# DEVICE DETECTION
# =========================================================

def detect_device(user_agent):

    user_agent = user_agent.lower()


    if "tablet" in user_agent:

        return "Tablet"


    if (
        "mobile" in user_agent
        or
        "android" in user_agent
        or
        "iphone" in user_agent
    ):

        return "Mobile"


    return "Desktop"


# =========================================================
# BROWSER DETECTION
# =========================================================

def detect_browser(user_agent):

    user_agent = user_agent.lower()


    if "edg/" in user_agent:

        return "Edge"


    if "opr/" in user_agent:

        return "Opera"


    if "chrome" in user_agent:

        return "Chrome"


    if "firefox" in user_agent:

        return "Firefox"


    if "safari" in user_agent:

        return "Safari"


    return "Other"


# =========================================================
# OPERATING SYSTEM DETECTION
# =========================================================

def detect_operating_system(user_agent):

    user_agent = user_agent.lower()


    if "windows" in user_agent:

        return "Windows"


    if "android" in user_agent:

        return "Android"


    if "iphone" in user_agent:

        return "iOS"


    if "ipad" in user_agent:

        return "iPadOS"


    if "mac os" in user_agent:

        return "macOS"


    if "linux" in user_agent:

        return "Linux"


    return "Other"

# =========================================================
# QR EXPIRY CHECK
# =========================================================

def is_qr_expired(expires_at):

    if not expires_at:

        return False

    try:

        expiry_time = datetime.strptime(
            expires_at,
            "%Y-%m-%d %H:%M:%S"
        )

        return datetime.now() >= expiry_time

    except ValueError:

        return False
# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True,
        host="127.0.0.1",
        port=5000
    )