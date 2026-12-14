# Django deployment security

Set `DJANGO_SECRET_KEY` in the host environment to a unique, long random value before starting this app. The previous signing key was committed to a GitHub repository and must not be reused. Replacing it invalidates existing sessions and other Django-signed values. Keep the new value outside Git and review old deployments for unexpected access if real accounts or data were used.

Run `python manage.py check --deploy` with production settings before publishing.
