from extensions import db

class Comments(db.Model):
    __tablename__ = 'comments'
    theme = db.Column(db.Integer, primary_key=True)
    titlecomment_type = db.Column(db.String(100), nullable=False)
    actionable_suggestion = db.Column(db.String(100), nullable=False)
    comment_date = db.Column(db.Integer, nullable=False)
    reviewer_ID = db.Column(db.String(100), nullable=False)
    priority = db.Column(db.String(100), nullable=False)
    comment = db.Column(db.String(200), nullable=False)
