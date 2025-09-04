#!/bin/bash

#!/bin/sh
set -e

echo "Waiting for database..."
python manage.py migrate

echo "Checking for admin user..."
python manage.py shell -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(email='admin@admin.com').exists():
    print('Creating admin user...')
    User.objects.create_superuser('admin', 'admin@admin.com', 'admin123')
    print('Admin user created successfully!')
else:
    print('Admin user already exists.')
"

python manage.py collectstatic --noinput

echo "Starting server..."
exec "$@"
