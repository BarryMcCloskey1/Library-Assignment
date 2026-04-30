import pytest
from app import app  # Ensure your app is imported correctly
from extensions import db
from models import Comment


@pytest.fixture
def test_app():
    """Set up the test Flask app using the existing comments.db in the instance folder."""
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = "sqlite:///instance/comments.db"  
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    with app.app_context():
        yield app  # Run the test
        db.session.remove()  # Clean up session after the test

# Provide the Flask test client for sending requests
@pytest.fixture
def client(test_app):
    """Provide the Flask test client."""
    return test_app.test_client()


def test_get_comments_by_phrase(client):
    # Ensure there's at least one comments with the theme containing "Abstracts"
    response = client.get('/comments/search?phrase=Abstracts')  # Search for comments containing "Abstract"
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) > 0  # Ensure that at least one comment is found
    assert any(Comments['theme'] == "Abstracts" for Comments in data)  # Ensure the Comment "Abstracts" is returned

# Test for /length
def test_get_coments_by_comment_length(client):
    # Ensure that we have at least one comment where the theme name is longer than 60 characters
    response = client.get('/comments/length?min_length=5')  
    assert response.status_code == 200
    data = response.get_json()
    assert len(data) > 0  # Ensure that a comment is returned
    assert all(len(Comments['comment']) >= 60 for Comments in data)  # Ensure comments are >= 60 characters



# Test for /delete_by_reviewer (delete a single reviewer)
def test_delete_comments_by_Reviewer_id(client):
    response = client.delete('/Comments/delete_by_Reviewer_id?Reviewer_id= Luke Dixon')
    assert response.status_code == 200
    assert response.get_json()['message'] == "1 comments deleted"  # Assuming only one comment by that reviewer

    # Verify that the comment has been deleted
    with app.app_context():
        Comment = Comment.query.filter_by(Reviewer_id=" Luke Dixon").first()
        assert Comment is None  # Ensure the comment no longer exists

# Test for /stats
def test_get_comment_statistics(client):
    # Test for statistics (average comment length, most common relevance, comments per year)
    response = client.get('/comments/stats')
    assert response.status_code == 200
    data = response.get_json()

    # Ensure that the statistics data contains expected values
    assert data['average_comment_length'] > 0  # Ensure average title length is calculated
    assert data['most_common_relevance'] is not None  # Ensure the most common year is present
    assert len(data['comments_per_year']) > 0  # Ensure comments per year data is present
