# 🚗 Vehicle Parking Management System (V1)

The **Vehicle Parking Management System** is a web-based application that helps manage parking lots efficiently.  
It provides separate roles for **Admins** and **Users**, ensuring smooth allocation and monitoring of parking spaces.  

---

## ✨ Features

### 👨‍💼 Admin
- Create and manage **parking lots**  
- Add or remove **parking spots**  
- View and monitor overall **parking availability**  

### 🙋 User
- Reserve a parking spot  
- Release a spot once done  
- View **real-time availability** of spots  

---

## 🗄️ Database
- Uses **SQLite** for lightweight and local storage  
- Database is **programmatically created** on setup (no need for manual creation)  

---

## 💻 Tech Stack
- **Backend**: Flask (Python)  
- **Frontend**: HTML, CSS, Bootstrap (via Jinja2 templating)  
- **Database**: SQLite  

---

## 🚀 Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/parking-management.git
cd parking-management
```

### 2. Create and activate a virtual environment (optional but recommended)
```bash
python -m venv venv
source venv/bin/activate   # On macOS/Linux
venv\Scripts\activate      # On Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the application
```bash
python app.py
```

### The app will run locally at:
```bash
http://127.0.0.1:5000/
```