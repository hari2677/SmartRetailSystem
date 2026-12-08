# Smart Retail Business Management System

A full-stack retail management and business intelligence application built with Python, Streamlit, PySide6 and PostgreSQL (Supabase).

## Project Overview

The Smart Retail Business Management System helps manage retail products, inventory, sales transactions and business performance through two interfaces:

- **Desktop Application:** A Windows application for managing products, inventory and sales.
- **Web Application:** A responsive, read-only dashboard for viewing business information and analytics.

Both applications use a shared Supabase PostgreSQL database to maintain synchronised business data.

## Key Features

### 1. Dashboard
- Total products and inventory overview
- Revenue and gross profit KPIs
- Low-stock alerts
- Recent sales transactions

### 2. Product Management
- Add, edit and delete products (desktop)
- Search and filter products
- Track purchase and selling prices
- Monitor stock and reorder levels

### 3. Sales Management
- Point of Sale (POS) interface
- Shopping cart functionality
- Stock validation during checkout
- Automatic inventory updates
- Sales transaction history

### 4. Business Analytics
- Daily revenue and profit analysis
- Best-selling products
- Revenue by category
- Inventory reorder alerts
- Business performance indicators

### 5. Web Demonstration
- Mobile-friendly interface
- Read-only product catalogue
- Sales history and analytics
- No product editing or sales processing through the public interface

## Technology Stack

| Area | Technologies |
|---|---|
| Programming Language | Python |
| Desktop Interface | PySide6 |
| Web Interface | Streamlit |
| Database | PostgreSQL, Supabase |
| Local Database / Backup | SQLite |
| Data Analysis | Pandas |
| Visualisation | Plotly, Matplotlib |
| Database Integration | SQLAlchemy, Psycopg |
| Deployment | Streamlit Community Cloud |
| Version Control | Git, GitHub |

## System Architecture

The project uses a shared backend architecture.

- Desktop application communicates with the shared backend.
- Web application communicates with the shared backend.
- Backend modules handle products, sales, database connections and analytics.
- Supabase PostgreSQL stores the shared business data.

## Database Migration and Testing

The original SQLite database was migrated to Supabase PostgreSQL.

Migration verification:
- 9 products migrated successfully.
- 5 sales records migrated successfully.
- Product and sale IDs preserved.
- Sales relationships verified.
- No broken product relationships.
- Original SQLite database and backup preserved.

Additional tests verified that product and stock changes made through one application were reflected in the other.

## Project Structure

```text
SmartRetailSystem/
│
├── app.py
├── src/
│   ├── database.py
│   ├── product_manager.py
│   ├── sales_manager.py
│   └── analytics.py
│
├── desktop_app/
│   ├── main.py
│   ├── dashboard.py
│   ├── products.py
│   ├── sales.py
│   └── analytics.py
│
├── assets/
├── docs/
├── requirements.txt
├── .gitignore
└── README.md
```

## Running the Project Locally

### 1. Clone the repository

```bash
git clone https://github.com/hari2677/SmartRetailSystem.git
cd SmartRetailSystem
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the environment (Windows)

```powershell
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

Create a `.env` file in the project root and configure your database connection settings.

Never upload database passwords or other secrets to GitHub.

### 6. Run the web application

```bash
python -m streamlit run app.py
```

### 7. Run the Windows desktop application

```bash
python -m desktop_app.main
```

## Project Objectives

- Apply Business Informatics concepts to a practical retail business scenario.
- Integrate business processes with software applications.
- Understand database management and data migration.
- Develop desktop and web-based business solutions.
- Analyse sales, profitability and inventory performance.
- Demonstrate the integration of information systems and business intelligence.

## Future Enhancements

- User authentication and role-based access control.
- Database-level read-only permissions for the public web application.
- Advanced reporting and export functionality.
- Supplier and purchase order management.
- Automated inventory notifications.
- More advanced business intelligence dashboards.

## Author

**Hariharan Anbu**

Master's Student – Business Informatics  
Philipps-Universität Marburg, Germany

GitHub: https://github.com/hari2677

---

*This project was developed as a Business Informatics portfolio project to demonstrate practical software development, database integration, business process management and business intelligence skills.*
