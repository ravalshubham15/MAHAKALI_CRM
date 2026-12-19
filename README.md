
<div align="center">

# ✦ MAHAKALI CRM ✦

### BUSINESS MANAGEMENT SYSTEM

**MAHAKALI GRINDING WORKS**

<br/>

* A smarter way to manage business operations. *

<br/>

![Python](https://img.shields.io/badge/Python-3.12-20232A?style=for-the-badge&logo=python&logoColor=E8C878)
![Django](https://img.shields.io/badge/Django-6.1-20232A?style=for-the-badge&logo=django&logoColor=E8C878)
![SQLite](https://img.shields.io/badge/Database-SQLite-20232A?style=for-the-badge&logo=sqlite&logoColor=E8C878)
![Status](https://img.shields.io/badge/Status-Completed-20232A?style=for-the-badge&logoColor=E8C878)

</div>

---

## ◈ Overview

**MAHAKALI CRM** is a web-based Business Management System developed for **MAHAKALI GRINDING WORKS**.

Built using Python and Django, this system brings essential business operations into one centralized platform — helping manage customers, orders, payments, invoices, inventory, expenses and business reports efficiently.

Designed with a clean and elegant interface, the application focuses on simplicity, organization and practical business management.

---

## ◈ Key Features

<table>
<tr>
<td width="50%">

### 👥 Customer & Orders

- Customer Management
- Order Management
- Customer Records
- Order Status Tracking

</td>
<td width="50%">

### 💳 Payments & Finance

- Payment Tracking
- Outstanding Payments
- Expense Management
- Payment Follow-up Reminders

</td>
</tr>
<tr>
<td width="50%">

### 📦 Inventory Management

- Material Management
- Stock Inward & Outward
- Stock Movement History
- Opening Stock Management
- Low Stock Alerts

</td>
<td width="50%">

### 📄 Invoices & Reports

- GST Invoice Generation
- PDF Invoice Download
- Daily & Monthly Sales Reports
- Excel & PDF Exports
- Business Reports

</td>
</tr>
<tr>
<td width="50%">

### ⚙️ Administration

- Admin Login
- Profile Management
- Password Management
- Database Backup

</td>
<td width="50%">

### 📱 Communication

- WhatsApp Invoice Message Sharing
- Customer Payment Follow-ups

</td>
</tr>
</table>

---

## ◈ Technology Stack

| Technology | Purpose |
|:--|:--|
| Python | Backend Programming |
| Django | Web Framework |
| HTML5 | Page Structure |
| CSS3 | Styling & Interface |
| SQLite | Database |
| Python-dotenv | Environment Configuration |
| xhtml2pdf | PDF Generation |

---

## ◈ Project Structure

```text
MAHAKALI_CRM/
│
├── accounts/       # Authentication & Profile
├── customers/      # Customer & Order Management
├── dashboard/      # Main Dashboard
├── expenses/       # Expense Management
├── invoices/       # GST Invoice Management
├── payments/       # Payment Tracking
├── reminders/      # Payment Reminders
├── reports/        # Business Reports
├── stock/          # Inventory Management
│
├── config/         # Django Configuration
├── templates/      # Shared Templates
│
├── backup_db.py    # Database Backup Utility
├── manage.py       # Django Management
├── requirements.txt
├── README.md
└── .gitignore
```

---

## ◈ Installation & Setup

Follow these steps to run the project locally.

### 01 — Clone Repository

```bash
git clone https://github.com/ravalshubham15/MAHAKALI_CRM.git
```

### 02 — Navigate to Project

```bash
cd MAHAKALI_CRM
```

### 03 — Create Virtual Environment

```bash
python -m venv .venv
```

### 04 — Activate Environment

**Windows PowerShell**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 05 — Install Dependencies

```bash
pip install -r requirements.txt
```

### 06 — Configure Environment Variables

Create a `.env` file in the root directory.

```env
SECRET_KEY=your-django-secret-key
DEBUG=True
```

**Important:** Never upload your actual `.env` file or secret key to GitHub.

### 07 — Apply Database Migrations

```bash
python manage.py migrate
```

### 08 — Create Administrator

```bash
python manage.py createsuperuser
```

### 09 — Start Development Server

```bash
python manage.py runserver
```

Open your browser:

`http://127.0.0.1:8000/`

---

## ◈ Design Philosophy

The interface follows a refined visual direction:

- Elegant Ivory backgrounds
- Champagne Gold accents
- Clean layouts and organized navigation
- Minimal and practical user experience

The goal is to combine professional aesthetics with everyday business functionality.

---

## ◈ Security

- Environment-based Django secret key configuration.
- `.env` excluded from version control.
- Virtual environment and local database excluded from Git.
- Authentication-protected application sections.

---

## ◈ Future Scope

Potential future enhancements:

- Cloud deployment
- Automated database backups
- Advanced analytics
- Additional business automation
- Enhanced reporting capabilities

---

<div align="center">

<br/>

### ✦ MAHAKALI GRINDING WORKS ✦

**MAHAKALI CRM**

*Business Management. Simplified.*

<br/>

[![GitHub Repository](https://img.shields.io/badge/VIEW%20SOURCE%20CODE-GitHub-20232A?style=for-the-badge&logo=github&logoColor=E8C878)](https://github.com/ravalshubham15/MAHAKALI_CRM)

<br/>

---

<sub>DESIGNED & DEVELOPED BY</sub>

# <i>Raval Shubham.</i>

<sub>CRAFTING DIGITAL SOLUTIONS</sub>

<br/>

<sub>Crafted with dedication & attention to detail.</sub>

</div>
