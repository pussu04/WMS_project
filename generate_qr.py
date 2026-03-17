import qrcode
import os

def create_qr(data):

    folder = "static/qrcodes"

    # create folder if it doesn't exist
    if not os.path.exists(folder):
        os.makedirs(folder)

    img = qrcode.make(data)

    path = os.path.join(folder, data + ".png")

    img.save(path)

    return path