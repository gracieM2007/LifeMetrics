# LifeMetrics Deployment Guide

## 🏠 Local Network Access (Same WiFi)

### Step 1: Find Your Computer's IP Address

**Windows:**
```powershell
ipconfig
```
Look for "IPv4 Address" under your WiFi adapter (e.g., `192.168.1.100`)

**Mac/Linux:**
```bash
ifconfig
```
Look for `inet` address (e.g., `192.168.1.100`)

### Step 2: Start the App Normally
```bash
cd c:\Users\DELL\OneDrive\Desktop\LifeMetrics
.\.venv\Scripts\python main.py
```

### Step 3: Access from Other Devices
- **Same network computer/phone**: `http://<your-ip>:5000`
  - Example: `http://192.168.1.100:5000`
- On your computer: `http://localhost:5000`

### Troubleshooting Local Network Access:
- ✅ Both devices must be on same WiFi
- ✅ Make sure Windows Firewall allows Python on port 5000
  - Allow Python through Windows Defender Firewall
- ✅ Use the IP address shown in `ipconfig`, not `127.0.0.1`
- ✅ Other device should see the app loading on their browser

---

## 🌐 Internet Deployment (Anywhere Access)

### Option 1: Heroku (Simplest - Free Tier Limited)

**Setup:**
1. Install Heroku CLI: https://devcenter.heroku.com/articles/heroku-cli
2. Create Heroku account: https://www.heroku.com
3. Create a `Procfile` in your project root:
```
web: gunicorn main:app
```

4. Deploy:
```bash
heroku login
heroku create your-app-name
git push heroku main
heroku open
```

### Option 2: Railway.app (Recommended - Pay as You Go)

**Setup:**
1. Connect GitHub repo: https://railway.app
2. Create new project → Deploy from GitHub
3. Select your LifeMetrics repository
4. Railway auto-detects Python and deploys
5. Get public URL instantly

**Free tier includes $5/month credits - perfect for this app!**

### Option 3: PythonAnywhere (Python-Optimized)

**Setup:**
1. Create account: https://www.pythonanywhere.com
2. Upload files via web interface
3. Create new web app (choose Flask)
4. Set WSGI configuration
5. Get public URL

### Option 4: Docker + AWS/Google Cloud (Most Scalable)

**Create `Dockerfile`:**
```dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "-b", "0.0.0.0:8000", "main:app"]
```

**Deploy to any cloud: AWS, Google Cloud, Azure, Digital Ocean**

---

## 📱 Mobile Responsiveness

Your app already has mobile CSS, but ensure optimal experience:

### Test on Mobile:
1. Use Chrome DevTools (F12) → Device Toolbar (Ctrl+Shift+M)
2. Test at breakpoints:
   - 720px (tablets)
   - 480px (phones)
3. Check:
   - ✅ Sidebar collapses properly
   - ✅ Cards stack vertically
   - ✅ Buttons are touch-friendly (min 44px)
   - ✅ No horizontal scroll

### Current Mobile Features:
- Sidebar toggles for small screens
- Responsive grid layout (720px breakpoint)
- Touch-friendly button sizes
- Meta viewport tag configured

---

## 🚀 Production Checklist

Before deploying to internet, ensure:

- [ ] `FLASK_DEBUG=False` in environment
- [ ] `SECRET_KEY` set to random string
- [ ] Use Gunicorn (not Flask dev server)
- [ ] HTTPS enabled (cloud providers do this automatically)
- [ ] CSV data backed up regularly
- [ ] Error logging configured
- [ ] CORS headers set if needed

### Update `.env`:
```bash
cp .env.example .env
# Edit .env with your values
FLASK_DEBUG=False
FLASK_HOST=0.0.0.0
FLASK_PORT=8000
SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
```

### Run with Gunicorn:
```bash
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

---

## 🔐 Security Tips

1. **Never commit `.env`** - add to `.gitignore`
2. **Use HTTPS** - cloud providers handle this
3. **Validate inputs** - already done in code
4. **Rate limiting** - add if public
5. **Backup data** - regularly export CSV

---

## 📊 Data Persistence

**Current:** CSV files in `data/` folder
- Works great locally
- For cloud: Use managed database (PostgreSQL, MongoDB)

### For Production Database:
```python
# Option: SQLAlchemy with PostgreSQL
from flask_sqlalchemy import SQLAlchemy

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
db = SQLAlchemy(app)
```

---

## ✅ Quick Start Commands

### Local Network:
```bash
cd LifeMetrics
.\.venv\Scripts\python main.py
# Access on other device: http://<your-ip>:5000
```

### Production (Heroku):
```bash
echo "web: gunicorn main:app" > Procfile
git push heroku main
heroku open
```

### Production (Local with Gunicorn):
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
# Access: http://0.0.0.0:8000
```

---

## 🆘 Troubleshooting

| Problem | Solution |
|---------|----------|
| "Connection refused" | Check firewall, make sure app is running |
| "Cannot find module" | Run `pip install -r requirements.txt` |
| "Port 5000 already in use" | Use different port: `FLASK_PORT=5001` |
| "App crashes on start" | Check `.env` file, ensure data/habits.csv exists |
| "Mobile view broken" | Clear browser cache, check media queries in CSS |

