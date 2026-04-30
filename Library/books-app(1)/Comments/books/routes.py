from flask import Blueprint, jsonify, request, render_template, url_for, redirect
from extensions import db
from .models import Comments
from sqlalchemy.sql import func


# Initialize the Blueprint
comments_bp = Blueprint('comments', __name__, template_folder='../templates')

# ------------------- Existing Comment Routes -------------------

@comments_bp.route("/add", methods=["GET", "POST"])
def add_comments():
    if request.method == "POST":
        theme = request.form.get("theme")
        comment_type = request.form.get("comment_type")
        relevance = request.form.get("relevance")
        actionable_suggestion = request.form.get("actionable-suggestion")
        comment_date = request.form.get("comment_date")
        reviewer_id = request.form.get("reviewer.id")
        priority = request.form.get("priority")
        comment = request.form.get("comment")
        new_comment = Comments(theme=theme, comment_type=comment_type, relevance=relevance, actionable_suggestion=actionable_suggestion, comment_date=int(comment_date), reviewer_id=reviewer_id, priority=priority, comment=comment)
        db.session.add(new_comment)
        db.session.commit()
        return redirect(url_for("comment.view_comments"))
    return render_template("add_comment.html")

@comments_bp.route("/")
def view_comment():
    comment_type_filter = request.args.get("comment_type", "").strip()
    sort_order = request.args.get("sort", "asc").lower()
    query = Comments.query
    if comment_type_filter:
        query = query.filter(Comments.comment_type.ilike(f"%{comment_type_filter}%"))
    query = query.order_by(Comments.relevance.asc() if sort_order == "asc" else Comments.relevance.desc())
    Comments = query.all()
    return render_template("view_comment.html", Comments=Comments, theme_filter=theme_filter, sort_order=sort_order)

@comments_bp.route("/edit/<int:reviewer_id>", methods=["GET", "POST"])
def edit_Comments(reviewer_id):
    Comments = Comments.query.get_or_404(reviewer_id_id)
    if request.method == "POST":
        Comments.theme = request.form.get("theme")
        Comments.relevance = request.form.get("relevance")
        Comments.actionable_suggestion = request.form.get("actionable_suggestion") 
        Comments.comment_date = int(request.form.get("comment_date"))
        Comments.reviewer_id = request.form.get("reviewer_id")
        Comments.priority = request.form.get("priority")
        Comments.comment = request.form.get("comment")
        db.session.commit()
        return redirect(url_for("Comments.view_Comments"))
    return render_template("edit_Comments.html", Comments=Comments)

@comments_bp.route("/delete/<int:reviewer_id>", methods=["POST"])
def delete_Comment(reviewer_id):
    Comments = Comments.query.get_or_404(reviewer_id)
    db.session.delete(Comments)
    db.session.commit()
    return redirect(url_for("Comments.view_Comments"))

@comments_bp.route("/add_json", methods=["POST"])
def add_Comments_json():
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400
    data = request.get_json()
    theme = data.get("theme")
    relevance = data.get("relevance")
    actionable_suggestion = data.get("actionable_suggestion")
    comment_date = data.get("comment_date")
    reviewer_id = data.get("reviewer_id")
    priority = data.get("priority")
    comment = data.get("comment")
    if not theme or not relevance or not actionable_suggestion or not comment_date or isinstance(comment_date, int) or not reviewer_id or not priority or not comment:
        return jsonify({"error": "Invalid data"}), 400
    new_comment = Comments(theme=theme, relevance=relevance, actionable_suggestion=actionable_suggestion, comment_date=comment_date, reviewer_id=reviewer_id, priority=priority, comment=comment)
    db.session.add(new_comment)
    db.session.commit()
    return jsonify({
        "message": "Comment added successfully",
        "Comment": {"theme": theme, "relevance": relevance, "actionable_suggestion": actionable_suggestion, "comment_date": comment_date, "reviewer_id": reviewer_id, "priority":priority, "comment": comment}
    }), 201

