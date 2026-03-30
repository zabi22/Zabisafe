# ZabiSafe Web Platform - Deployment Guide

## 🌐 Deploy to Public Internet

### Option 1: Deploy to Render.com (FREE)

1. **Create Account**
   - Go to https://render.com
   - Sign up with GitHub

2. **Prepare Your Code**
   ```bash
   # Create a Procfile
   echo "web: gunicorn app:app" > Procfile
   
   # Create runtime.txt
   echo "python-3.11.0" > runtime.txt
   
   # Commit to Git
   git add .
   git commit -m "Ready for deployment"
   git push origin main
   ```

3. **Deploy on Render**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - Name: zabisafe
     - Environment: Python 3
     - Build Command: `pip install -r requirements.txt`
     - Start Command: `gunicorn app:app`
   - Choose FREE tier
   - Click "Create Web Service"

4. **Access Your Site**
   - Your site will be at: `https://zabisafe.onrender.com`

---

### Option 2: Deploy to Railway.app (FREE)

1. **Sign Up**
   - Go to https://railway.app
   - Login with GitHub

2. **Deploy**
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Choose your repository
   - Railway auto-detects Flask app
   - Click "Deploy"

3. **Make Public**
   - Go to Settings → Networking
   - Click "Generate Domain"
   - Your site: `https://zabisafe-production.up.railway.app`

---

### Option 3: Deploy to PythonAnywhere (FREE)

1. **Create Account**
   - Go to https://www.pythonanywhere.com
   - Sign up for free account

2. **Upload Code**
   - Go to Files tab
   - Upload all project files
   - Or use Bash console:
   ```bash
   git clone https://github.com/yourusername/zabisafe.git
   cd zabisafe
   mkvirtualenv zabisafe
   pip install -r requirements.txt
   ```

3. **Configure Web App**
   - Go to Web tab
   - Add a new web app
   - Choose "Manual configuration"
   - Python 3.10
   - Set paths:
     - Source code: `/home/yourusername/zabisafe`
     - Working directory: `/home/yourusername/zabisafe`
     - Virtualenv: `/home/yourusername/.virtualenvs/zabisafe`
   - WSGI configuration file: Edit and point to app.py

4. **Access**
   - Your URL: `https://yourusername.pythonanywhere.com`

---

### Option 4: Deploy to Heroku (Paid but Easy)

1. **Install Heroku CLI**
   ```bash
   # macOS
   brew tap heroku/brew && brew install heroku
   
   # Or download from https://devcenter.heroku.com/articles/heroku-cli
   ```

2. **Login and Deploy**
   ```bash
   heroku login
   heroku create zabisafe
   git push heroku main
   heroku ps:scale web=1
   heroku open
   ```

---

### Option 5: Self-Host on VPS (Advanced)

**DigitalOcean Droplet ($6/month)**

1. **Create Droplet**
   - Ubuntu 22.04
   - Basic plan

2. **Setup Server**
   ```bash
   ssh root@your_server_ip
   
   # Update system
   apt update && apt upgrade -y
   
   # Install Python, Nginx
   apt install python3-pip python3-venv nginx -y
   
   # Clone your repo
   git clone https://github.com/yourusername/zabisafe.git
   cd zabisafe
   
   # Setup virtualenv
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt gunicorn
   
   # Create systemd service
   nano /etc/systemd/system/zabisafe.service
   ```

3. **Systemd Service Config**
   ```ini
   [Unit]
   Description=Gunicorn instance to serve ZabiSafe
   After=network.target

   [Service]
   User=root
   Group=www-data
   WorkingDirectory=/root/zabisafe
   ExecStart=/root/zabisafe/venv/bin/gunicorn --workers 3 --bind unix:zabisafe.sock -m 007 app:app

   [Install]
   WantedBy=multi-user.target
   ```

4. **Start Service**
   ```bash
   systemctl start zabisafe
   systemctl enable zabisafe
   systemctl status zabisafe
   ```

5. **Configure Nginx**
   ```bash
   nano /etc/nginx/sites-available/zabisafe
   ```

   ```nginx
   server {
       listen 80;
       server_name your_domain.com www.your_domain.com;

       location / {
           include proxy_params;
           proxy_pass http://unix:/root/zabisafe/zabisafe.sock;
       }
   }
   ```

   ```bash
   ln -s /etc/nginx/sites-available/zabisafe /etc/nginx/sites-enabled/
   nginx -t
   systemctl restart nginx
   ```

6. **Add Domain & SSL**
   ```bash
   apt install certbot python3-certbot-nginx -y
   certbot --nginx -d your_domain.com
   ```

---

## 🔧 Post-Deployment Configuration

### 1. Change Secret Key
In `app.py`, change:
```python
app.config['SECRET_KEY'] = 'your-super-secret-key-change-this'
```

### 2. Setup Production Database
Replace SQLite with PostgreSQL for production:

```python
# In app.py
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'postgresql://user:pass@localhost/zabisafe')
```

### 3. Enable HTTPS
Most platforms provide free SSL certificates automatically.

### 4. Set Environment Variables
```bash
# On your hosting platform
export FLASK_ENV=production
export SECRET_KEY='your-random-secret-key'
export DATABASE_URL='your-database-url'
```

---

## 📱 Share Your Website

Once deployed:

1. **Share on Social Media**
   - Twitter/X
   - LinkedIn
   - Reddit (r/cybersecurity, r/learnprogramming)
   - Discord servers

2. **Submit to Directories**
   - Product Hunt
   - Hacker News Show HN
   - GitHub Education

3. **SEO Optimization**
   - Add meta tags
   - Create landing page
   - Write blog posts about cybersecurity education

---

## 🎓 Educational Use

Perfect for:
- Schools and universities
- Coding bootcamps
- Corporate training
- Personal learning

---

## Support

For issues or questions:
- Check logs on your hosting platform
- Review Flask documentation
- Join Flask Discord community
