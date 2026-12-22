import tensorflow as tf
from flask import Flask, render_template, request
from keras.models import load_model
from PIL import Image
import numpy as np

app = Flask(__name__)

Cifar10 = load_model("cifar10_model.h5", compile=False)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/predict', methods=['POST'])
def predict():
    if 'file' not in request.files:
        return "No File"
    file = request.files['file']
    
    if file.filename.strip() == ' ':
        return "Please submit a file"
    
    # Analyzing Images
    img = Image.open(file)
    img = img.resize((32,32))
    img = np.array(img) / 255.0
    
    # Prediction
    img = np.expand_dims(img, axis=0)
    prediction = Cifar10.predict(img)
    
    classes = ["airplane", "automobile", "bird", "cat", "deer", "dog", "frog", "horse", "ship", "truck"]
    prediction_class = classes[np.argmax(prediction)]
    
    return f'Predicted Class: {prediction_class}'

if __name__ == '__main__':
    # app.run(debug=True)
    app.run(host='127.0.0.1', port = 5000, debug=True)