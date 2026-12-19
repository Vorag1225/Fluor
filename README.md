# Fluor

Fluor is a small social platform built with Django. Users can register, publish posts, comment, upvote and downvote posts and comments, create and join communities, and customize their profile with an avatar and a short bio.

## Requirements

- **Python 3.12 or newer** (Django 6.1 supports Python 3.12, 3.13 and 3.14)
- pip

## Getting started

### 1. Create a virtual environment

Create a virtual environment for the project (or use an existing one).

```bash
python -m venv venv
```

Activate it:

```bash
# Windows (PowerShell)
venv\Scripts\Activate.ps1

# Windows (cmd)
venv\Scripts\activate.bat

# Linux / macOS
source venv/bin/activate
```

### 2. Install dependencies

From the repository root:

```bash
pip install -r requirements.txt
```

### 3. Configure environment variables

The project reads its secret key from a `.env` file located next to `settings.py`.

1. Go to the `fluor/fluor/` folder (the one that contains `settings.py`).
2. Copy `.env.example` to `.env`.
3. Replace the placeholder value of `SECRET_KEY` with your own key.

You can generate a key with:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

The resulting `.env` file should look like this:

```
SECRET_KEY="your-generated-key"
```

> Never commit your `.env` file to version control.

### 4. Set up the database

Go to the `fluor` folder (the one that contains `manage.py`) and apply the migrations. This creates the SQLite database.

```bash
cd fluor
python manage.py migrate
```

Optionally, create an administrator account to access the admin panel at `/admin/`:

```bash
python manage.py createsuperuser
```

### 5. Run the development server

```bash
python manage.py runserver
```

The site is now available at [http://127.0.0.1:8000](http://127.0.0.1:8000).

## Running on your local network

To open the site from other devices on your network (for example, from a phone):

1. Open `fluor/fluor/settings.py`.
2. Add your computer's local IP address to the `ALLOWED_HOSTS` list, for example:

   ```python
   ALLOWED_HOSTS = ['192.168.1.1']
   ```

3. Start the server on that address and port:

   ```bash
   python manage.py runserver 192.168.1.1:8000
   ```

   Alternatively, use `python manage.py runserver 0.0.0.0:8000` to listen on all network interfaces (the IP you use in the browser must still be listed in `ALLOWED_HOSTS`).

4. On the other device, open `http://192.168.1.1:8000`.

If the page does not load, check that your firewall allows incoming connections on port 8000.

## Notes

- The project is configured for development (`DEBUG = True`). Do not use these settings in production.
- Uploaded avatars are stored in the `fluor/media/` folder.
- Avatar requirements: JPG, PNG or WEBP, up to 10 MB, between 64×64 and 4096×4096 pixels.
- Emails (if any are sent) are printed to the console by the development server.
