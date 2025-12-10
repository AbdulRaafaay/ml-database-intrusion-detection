# Database IDS Web Control Panel

A web-based control panel for the Database Intrusion Detection System that automatically executes all phases.

## Quick Start

### 1. Install Dependencies
```bash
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

## What Happens

The system automatically executes 4 phases:

### Phase 1&2: Data Generation (~30-60 seconds)
- Generates 1000 normal SQL queries
- Generates malicious queries with role-swapping attacks
- Transforms all queries into 9-dimensional n-quiplet vectors
- Saves data to CSV files

### Phase 3: Model Training (~1-2 minutes)
- Loads the training data
- Initializes TSASM trainer (K-Means + Tabu Search)
- Finds 9 optimal cluster centers (user profiles)
- Saves trained profiles to `user_profiles.csv`

### Phase 4: Full Evaluation (~2-4 minutes)
- Tests on 1000 normal queries (measures false positives)
- Tests on malicious queries (measures false negatives)
- Calculates metrics: Accuracy, Precision, Recall, FP Rate, FN Rate

---

## Project Files

| File | Purpose |
|------|---------|
| **app.py** | Flask web server that orchestrates all phases |
| **data_generator.py** | Generates SQL queries (normal & malicious) |
| **query_transformer.py** | Converts SQL queries to n-quiplet vectors |
| **tsasm_trainer.py** | TSASM clustering algorithm (K-Means + Tabu Search) |
| **detection_engine.py** | IDS classifier that detects anomalies |
| **templates/dashboard.html** | Beautiful web interface |
| **requirements.txt** | Python dependencies |

---

## Dashboard Features

✨ **Real-Time Monitoring**
- Live phase progress indicators
- Execution logs stream in real-time

📊 **Results Visualization**
- Accuracy, Precision, Recall metrics
- Confusion Matrix chart
- Detection Distribution chart
- Detailed results table

🎨 **Beautiful Design**
- Modern gradient theme
- Responsive layout
- Smooth animations

---

## Performance Metrics

After execution, you'll see:

- **Accuracy**: Overall correctness of predictions
- **Precision**: Of flagged attacks, how many were actually attacks
- **Recall**: Of actual attacks, how many were detected
- **False Positive Rate**: Normal queries wrongly flagged
- **False Negative Rate**: Attacks that went undetected

---

## Generated Files

After running, the following CSV files are created:

- `normal_sql_log.csv` - 1000 normal SQL queries
- `malicious_sql_log.csv` - Malicious queries with role-swapping
- `normal_nquiplets.csv` - Training data (n-quiplets)
- `malicious_nquiplets.csv` - Testing data (n-quiplets)
- `user_profiles.csv` - 9 trained user profiles

---

## System Requirements

- Python 3.7+
- 2GB RAM
- 500MB disk space
- Modern web browser

---

## Total Execution Time

- **First run**: ~10 minutes (includes dependency installation)
- **Subsequent runs**: 5-8 minutes

---

## Troubleshooting

### Port already in use?
Edit the last line of `app.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

### Missing dependencies?
```bash
pip install -r requirements.txt --force-reinstall
```

### Blank dashboard?
- Refresh browser (Ctrl+R)
- Clear browser cache
- Check browser console (F12) for errors

---

## Architecture

The system uses:
- **Flask** - Web framework
- **pandas/NumPy** - Data processing
- **scikit-learn** - Machine learning
- **Chart.js** - Data visualization
- **Tailwind CSS** - Web styling

---

Enjoy! 🚀