@comments_bp.route("/add_comment_json", methods=["POST"])
def add_comment_json():
    """
    Endpoint to add multiple comments from a JSON file.
    Expects a JSON array of comments, where each comment has 'theme', 'relevance', 'actionable_suggestion', 'comment_date', 'reviewer_id', 'priority', and 'comment' fields.
    """
    # Ensure the request contains JSON data
    if not request.is_json:
        return jsonify({"error": "Request must be JSON"}), 400

    # Parse JSON data from the request
    data = request.get_json()

    # Validate that the input is a list
    if not isinstance(data, list):
        return jsonify({"error": "JSON data must be a list of comments"}), 400

    new_comments = []  # List to track successfully added comments

    # Iterate through the list of comments
    for comments_data in data:
        # Extract fields from each comments
        theme = comments_data.get("theme")
        relevance = comments_data.get("relevance")
        actionable_suggestion = comments_data.get("actionable_suggestion")
        comment_date = comments_data.get("comment_data")
        reviewer_id = comments_data.get("reviewer_id")
        priority = comments_data.get("priority")
        comment = comments_data.get("comments")

        # Validate each Comment's data
        if not theme or not relevance or not actionable_suggestion or not isinstance(comment_date, int) or not reviewer_id or not priority or not comment:
            return jsonify({"error": f"Invalid data for Comment: {Comments_data}"}), 400

        # Create a new Comment instance
        new_comments = Comments(theme=theme, relevance=relevance, actionable_suggestion=actionable_suggestion, comment_date=comment_date, reviewer_id=reviewer_id, priority=priority, comment=comment)
        db.session.add(new_comments)  # Add to the database session
        new_comments.append(new_comments)  # Track the added comment

    # Commit all changes to the database
    db.session.commit()

    # Return a success response with the details of the added comments
    return jsonify({
        "message": f"{len(new_comments)} comments added successfully",
        "Commnets": [
            {"theme": theme, "relevance": relevance, "actionable_suggestion": actionable_suggestion, "comment-date": comment_date, "reviewer_id": reviewer_id, "priority": priority, "comment": comment}
            for Comments in new_comments
        ]
    }), 201

# ------------------- New Feedback Comment Routes -------------------


@comments_bp.route("/search", methods=["GET"])
def get_comments_by_phrase():
    """Retrieve comments with a specific phrase in the theme."""
    phrase = request.args.get('phrase', '').strip()
    if not phrase:
        return jsonify({"error": "Phrase is required"}), 400
    Comments = Comments.query.filter(Comments.theme.ilike(f"%{phrase}%")).all()
    return jsonify([{"theme": Comments.theme, "reviewer_id": Comments.reviewer_id, "comment_date": Comments.comment_date} for Comments in Comments]), 200


@comments_bp.route("/length", methods=["GET"])
def get_comments_by_author_length():
    """Retrieve comments where the author's name meets a minimum length."""
    min_length = request.args.get('min_length', type=int)
    if min_length is None:
        return jsonify({"error": "min_length is required"}), 400
    Comments = Comments.query.filter(func.length(Comments.theme) >= min_length).all()
    return jsonify([{"theme": Comments.theme, "reviewer_id": Comments.reviewer_id, "comment_date": Comments.comment_date} for Comments in Comments]), 200


@comments_bp.route("/update", methods=["PUT", "PATCH"])
def update_multiple_comments():
    """Batch update comment information."""
    data = request.get_json()
    reviewer_id = data.get('Reviewer_id', [])
    new_comment_date = data.get('comment_date')

    if not reviewer_id or not new_comment_date:
        return jsonify({"error": "reviewer_id and comment date are required"}), 400

    Comments = Comments.query.filter(Comments.reviewer_id.in_(reviewer_id)).all()
    for Comments in Comments:
        Comments.comment_date = new_comment_date
    db.session.commit()

    return jsonify({"message": f"{len(Comments)} comments updated"}), 200


@comments_bp.route("/delete_by_reviewer_id", methods=["DELETE"])
def delete_comments_by_reviewer_id():
    """Delete all comments by a specific author."""
    reviewer_id = request.args.get('reviewer_id')
    if not reviewer_id:
        return jsonify({"error": "review id is required"}), 400

    deleted_count = Comments.query.filter_by(reviewer_id=reviewer_id).delete()
    db.session.commit()

    return jsonify({"message": f"{deleted_count} comments deleted"}), 200


@comments_bp.route("/stats", methods=["GET"])
def get_comments_statistics():
    """Retrieve statistics about comments."""
    avg_title_length = db.session.query(func.avg(func.length(Comments.Comments))).scalar()
    most_common_comment_date = db.session.query(Comments.comment_date, func.count(Comments.comment_date))\
                                  .group_by(Comments.comment_date)\
                                  .order_by(func.count(Comments.comment_date).desc()).first()
    comments_per_year = db.session.query(Comment_date, func.count(Reviewer.id))\
                               .group_by(Comment_date).all()

    stats = {
        "average_comment_length": avg_comment_length or 0,
        "most_common_comment_date": most_common_comment_date[0] if most_common_comment_date else None,
        "Comments_per_year": {year: count for year, count in comment_per_year}
    }
    return jsonify(stats), 200