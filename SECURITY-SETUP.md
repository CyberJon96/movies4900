# Django deployment security

Set `DJANGO_SECRET_KEY` in the host environment to a unique, long random value before starting this app. The previous signing key was committed to a GitHub repository and must not be reused. Replacing it invalidates existing sessions and other Django-signed values. Keep the new value outside Git and review old deployments for unexpected access if real accounts or data were used.

Run `python manage.py check --deploy` with production settings before publishing.

Movie records now have an owner. Reads remain shared among authenticated users, but only the creator or a staff account can edit or delete a movie. New records receive the owner from the authenticated request; the client cannot assign it. Existing records have no owner and remain editable only by staff until reviewed.

Two migrations are tracked: the original movie schema and the additive owner field. A fresh database can run `python manage.py migrate`. On an existing database with `api_movie` already present, verify its schema and use `python manage.py migrate --fake-initial` so Django recognizes the original table and then applies the new owner column. Back up the database before production migration.
