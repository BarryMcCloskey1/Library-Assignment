from flask import Flask, render_template
from flask_bootstrap import Bootstrap
from extensions import db
from Comments import Comments_bp

app = Flask(Comments_bp)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///comments.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
Bootstrap(app)  # Ensure Bootstrap is applied to the app
db.init_app(app)

app.register_blueprint(Comments_bp, url_prefix='/comments')

@app.route("/")
def home():
    return render_template("index.html")

if Comments_bp == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
