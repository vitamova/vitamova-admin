# Usage dashboard

Serve over HTTPS only. Before switching traffic, run migrations as the web service user and provision a staff login with `python manage.py createsuperuser` from webapp. Staff accounts use a separate private SQLite file in the service user's home so a new checkout does not remove the credentials. Protect and back it up independently. Existing checkout-local staff accounts are not automatically copied. Keep the dashboard behind private access or an identity-aware proxy with rate limits.

The reporting connection reads auth_user and points in Vitamova PostgreSQL. Grant the reporting role only the required SELECT privileges. Its password and the dashboard's independent Django secret come from the service user's data.json. The dashboard never needs the app's Stripe credentials.

Sign-ins are rolling counts of accounts by last_login. Users who keep an existing session can practice without a new sign-in. Registrations are based on date_joined. Points are cumulative. Validate these readings with a staging database before rollout.

Practice counts distinct users with positive points in each rolling window, using the timestamp column referenced by the app's dev branch. Check the column and its time zone against staging before rollout.
