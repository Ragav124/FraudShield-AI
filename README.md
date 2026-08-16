# FraudShield AI

## AI-Powered Transaction Fraud Detection System

FraudShield AI is a web-based fraud detection and transaction monitoring system designed to identify potentially suspicious financial transactions using Machine Learning.

The system analyzes transaction information such as transaction amount, transaction time, device information, transaction frequency, account age, previous transaction history, and international transaction status.

Based on these factors, FraudShield AI generates a risk score and classifies each transaction as:

- Safe
- Review
- Fraud

The application also provides transaction history, fraud alerts, analytics, location intelligence, and an AI Assistant for security insights.

---

## Project Objective

The main objective of FraudShield AI is to provide an intelligent system that can help identify suspicious transaction patterns and assist users in monitoring financial activity.

The system combines:

- Web application development
- Machine Learning
- Database management
- Risk analysis
- Explainable AI
- Data visualization
- Transaction monitoring

---

## Key Features

### 1. Secure Login

The application provides a login system to protect the FraudShield AI dashboard.

### 2. AI Transaction Analysis

Users can enter transaction details and submit them for AI-based fraud analysis.

The system evaluates multiple transaction features and generates a risk assessment.

### 3. Risk Score

Every analyzed transaction receives a risk score from 0 to 100.

The system uses the risk score to identify the transaction risk level.

- Low Risk
- Medium Risk
- High Risk

### 4. Fraud Detection

FraudShield AI classifies transactions into:

- Safe
- Review
- Fraud

This helps users quickly identify transactions that may require attention.

### 5. Explainable AI

The system provides reasons behind the risk assessment.

For example:

- High transaction amount
- Unusual transaction time
- Unusual device
- Recently created account
- High transaction frequency
- International transaction

This makes the AI result easier to understand.

### 6. Transaction History

All analyzed transactions are stored in the database.

Users can view:

- Transaction ID
- Customer
- Amount
- Transaction type
- Location
- Risk score
- Risk level
- Status
- Transaction details

### 7. Fraud Alerts

When the system detects a suspicious transaction, it generates a fraud alert.

High-risk transactions can generate high-severity alerts, while transactions requiring additional checking can generate review alerts.

### 8. Analytics Dashboard

The analytics section provides an overview of transaction activity and fraud-related information.

### 9. Transaction Activity Map

The Location Intelligence feature displays transaction activity based on location, risk level, and security status.

### 10. AI Assistant

FraudShield AI includes an AI Assistant that can answer questions about the stored transaction data.

Example questions:

- How many fraud transactions are there?
- How many high-risk transactions?
- How many safe transactions?
- Give me a security summary.

### 11. Profile

The application provides a profile section for the logged-in administrator.

### 12. Responsive Interface

The application interface is designed to work across desktop, tablet, and mobile screen sizes.

---

## Innovative Features

FraudShield AI combines several security and intelligence features into one platform.

### Explainable Fraud Detection

Instead of only displaying "Fraud" or "Safe", the system provides understandable reasons behind the risk assessment.

### Risk-Based Monitoring

Transactions are continuously categorized according to their risk score and risk level.

### Location Intelligence

Transaction locations can be monitored to identify unusual activity patterns.

### AI Security Assistant

The built-in assistant allows users to ask questions about transaction security data using natural language-style questions.

---

## Technology Stack

### Frontend

- HTML5
- CSS3
- JavaScript
- Bootstrap Icons

### Backend

- Python
- Flask

### Machine Learning

- Scikit-learn
- Machine Learning model
- Pickle model file

### Database

- SQLite

### Development Tools

- Visual Studio Code
- Git
- GitHub

---

## System Workflow

```text
User Login
     |
     v
FraudShield AI Dashboard
     |
     v
Enter Transaction Details
     |
     v
Machine Learning Analysis
     |
     v
Risk Score Generation
     |
     v
Risk Classification
     |
     +-------------------+
     |                   |
     v                   v
    Safe              Review/Fraud
     |                   |
     +---------+---------+
               |
               v
       Save Transaction
               |
               v
        SQLite Database
               |
       +-------+-------+
       |       |       |
       v       v       v
   History  Alerts  Analytics
               |
               v
        AI Security Assistant


---

## Project Structure

```text
FraudShield-AI/
│
├── app.py
├── model.py
├── database.py
├── requirements.txt
├── README.md
│
├── templates/
│   ├── login.html
│   ├── dashboard.html
│   ├── transactions.html
│   ├── alerts.html
│   ├── analytics.html
│   ├── map.html
│   └── assistant.html
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
└── database/
    └── fraudshield.db
```

## Demo Login

```text
Username: admin
Password: admin123
```


## Example Transaction

A transaction analyzed by FraudShield AI may produce a result such as:

```text
Transaction Amount : ₹75,000
Risk Score         : 42%
Risk Level         : Medium Risk
Status             : Review
```

A **Review** result means the transaction has been identified as potentially suspicious and may require additional verification.

---

## Risk Classification

| Risk Score | Risk Level  | Status |
| ---------- | ----------- | ------ |
| Low        | Low Risk    | Safe   |
| Medium     | Medium Risk | Review |
| High       | High Risk   | Fraud  |

The exact classification is determined by the application's fraud detection logic and risk assessment model.

## Project Status

**Completed — Working Prototype**

FraudShield AI is a functional prototype that provides:

* Secure login
* AI-based transaction analysis
* Risk scoring
* Fraud classification
* Explainable risk reasons
* Transaction history
* Fraud alerts
* Analytics
* Location intelligence
* AI security assistant
* Responsive dashboard

---

## Future Enhancements

Future versions of FraudShield AI could include:

* Real-time transaction monitoring
* Advanced anomaly detection
* Real-time fraud notifications
* Email and SMS alerts
* Multi-user authentication
* Role-based access control
* Improved machine learning models
* Cloud database integration
* Advanced AI security analysis
* Production-grade security

---

## Conclusion

FraudShield AI demonstrates how Machine Learning, web technologies, databases, risk analysis, data visualization, and AI assistants can be combined to create an intelligent fraud detection and transaction monitoring platform.

The system helps users analyze transactions, identify suspicious activity, understand risk factors, monitor fraud alerts, and obtain security insights through a centralized dashboard.

---

## Author

**FraudShield AI — AI-Powered Transaction Fraud Detection System**



## Live Demo

[Open FraudShield AI](https://fraudshield-ai-ome5.onrender.com)
