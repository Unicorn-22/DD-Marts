# DD-Mart's
Needs Python 3.10+, Node 20+, MySQL 8. Create the database first (database/database_documentation.md).

Backend:
    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env        # edit it (Windows: copy)
    python manage.py migrate
    python manage.py seed       # sample data
    python manage.py createsuperuser   # your admin account
    python manage.py runserver

Frontend (second terminal):
    cd frontend
    npm install
    npm run dev                 # http://localhost:5173

Admin: http://127.0.0.1:8000/admin/ (add, edit, delete, upload images, order status). Stats: /dashboard in the site.

API: /api/register, login, profile, categories, products, restaurants, foods, cart, orders, orders/{id}/cancel, stats.
Logout discards the token on the client.

Manual test: register, search and filter, add product and food, change quantities, check out each, view and cancel an order,
then as admin add an item and change an order status.

Before going live: set DEBUG=False, a new SECRET_KEY, HTTPS, and serve media and static files from a web server.
