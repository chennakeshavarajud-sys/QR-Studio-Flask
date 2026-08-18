import os
import re
import uuid
import qrcode


def clean_phone(phone):
    """
    Keep only digits from a phone number.
    Example:
    +91 98765-43210 -> 919876543210
    """
    return re.sub(r"\D", "", phone or "")


def build_qr_content(data):
    """
    Convert form data into the correct QR-compatible format.
    """

    qr_type = data.get("qr_type", "text")

    if qr_type == "text":
        text = data.get("text", "").strip()

        if not text:
            raise ValueError("Please enter some text.")

        return text

    elif qr_type == "url":
        url = data.get("url", "").strip()

        if not url:
            raise ValueError("Please enter a URL.")

        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        return url

    elif qr_type == "email":
        email = data.get("email", "").strip()
        subject = data.get("subject", "").strip()
        message = data.get("message", "").strip()

        if not email:
            raise ValueError("Please enter an email address.")

        content = f"mailto:{email}"

        parameters = []

        if subject:
            parameters.append(f"subject={subject}")

        if message:
            parameters.append(f"body={message}")

        if parameters:
            content += "?" + "&".join(parameters)

        return content

    elif qr_type == "phone":
        phone = clean_phone(data.get("phone", ""))

        if not phone:
            raise ValueError("Please enter a phone number.")

        return f"tel:{phone}"

    elif qr_type == "wifi":
        ssid = data.get("ssid", "").strip()
        password = data.get("password", "").strip()
        security = data.get("security", "WPA").strip()
        hidden = data.get("hidden", "false")

        if not ssid:
            raise ValueError("Please enter the Wi-Fi network name.")

        return (
            f"WIFI:"
            f"T:{security};"
            f"S:{ssid};"
            f"P:{password};"
            f"H:{hidden};;"
        )

    elif qr_type == "sms":
        phone = clean_phone(data.get("sms_phone", ""))
        message = data.get("sms_message", "").strip()

        if not phone:
            raise ValueError("Please enter a phone number.")

        return f"SMSTO:{phone}:{message}"

    elif qr_type == "whatsapp":
        phone = clean_phone(data.get("whatsapp_phone", ""))
        message = data.get("whatsapp_message", "").strip()

        if not phone:
            raise ValueError("Please enter a WhatsApp number.")

        content = f"https://wa.me/{phone}"

        if message:
            content += "?text=" + message.replace(" ", "%20")

        return content

    elif qr_type == "contact":
        first_name = data.get("first_name", "").strip()
        last_name = data.get("last_name", "").strip()
        organization = data.get("organization", "").strip()
        phone = clean_phone(data.get("contact_phone", ""))
        email = data.get("contact_email", "").strip()
        website = data.get("website", "").strip()

        if not first_name and not last_name:
            raise ValueError("Please enter at least a first or last name.")

        full_name = f"{first_name} {last_name}".strip()

        vcard = [
            "BEGIN:VCARD",
            "VERSION:3.0",
            f"N:{last_name};{first_name};;;",
            f"FN:{full_name}",
        ]

        if organization:
            vcard.append(f"ORG:{organization}")

        if phone:
            vcard.append(f"TEL:{phone}")

        if email:
            vcard.append(f"EMAIL:{email}")

        if website:
            vcard.append(f"URL:{website}")

        vcard.append("END:VCARD")

        return "\n".join(vcard)

    else:
        raise ValueError("Invalid QR type selected.")


def generate_qr(data, output_folder):
    """
    Build QR content and generate a PNG image.
    """

    content = build_qr_content(data)

    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )

    qr.add_data(content)
    qr.make(fit=True)

    image = qr.make_image(
        fill_color="black",
        back_color="white"
    )

    os.makedirs(output_folder, exist_ok=True)

    filename = f"qr_{uuid.uuid4().hex}.png"
    filepath = os.path.join(output_folder, filename)

    image.save(filepath)

    return filename, content