# 🛍 ShopSense — AI-Powered E-Commerce Platform

A full-stack Python/Flask e-commerce platform featuring:
- **3 Recommendation Algorithms**: Collaborative Filtering, Content-Based, SVD Matrix Factorization
- **Customer Behavior Analysis**: RFM Segmentation, Sales Trends, Product Performance
- **Interactive Analytics Dashboard** with live charts
- **JWT Authentication** with registration/login
- **Shopping Cart** with checkout
- **Beautiful Dark UI** with product browsing & search

---

## 🗂 Project Structure

```
ecommerce_platform/
├── app.py                        # Flask app factory & entry point
├── run.py                        # Quick-start script
├── requirements.txt
├── .env                          # Environment variables
├── backend/
│   ├── api/
│   │   └── routes.py             # All REST API endpoints
│   ├── models/
│   │   └── models.py             # SQLAlchemy database models
│   ├── services/
│   │   └── recommendation_engine.py  # ML recommendation algorithms
│   └── utils/
│       └── seeder.py             # Database seeding with sample data
└── frontend/
    └── templates/
        └── index.html            # Single-page application (SPA)
```

---

## 🚀 Quick Start

### Option 1 — One Command (Recommended)

```bash
cd ecommerce_platform
python run.py
```

This automatically installs dependencies and seeds the database.

---

### Option 2 — Manual Setup

#### Step 1: Create Virtual Environment

```bash
cd ecommerce_platform
python -m venv venv

# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

#### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

#### Step 3: Start the App

```bash
python app.py
```

#### Step 4: Open in Browser

```
http://localhost:5000
```

---

## 🔑 Login Credentials

| Role  | Email              | Password   |
|-------|--------------------|------------|
| Admin | admin@shop.com     | admin123   |
| User  | (any seeded user)  | password123 |

---

## 📡 API Endpoints

### Auth
| Method | Endpoint            | Description         |
|--------|---------------------|---------------------|
| POST   | /api/auth/register  | Create account      |
| POST   | /api/auth/login     | Login               |
| GET    | /api/auth/me        | Current user        |

### Products
| Method | Endpoint                     | Description           |
|--------|------------------------------|-----------------------|
| GET    | /api/products                | List (search/filter)  |
| GET    | /api/products/<id>           | Product detail        |
| GET    | /api/products/<id>/similar   | Content-based recs    |
| GET    | /api/categories              | All categories        |

### Recommendations
| Method | Endpoint                         | Description              |
|--------|----------------------------------|--------------------------|
| GET    | /api/recommendations?method=...  | Personalized recs        |
| GET    | /api/recommendations/trending    | Popular products         |

Methods: `collaborative`, `content`, `svd`, `popular`

### Analytics (requires auth)
| Method | Endpoint                          | Description              |
|--------|-----------------------------------|--------------------------|
| GET    | /api/analytics/overview           | Key metrics              |
| GET    | /api/analytics/sales-trend        | Revenue over time        |
| GET    | /api/analytics/user-segments      | RFM segmentation         |
| GET    | /api/analytics/product-performance| Top products             |
| GET    | /api/analytics/category-distribution | Behavior by category  |

### Behavior & Orders
| Method | Endpoint           | Description        |
|--------|--------------------|--------------------|
| POST   | /api/behavior      | Track user action  |
| POST   | /api/orders        | Place order        |
| GET    | /api/orders/history| Order history      |

---

## 🤖 ML Algorithms Explained

### 1. Collaborative Filtering
Finds users with similar behavior patterns using **cosine similarity** on a user-item interaction matrix. Products liked by similar users are recommended.

### 2. Content-Based Filtering
Computes product similarity using **price, rating, and category features** scaled with StandardScaler and measured via cosine similarity.

### 3. SVD Matrix Factorization
Uses **Truncated SVD** (TruncatedSVD from sklearn) to decompose the sparse user-item matrix into latent factors, capturing hidden preference patterns.

### 4. RFM Segmentation
Segments customers by:
- **Recency** — days since last purchase
- **Frequency** — number of purchases
- **Monetary** — total spend

Segments: Champions → Loyal Customers → Potential Loyalists → At Risk → Lost

---

## 🛠 Tech Stack

| Layer       | Technology                          |
|-------------|-------------------------------------|
| Backend     | Python 3.8+, Flask 3.0, SQLAlchemy  |
| Database    | SQLite (dev) / PostgreSQL (prod)    |
| ML/Analytics| scikit-learn, pandas, numpy, scipy  |
| Auth        | Flask-JWT-Extended, Flask-Bcrypt    |
| Frontend    | Vanilla JS, Chart.js (SPA)          |
| Styling     | Custom CSS, Google Fonts            |

---

## ⚙️ Environment Variables (.env)

```env
SECRET_KEY=your-secret-key
JWT_SECRET_KEY=your-jwt-secret
DATABASE_URL=sqlite:///ecommerce.db   # or postgresql://...
FLASK_ENV=development
FLASK_DEBUG=True
```

---

## 🐛 Troubleshooting

**Port already in use:**
```bash
# macOS/Linux
lsof -ti:5000 | xargs kill -9
# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
```

**Database reset:**
```bash
rm ecommerce.db
python app.py   # re-seeds automatically
```

**Import errors:**
```bash
pip install -r requirements.txt --upgrade
```
