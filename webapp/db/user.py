import psycopg2
from django.conf import settings

class User:
    def __init__(self):
        self.conn = psycopg2.connect(
            connect_timeout=5,
            options="-c default_transaction_read_only=on -c statement_timeout=5000",
            host="vitamova-db.cluster-cartvcorpihi.us-east-1.rds.amazonaws.com",
            database="vitamova",
            user="admin_app",
            password=settings.DB_PASSWORD
        )
        self.cursor = self.conn.cursor()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        try:
            self.cursor.close()
        finally:
            self.conn.close()

    def summary(self):
        self.cursor.execute("""
            SELECT COUNT(*) FILTER (WHERE date_joined >= NOW() - INTERVAL '24 hours'),
                   COUNT(*) FILTER (WHERE date_joined >= NOW() - INTERVAL '7 days'),
                   COUNT(*) FILTER (WHERE date_joined >= NOW() - INTERVAL '30 days'),
                   COUNT(*),
                   COUNT(*) FILTER (WHERE last_login >= NOW() - INTERVAL '24 hours'),
                   COUNT(*) FILTER (WHERE last_login >= NOW() - INTERVAL '7 days'),
                   COUNT(*) FILTER (WHERE last_login >= NOW() - INTERVAL '30 days')
              FROM auth_user
        """)
        counts = dict(zip((
            "users_last_24_hours", "users_last_7_days", "users_last_30_days",
            "users_all_time", "login_day", "login_week", "login_month",
        ), self.cursor.fetchone(), strict=True))

        self.cursor.execute("""
            SELECT COUNT(DISTINCT user_id) FILTER (WHERE "timestamp" >= NOW() - INTERVAL '24 hours'),
                   COUNT(DISTINCT user_id) FILTER (WHERE "timestamp" >= NOW() - INTERVAL '7 days'),
                   COUNT(DISTINCT user_id)
            FROM points
            WHERE points > 0 AND "timestamp" BETWEEN NOW() - INTERVAL '30 days' AND NOW()
        """)
        counts.update(zip(("active_day", "active_week", "active_month"),
                          self.cursor.fetchone(), strict=True))
        return counts

    def top(self, limit=10):
        # Get sum of points from the points table for each user
        # user_id maps to id in auth_user
        # Return in descending order of points
        # Need to have first_name, last_name, and email from auth_user
        self.cursor.execute(
            """
            SELECT u.first_name, u.last_name, u.email, COALESCE(SUM(p.points), 0) as total_points
            FROM auth_user u
            LEFT JOIN points p ON u.id = p.user_id
            GROUP BY u.id
            ORDER BY total_points DESC, u.id
            LIMIT %s
            """,
            (limit,)
        )
        result = self.cursor.fetchall()
        # Should be returned as a list of dicts with keys: first_name, last_name, email, total_points
        return [
            {
                "first_name": row[0],
                "last_name": row[1],
                "email": row[2],
                "total_points": row[3]
            }
            for row in result
        ]
