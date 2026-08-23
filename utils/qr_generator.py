import os
import uuid
import qrcode


def generate_qr(
    form_data,
    output_folder,
    content_override=None
):
    """
    Generate a QR image.

    content_override is used for Dynamic QR.
    """

    qr_type = form_data.get(
        "qr_type",
        "text"
    )

    if content_override:

        content = content_override

    else:

        content = build_content(
            form_data,
            qr_type
        )

    if not content:

        raise ValueError(
            "Please provide content for the QR code."
        )

    os.makedirs(
        output_folder,
        exist_ok=True
    )

    filename = (
        f"qr_"
        f"{uuid.uuid4().hex[:12]}"
        f".png"
    )

    filepath = os.path.join(
        output_folder,
        filename
    )

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4
    )

    qr.add_data(content)

    qr.make(
        fit=True
    )

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    image.save(filepath)

    return filename, content


def build_content(
    form_data,
    qr_type
):
    """Build QR content based on QR type."""

    if qr_type == "text":

        return form_data.get(
            "text",
            ""
        ).strip()


    if qr_type == "url":

        url = form_data.get(
            "url",
            ""
        ).strip()

        if not url:

            raise ValueError(
                "Please enter a website URL."
            )

        if not (
            url.startswith("http://")
            or
            url.startswith("https://")
        ):

            url = "https://" + url

        return url


    if qr_type == "email":

        email = form_data.get(
            "email",
            ""
        ).strip()

        subject = form_data.get(
            "email_subject",
            ""
        ).strip()

        message = form_data.get(
            "email_message",
            ""
        ).strip()

        if not email:

            raise ValueError(
                "Please enter an email address."
            )

        return (
            f"mailto:{email}"
            f"?subject={subject}"
            f"&body={message}"
        )


    if qr_type == "phone":

        phone = form_data.get(
            "phone",
            ""
        ).strip()

        if not phone:

            raise ValueError(
                "Please enter a phone number."
            )

        return f"tel:{phone}"


    if qr_type == "wifi":

        ssid = form_data.get(
            "ssid",
            ""
        ).strip()

        password = form_data.get(
            "wifi_password",
            ""
        ).strip()

        security = form_data.get(
            "security",
            "WPA"
        )

        hidden = form_data.get(
            "hidden",
            "false"
        )

        if not ssid:

            raise ValueError(
                "Please enter Wi-Fi network name."
            )

        return (
            f"WIFI:"
            f"T:{security};"
            f"S:{ssid};"
            f"P:{password};"
            f"H:{hidden};;"
        )


    if qr_type == "sms":

        phone = form_data.get(
            "sms_phone",
            ""
        ).strip()

        message = form_data.get(
            "sms_message",
            ""
        ).strip()

        if not phone:

            raise ValueError(
                "Please enter a phone number."
            )

        return (
            f"SMSTO:"
            f"{phone}:"
            f"{message}"
        )


    if qr_type == "whatsapp":

        phone = form_data.get(
            "whatsapp_phone",
            ""
        ).strip()

        message = form_data.get(
            "whatsapp_message",
            ""
        ).strip()

        if not phone:

            raise ValueError(
                "Please enter a WhatsApp number."
            )

        return (
            "https://wa.me/"
            f"{phone}"
            f"?text={message}"
        )


    if qr_type == "contact":

        first_name = form_data.get(
            "first_name",
            ""
        ).strip()

        last_name = form_data.get(
            "last_name",
            ""
        ).strip()

        phone = form_data.get(
            "contact_phone",
            ""
        ).strip()

        email = form_data.get(
            "contact_email",
            ""
        ).strip()

        return (
            "BEGIN:VCARD\n"
            "VERSION:3.0\n"
            f"N:{last_name};{first_name}\n"
            f"FN:{first_name} {last_name}\n"
            f"TEL:{phone}\n"
            f"EMAIL:{email}\n"
            "END:VCARD"
        )


    raise ValueError(
        "Unsupported QR type."
    )