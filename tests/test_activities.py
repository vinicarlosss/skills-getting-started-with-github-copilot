import pytest


class TestGetActivities:
    """Tests for GET /activities endpoint."""
    
    def test_get_activities_returns_all_activities(self, client):
        """Should return all activities with their details."""
        response = client.get("/activities")
        
        assert response.status_code == 200
        activities = response.json()
        assert len(activities) == 3
        assert "Chess Club" in activities
        assert "Programming Class" in activities
        assert "Gym Class" in activities
    
    def test_activity_has_required_fields(self, client):
        """Should return activities with all required fields."""
        response = client.get("/activities")
        activities = response.json()
        
        for activity_name, activity_data in activities.items():
            assert "description" in activity_data
            assert "schedule" in activity_data
            assert "max_participants" in activity_data
            assert "participants" in activity_data
            assert isinstance(activity_data["participants"], list)
    
    def test_participant_count_is_accurate(self, client):
        """Should show correct participant counts."""
        response = client.get("/activities")
        activities = response.json()
        
        assert len(activities["Chess Club"]["participants"]) == 2
        assert len(activities["Programming Class"]["participants"]) == 2
        assert len(activities["Gym Class"]["participants"]) == 2


class TestSignupForActivity:
    """Tests for POST /activities/{activity_name}/signup endpoint."""
    
    def test_signup_new_student_successfully(self, client):
        """Should successfully sign up a new student for an activity."""
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "newstudent@mergington.edu"}
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "Signed up" in result["message"]
        assert "newstudent@mergington.edu" in result["message"]
        
        # Verify participant was added
        activities = client.get("/activities").json()
        assert "newstudent@mergington.edu" in activities["Chess Club"]["participants"]
    
    def test_signup_increases_participant_count(self, client):
        """Should increase the participant count when signing up."""
        # Get initial count
        initial_count = len(client.get("/activities").json()["Chess Club"]["participants"])
        
        # Sign up new student
        client.post(
            "/activities/Chess Club/signup",
            params={"email": "extra@mergington.edu"}
        )
        
        # Verify count increased
        new_count = len(client.get("/activities").json()["Chess Club"]["participants"])
        assert new_count == initial_count + 1
    
    def test_signup_duplicate_student_returns_400(self, client):
        """Should return 400 error when student tries to sign up twice."""
        response = client.post(
            "/activities/Chess Club/signup",
            params={"email": "michael@mergington.edu"}
        )
        
        assert response.status_code == 400
        result = response.json()
        assert "already signed up" in result["detail"].lower()
    
    def test_signup_nonexistent_activity_returns_404(self, client):
        """Should return 404 error when activity doesn't exist."""
        response = client.post(
            "/activities/Nonexistent Activity/signup",
            params={"email": "student@mergington.edu"}
        )
        
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()
    
    def test_signup_multiple_activities(self, client):
        """Should allow a student to sign up for multiple activities."""
        # Sign up for first activity
        response1 = client.post(
            "/activities/Chess Club/signup",
            params={"email": "versatile@mergington.edu"}
        )
        assert response1.status_code == 200
        
        # Sign up for second activity
        response2 = client.post(
            "/activities/Programming Class/signup",
            params={"email": "versatile@mergington.edu"}
        )
        assert response2.status_code == 200
        
        # Verify student is in both activities
        activities = client.get("/activities").json()
        assert "versatile@mergington.edu" in activities["Chess Club"]["participants"]
        assert "versatile@mergington.edu" in activities["Programming Class"]["participants"]


class TestUnregisterFromActivity:
    """Tests for DELETE /activities/{activity_name}/unregister endpoint."""
    
    def test_unregister_existing_participant_successfully(self, client):
        """Should successfully unregister an existing participant."""
        response = client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "michael@mergington.edu"}
        )
        
        assert response.status_code == 200
        result = response.json()
        assert "Unregistered" in result["message"]
        assert "michael@mergington.edu" in result["message"]
        
        # Verify participant was removed
        activities = client.get("/activities").json()
        assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]
    
    def test_unregister_decreases_participant_count(self, client):
        """Should decrease the participant count when unregistering."""
        # Get initial count
        initial_count = len(client.get("/activities").json()["Chess Club"]["participants"])
        
        # Unregister a student
        client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "michael@mergington.edu"}
        )
        
        # Verify count decreased
        new_count = len(client.get("/activities").json()["Chess Club"]["participants"])
        assert new_count == initial_count - 1
    
    def test_unregister_nonexistent_participant_returns_400(self, client):
        """Should return 400 error when participant is not registered."""
        response = client.delete(
            "/activities/Chess Club/unregister",
            params={"email": "notregistered@mergington.edu"}
        )
        
        assert response.status_code == 400
        result = response.json()
        assert "not registered" in result["detail"].lower()
    
    def test_unregister_from_nonexistent_activity_returns_404(self, client):
        """Should return 404 error when activity doesn't exist."""
        response = client.delete(
            "/activities/Nonexistent Activity/unregister",
            params={"email": "someone@mergington.edu"}
        )
        
        assert response.status_code == 404
        result = response.json()
        assert "not found" in result["detail"].lower()
    
    def test_unregister_then_signup_again(self, client):
        """Should allow a student to sign up again after unregistering."""
        email = "michael@mergington.edu"
        
        # Unregister
        response1 = client.delete(
            "/activities/Chess Club/unregister",
            params={"email": email}
        )
        assert response1.status_code == 200
        
        # Sign up again
        response2 = client.post(
            "/activities/Chess Club/signup",
            params={"email": email}
        )
        assert response2.status_code == 200
        
        # Verify they're back in the activity
        activities = client.get("/activities").json()
        assert email in activities["Chess Club"]["participants"]


class TestRootRedirect:
    """Tests for GET / endpoint."""
    
    def test_root_redirects_to_static_index(self, client):
        """Should redirect from / to /static/index.html."""
        response = client.get("/", follow_redirects=False)
        
        assert response.status_code == 307
        assert "/static/index.html" in response.headers["location"]
