from flask import Flask, request, send_file, render_template_string
from PIL import Image, ImageFilter
from io import BytesIO

app = Flask(__name__)

app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Image Processing Service</title>
    <style>
        body {
            font-family: Arial;
            background: #eef2f7;
            text-align: center;
            padding: 40px;
        }
        .container {
            background: white;
            padding: 35px;
            max-width: 550px;
            margin: auto;
            border-radius: 15px;
            box-shadow: 0 4px 15px #bbb;
        }
        h1 { color: #263c70; }
        input, select, button {
            margin: 15px;
            padding: 12px;
        }
        button {
            background: #263c70;
            color: white;
            border: none;
            border-radius: 6px;
            cursor: pointer;
        }
        .options { text-align: left; display: inline-block; }
    </style>
</head>
<body>
<div class="container">
    <h1>Image Processing Service</h1>
    <p>Upload your image and apply effects!</p>

    <form action="/process" method="POST" enctype="multipart/form-data">

        <input type="file" name="image" accept="image/*" required>

        <h3>Select operations</h3>

        <div class="options">
            <p><input type="checkbox" name="grayscale"> Grayscale</p>

            <p>
                <input type="checkbox" name="rotate"> Rotate
                <select name="angle">
                    <option value="90">90 degrees</option>
                    <option value="180">180 degrees</option>
                    <option value="270">270 degrees</option>
                </select>
            </p>

            <p><input type="checkbox" name="blur"> Blur</p>
        </div>

        <br>
        <button type="submit">Process & Download Image</button>
    </form>

    <p>Powered by Python, Flask, Pillow & Kubernetes</p>
</div>
</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


@app.route("/health")
def health():
    return {"status": "healthy"}, 200


@app.route("/process", methods=["POST"])
def process_image():

    if "image" not in request.files:
        return "Please upload an image", 400

    file = request.files["image"]

    if not file.filename:
        return "No image selected", 400

    try:
        image = Image.open(file.stream)
        image.load()
        image = image.convert("RGB")

        if request.form.get("grayscale"):
            image = image.convert("L").convert("RGB")
   if request.form.get("rotate"):
    angle = int(request.form.get("angle", 90))

    print("ROTATE CHECKBOX:", request.form.get("rotate"))
    print("ANGLE RECEIVED:", angle)

    if angle not in (90, 180, 270):
        return "Invalid rotation angle", 400

    image = image.rotate(-angle, expand=True)

    print("IMAGE ROTATED SUCCESSFULLY")

        output = BytesIO()
        image.save(output, format="PNG")
        output.seek(0)

        return send_file(
            output,
            mimetype="image/png",
            as_attachment=True,
            download_name="processed_image.png"
        )

    except Exception:
        return "Invalid or unsupported image file", 400


@app.errorhandler(413)
def file_too_large(error):
    return "Image must be smaller than 10 MB", 413


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
