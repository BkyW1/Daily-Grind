import os
import json
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

UPLOAD_FOLDER = 'static/galleryimages'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
DATA_FILE = 'posts.json'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def load_posts():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_posts(posts):
    with open(DATA_FILE, 'w') as f:
        json.dump(posts, f, indent=4)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/gallery')
def gallery():
    posts = load_posts()
    images = []
    if os.path.exists(UPLOAD_FOLDER):
        images = [f for f in os.listdir(UPLOAD_FOLDER) if allowed_file(f)]
    
    # Set default values if an old post doesn't have a category saved yet
    gallery_posts = {}
    for img in images:
        if img in posts:
            gallery_posts[img] = posts[img]
            if "category" not in gallery_posts[img]:
                gallery_posts[img]["category"] = "" # Default to no specific anchor
        else:
            gallery_posts[img] = {"food_name": "Cafe Find", "cafe_name": "Unknown Location", "category": ""}
            
    return render_template('gallery.html', posts=gallery_posts)

@app.route('/recipes')
def recipes():
    return render_template('recipe.html')

@app.route('/upload', methods=['GET', 'POST'])
def upload():
    if request.method == 'POST':
        if 'food-image' not in request.files:
            return "No file part in the form", 400
        
        file = request.files['food-image']
        food_name = request.form.get('food-name')
        cafe_name = request.form.get('cafe-name')
        category = request.form.get('category') # Captures the dropdown value
        
        if file.filename == '':
            return "No selected file", 400
            
        if file and allowed_file(file.filename):
            filename = os.path.basename(file.filename)
            os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
            
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            posts = load_posts()
            posts[filename] = {
                "food_name": food_name,
                "cafe_name": cafe_name,
                "category": category # Saves the category anchor tag!
            }
            save_posts(posts)
            
            return redirect(url_for('gallery'))

    return render_template('upload.html')

@app.route('/delete/<filename>', methods=['POST'])
def delete_post(filename):
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    if os.path.exists(file_path):
        os.remove(file_path)
    
    posts = load_posts()
    if filename in posts:
        del posts[filename]
        save_posts(posts)
        
    return redirect(url_for('gallery'))

if __name__ == '__main__':
    app.run(debug=True)