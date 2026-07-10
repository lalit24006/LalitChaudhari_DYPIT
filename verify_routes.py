import unittest
from app import app

class TestAntigravityPortalRoutes(unittest.TestCase):
    
    def setUp(self):
        """Configure the app for testing mode."""
        app.config['TESTING'] = True
        app.config['WTF_CSRF_ENABLED'] = False
        self.client = app.test_client()

    def test_home_route(self):
        """Test index page returns HTTP 200."""
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Antigravity Course Portal', response.data)

    def test_professor_route(self):
        """Test professor profile page returns HTTP 200."""
        response = self.client.get('/professor')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Dr. Adrian Vance', response.data)

    def test_notes_route(self):
        """Test lecture notes page returns HTTP 200."""
        response = self.client.get('/notes')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Lecture & Course Notes', response.data)

    def test_assignments_route(self):
        """Test assignments page returns HTTP 200."""
        response = self.client.get('/assignments')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Assignments Portal', response.data)

    def test_contact_route(self):
        """Test contact page returns HTTP 200."""
        response = self.client.get('/contact')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Contact & Course Feedback', response.data)

    def test_login_route_get(self):
        """Test login page returns HTTP 200."""
        response = self.client.get('/login')
        self.assertEqual(response.status_code, 200)
        self.assertIn(b'Secure Portal Login', response.data)

    def test_invalid_route(self):
        """Test random invalid path returns HTTP 404."""
        response = self.client.get('/random_invalid_route')
        self.assertEqual(response.status_code, 404)

if __name__ == '__main__':
    unittest.main()
