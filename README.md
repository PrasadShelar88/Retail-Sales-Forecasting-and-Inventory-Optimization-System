# 🛒 Retail Sales Forecasting & Inventory Optimization System

## 📌 Project Overview

The **Retail Sales Forecasting & Inventory Optimization System** is an end-to-end data science project that predicts future product demand and optimizes inventory decisions using machine learning.

This project simulates a real-world retail environment where businesses need to maintain the right stock levels to maximize profit and minimize losses.

---

## 🎯 Problem Statement

Retail businesses often face two major challenges:

* ❌ **Stockouts** → Lost sales and dissatisfied customers
* ❌ **Overstocking** → Increased holding costs and wasted capital

This system solves these problems by:

* Forecasting future sales
* Recommending optimal inventory levels
* Generating reorder decisions

---

## 🏢 Industry Relevance

Used by companies like:

* Amazon, Flipkart
* Walmart, Reliance Retail
* D-Mart, BigBasket

This system helps:

* Improve demand planning
* Optimize supply chain operations
* Reduce operational costs
* Increase revenue

---

## 💡 Key Features

* 📊 Synthetic Retail Data Simulation
* 📈 Sales Forecasting using Machine Learning
* 📦 Inventory Optimization (ROP, Safety Stock, EOQ)
* 📉 Trend & Category Analysis
* 🌐 Interactive Dashboard (React + FastAPI)
* 🔁 API-based architecture

---

## 🧰 Tech Stack

### Backend

* Python
* FastAPI
* Pandas, NumPy
* Scikit-learn
* Uvicorn

### Frontend

* React (Vite)
* Axios
* Chart.js

---

## 🏗️ Project Architecture

```
User (Frontend)
       ↓
React Dashboard (Charts + UI)
       ↓
FastAPI Backend
       ↓
ML Model + Inventory Logic
       ↓
Predictions + Recommendations
```

---

## 📁 Folder Structure

```
Retail-Forecasting-System/

├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── model.py
│   │   ├── inventory.py
│   │   ├── simulation.py
│   ├── data/
│   ├── models/
│   ├── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── components/
│   ├── package.json
│
├── README.md
```

---

## ⚙️ Installation & Setup

### 🔹 Backend Setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate   # Windows
# source venv/bin/activate  # Mac/Linux

pip install -r requirements.txt
uvicorn app.main:app --reload
```

Backend runs at:
👉 http://127.0.0.1:8000

---

### 🔹 Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at:
👉 http://localhost:5173

---

## 🚀 How to Run the Project

### Step 1: Generate Dataset

* Click **"Generate Data"** in UI
* Synthetic retail dataset will be created

### Step 2: Train Model

* Click **"Train Model"**
* Random Forest model will be trained

### Step 3: Forecast Sales

* Select Store & Product
* Click **"Forecast"**

### Step 4: Inventory Optimization

* Enter:

  * On-hand stock
  * Lead time
* Click **"Get Recommendation"**

---

## 📊 Output Examples

* 📈 Sales Trend Graph
* 📊 Category-wise Sales
* 🔮 Forecast Graph
* 📦 Inventory Recommendation Table

---

## 📦 Inventory Logic Used

* **Safety Stock (SS)**
* **Reorder Point (ROP)**
* **Economic Order Quantity (EOQ)**

---

## 🧪 Virtual Simulation

Since real company data is not available, this project:

* Generates synthetic retail data
* Simulates:

  * Seasonality
  * Demand fluctuations
  * Promotions
* Applies forecasting and optimization logic

---

## 📈 Results & Insights

* Improved demand prediction accuracy
* Reduced stockout risk
* Optimized inventory levels
* Better business decision-making

---

## 🧠 Learning Outcomes

* Time Series Forecasting
* Feature Engineering
* Inventory Optimization Concepts
* API Development (FastAPI)
* Frontend Integration (React)
* End-to-End ML Pipeline

---

## 🚀 Future Improvements

* Multi-store forecasting
* Deep learning models (LSTM)
* Real-time streaming data
* Price elasticity modeling
* Weather-based forecasting
* Deployment on cloud (AWS/GCP)

---

## 💼 Resume Description

* Developed an end-to-end **Retail Forecasting & Inventory Optimization System**
* Implemented **machine learning models for demand prediction**
* Designed **inventory strategies (ROP, EOQ, Safety Stock)** to reduce stockouts

---

## 🔗 GitHub Tips

* Add screenshots in `/images`
* Upload demo video/GIF
* Use meaningful commits:

  * "Added forecasting model"
  * "Implemented inventory optimization"
  * "Built dashboard UI"

---

## 👨‍💻 Author

**Prasad Shelar**
B.Tech CSE Student
Passionate about Data Science & AI

---

## ⭐ Support

If you found this project useful:

* ⭐ Star the repo
* 🔗 Share with others
* 💬 Connect on LinkedIn

---
