# RAW BOXING CLUB

A Django web application concept for a fictional independent boxing gym. It presents memberships and merchandise, supports class bookings, and provides member and staff areas. 

**Live site:** https://despinakar.pythonanywhere.com/  
**Source code:** https://github.com/despikar/raw-boxing-club

## Features

- Browse memberships and boxing gear by category.
- Search and filter catalogue items by name, category, price, colour, and size.
- Register, log in, update a profile, and view a member dashboard.
- Submit star ratings asynchronously and receive item recommendations based on ratings.
- Add items to a bag and place simulated orders.
- Book and cancel training sessions with an active membership.
- Use a custom backoffice to manage catalogue items, categories, users, training sessions, and bookings.
- View administrator analytics with date and category filters.

## User roles

| Username | Role | Demo password |
|---|---|---|
| `admin` | Super power user | Demo123! |
| `poweruser` | Power user | Demo123! |
| `owner` | Business owner | Demo123! |
| `member` | Member | Demo123! |
| `visitor` | Visitor | Demo123! |

Only Admins and Power Users can access the backoffice. Owners, Members, and Visitors cannot access it. Unauthenticated visitors can browse public pages.


## Technology

- Python 3.11
- Django 5.2.20
- SQLite
- HTML, CSS, vanilla JavaScript, and Bootstrap 5.3.3
- Pillow 13.0.0 for image handling
- Chart.js for analytics charts

## Django apps

- `public_pages` — home, about, and contact pages
- `club` — catalogue categories, profiles, and ratings
- `shop` — catalogue, bag, and simulated orders
- `members` — registration, login, profile, and dashboard
- `training` — training sessions and class bookings
- `backoffice` — custom staff administration and analytics

## Run locally on Windows

From the project folder in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py seed_demo
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/ in your browser. The demo-data command creates six categories and 20 shop items.

## Deployment and configuration

The project is deployed on PythonAnywhere over HTTPS. Production settings are supplied through the deployment environment and are not stored in this repository:

- `DJANGO_DEBUG`
- `DJANGO_SECRET_KEY`
- `DJANGO_ALLOWED_HOSTS`
- `DJANGO_CSRF_TRUSTED_ORIGINS`


## References

- Django 5.2.20: https://docs.djangoproject.com/en/5.2/
- Bootstrap 5.3.3: https://getbootstrap.com/docs/5.3/
- Chart.js: https://www.chartjs.org/
- Pillow: https://pillow.readthedocs.io/
- PythonAnywhere: https://help.pythonanywhere.com/