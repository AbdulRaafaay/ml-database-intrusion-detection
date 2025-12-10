# Machine Learning for Database Intrusion Detection

This is a research-based project developed as part of the **Database Systems Final Project** at FAST NUCES.  
It explores the use of **machine learning and anomaly detection** techniques to identify unauthorized or abnormal database access patterns.

---

## 📚 Research Basis
This project is inspired by peer-reviewed research papers:
1. A New Database Intrusion Detection Approach Based on Hybrid Meta-Heuristics — *DOI: 10.32604/cmc.2020.013739*  
2. Deep Learning-Based Intrusion Detection Systems: A Systematic Review — *DOI: 10.1109/ACCESS.2021.3097247*  
3. Unsupervised Contextual Anomaly Detection for Database Systems — *DOI: 10.1145/3514221.3517861*

---

## 🧠 Objective
To develop a **machine learning-based intrusion detection system (IDS)** capable of analyzing SQL queries and detecting malicious or abnormal patterns while minimizing false positives.

---

## ⚙️ Technologies
- Python  
- Scikit-learn  
- Flask (web dashboard)
- MySQL  
- Pandas, NumPy  
- Matplotlib (for visualization)

---

## 🚀 Implementation Overview

The system automatically executes 4 phases:

### Phase 1 & 2: Data Generation
- Generates 1000 normal SQL queries
- Generates malicious queries with role-swapping attacks
- Transforms all queries into 9-dimensional n-quiplet vectors
- Saves data to CSV files

### Phase 3: Model Training
- Loads the training data
- Initializes TSASM trainer (K-Means + Tabu Search)
- Finds 9 optimal cluster centers (user profiles)
- Saves trained profiles to `user_profiles.csv`

### Phase 4: Full Evaluation
- Tests on 1000 normal queries (measures false positives)
- Tests on malicious queries (measures false negatives)
- Calculates metrics: Accuracy, Precision, Recall, FP Rate, FN Rate

---

## 📁 Project Structure

```
ml-database-intrusion-detection/
├── Implementation_Scripts/          # Core system implementation
│   ├── app.py                      # Flask web application
│   ├── dashboard.html              # Web UI for control panel
│   ├── data_generator.py           # SQL query generation engine
│   ├── detection_engine.py         # Query analysis & detection logic
│   ├── query_transformer.py        # Query-to-vector transformation
│   ├── tsasm_trainer.py            # TSASM model training
│   ├── requirements.txt            # Python dependencies
│   └── README.md                   # Implementation guide
│
├── docs/                           # Documentation
│   └── FinalReport.pdf             # Complete project report
│
├── Presentation/                   # Project deliverables
│   ├── Presentation.pptx           # Final presentation slides
│   ├── Demo_Video.mp4              # System demonstration video
│   └── Screenshots/                # System UI screenshots
│       ├── IDS_arch.png
│       ├── detection_metrics.png
│       ├── detection_results.png
│       ├── evaluation_results.png
│       └── detection_metrics(2).png
│
└── README.md                       # This file
```

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
cd Implementation_Scripts
pip install -r requirements.txt
```

### 2. Run the Application
```bash
python app.py
```

### 3. Open Browser
Navigate to: **http://localhost:5000**

### 4. Click "Start All Phases"
Watch as the entire IDS system runs automatically!

---

## 📊 Key Features

- ✅ **Automated System**: One-click execution of all 4 phases
- ✅ **Web Dashboard**: User-friendly Flask-based control panel
- ✅ **Hybrid ML Approach**: TSASM (K-Means + Tabu Search)
- ✅ **Real-time Detection**: SQL query analysis and classification
- ✅ **Comprehensive Metrics**: Accuracy, Precision, Recall, and Error Rates
- ✅ **Research-Backed**: Based on peer-reviewed academic papers

---

## 📈 Project Status
✅ **COMPLETED** — December 2025

---

## 📄 Documentation
- Full project report: `docs/FinalReport.pdf`
- Implementation details: `Implementation_Scripts/README.md`
- Presentation slides: `Presentation/Presentation.pptx`
- Demo video: `Presentation/Demo_Video.mp4`

---

## 👤 Authors
**Abdul Rafay**  
**Kamil Saeed** 