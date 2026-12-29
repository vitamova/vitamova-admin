from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase


@patch("webapp.views.db.User")
class DashboardTests(TestCase):
    def test_anonymous(self, metrics):
        self.assertRedirects(self.client.get("/"), "/login/?next=/")
        metrics.assert_not_called()

    def test_nonstaff(self, metrics):
        self.client.force_login(get_user_model().objects.create_user("learner"))
        self.assertEqual(self.client.get("/").status_code, 302)
        metrics.assert_not_called()

    def test_staff_sign_in_and_out(self, metrics):
        get_user_model().objects.create_user("staff", password="test-pass", is_staff=True)
        data = metrics.return_value.__enter__.return_value
        data.summary.return_value = {"active_day": 8, "active_week": 20, "active_month": 43, "login_day": 17, "login_week": 30, "login_month": 90}
        data.top.return_value = []
        response = self.client.post("/login/", {"username": "staff", "password": "test-pass"})
        self.assertEqual(response.url, "/")
        page = self.client.get("/")
        self.assertContains(page, "17 in 24 hours")
        self.assertContains(page, "8 in 24 hours")
        self.assertIn("no-store", page.headers["Cache-Control"])
        metrics.return_value.__exit__.assert_called_once()
        self.client.post("/logout/")
        self.assertEqual(self.client.get("/").status_code, 302)

    def test_reporting_connection_closes_on_failure(self, metrics):
        from db.user import User
        with patch("db.user.psycopg2.connect") as connect:
            with self.assertRaises(ValueError):
                with User():
                    raise ValueError("failed query")
            connect.return_value.close.assert_called_once()

    def test_metric_mapping(self, metrics):
        from db.user import User
        with patch("db.user.psycopg2.connect") as connect:
            cursor = connect.return_value.cursor.return_value
            cursor.fetchone.side_effect = [(1, 2, 3, 4, 5, 6, 7), (8, 9, 10)]
            with User() as source:
                report = source.summary()
            self.assertEqual(report["users_all_time"], 4)
            self.assertEqual(report["login_month"], 7)
            self.assertEqual(report["active_month"], 10)
