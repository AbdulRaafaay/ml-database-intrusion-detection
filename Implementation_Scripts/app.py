from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import threading
import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime
import json

from data_generator import DataGenerator
from query_transformer import QueryTransformer
from tsasm_trainer import TSASM_Trainer
from detection_engine import DetectionEngine

app = Flask(__name__)
CORS(app)

state = {
    'current_phase': 0,
    'phase_status': 'idle',
    'phases': [
        {'name': 'Phase 1&2: Query Tranformer & Data Generation', 'status': 'pending'},
        {'name': 'Phase 3: Model Training', 'status': 'pending'},
        {'name': 'Phase 4: Full Evaluation', 'status': 'pending'},
    ],
    'logs': [],
    'results': {},
    'error': None,
}

def log_message(message, phase=None):
    """Add a message to the logs"""
    timestamp = datetime.now().strftime("%H:%M:%S")
    log_entry = f"[{timestamp}] {message}"
    state['logs'].append(log_entry)
    print(log_entry)

def run_all_phases():
    """Execute all phases sequentially"""
    try:
        state['phase_status'] = 'running'
        state['error'] = None
        
        # Phase 2: Data Generation
        log_message("Starting Phase 1&2: Query Transformer & Data Generation")
        state['phases'][0]['status'] = 'running'
        
        run_phase2()
        state['phases'][0]['status'] = 'completed'
        log_message("Phase 1&2 Complete!")
        
        # Phase 3: Model Training
        log_message("Starting Phase 3: Model Training")
        state['phases'][1]['status'] = 'running'
        
        run_phase3()
        state['phases'][1]['status'] = 'completed'
        log_message("Phase 3 Complete!")
        
        # Phase 4: Full Evaluation
        log_message("Starting Phase 4: Full Evaluation")
        state['phases'][2]['status'] = 'running'
        
        run_phase5()
        state['phases'][2]['status'] = 'completed'
        log_message("Phase 4 Complete!")
        
        state['phase_status'] = 'completed'
        log_message("All phases completed successfully!")
        
    except Exception as e:
        state['phase_status'] = 'error'
        state['error'] = str(e)
        log_message(f"Error: {str(e)}")
        for phase in state['phases']:
            if phase['status'] == 'running':
                phase['status'] = 'failed'

def run_phase2():
    """Phase 1&2: Data Generation"""
    log_message("Initializing DataGenerator...")
    generator = DataGenerator()
    
    log_message("Initializing QueryTransformer...")
    transformer = QueryTransformer(schema=generator.schema)
    
    normal_sql_log = "normal_sql_log.csv"
    malicious_sql_log = "malicious_sql_log.csv"
    normal_nquiplet_data = "normal_nquiplets.csv"
    malicious_nquiplet_data = "malicious_nquiplets.csv"
    
    log_message(f"Generating {normal_sql_log} (1000 queries)...")
    generator.generate_normal_log(normal_sql_log, num_queries=1000)
    
    log_message(f"Generating {malicious_sql_log}...")
    generator.generate_malicious_log(normal_sql_log, malicious_sql_log)
    
    log_message(f"Transforming normal queries to n-quiplets...")
    transform_log(normal_sql_log, normal_nquiplet_data, transformer)
    
    log_message(f"Transforming malicious queries to n-quiplets...")
    transform_log(malicious_sql_log, malicious_nquiplet_data, transformer)

def transform_log(log_file_in, nquiplet_file_out, transformer):
    """Transform SQL logs to n-quiplets"""
    df = pd.read_csv(log_file_in)
    n_quiplets = []
    
    for index, row in df.iterrows():
        sql_query = row['sql_query']
        n_quiplet_vector = transformer.transform_to_n_quiplet(sql_query)
        
        if 'user_role_id' in df.columns:
            n_quiplets.append([
                row['user_role_id'],
                row['true_query_role'],
                *n_quiplet_vector
            ])
        else:
            n_quiplets.append([
                row['role_id'],
                *n_quiplet_vector
            ])
    
    if 'user_role_id' in df.columns:
        columns = ['user_role_id', 'true_query_role', 'C', 'SR_Avg', 'SR_Std', 
                   'SA_Avg', 'SA_Std', 'PR_Avg', 'PR_Std', 'PA_Avg', 'PA_Std']
    else:
        columns = ['role_id', 'C', 'SR_Avg', 'SR_Std', 'SA_Avg', 'SA_Std', 
                   'PR_Avg', 'PR_Std', 'PA_Avg', 'PA_Std']
    
    nquiplet_df = pd.DataFrame(n_quiplets, columns=columns)
    nquiplet_df.to_csv(nquiplet_file_out, index=False)

def run_phase3():
    """Phase 3: Model Training"""
    training_data_file = "normal_nquiplets.csv"
    output_profiles_file = "user_profiles.csv"
    
    if not os.path.exists(training_data_file):
        raise FileNotFoundError(f"Training file not found: {training_data_file}")
    
    log_message(f"Loading training data from {training_data_file}...")
    df = pd.read_csv(training_data_file)
    
    feature_columns = ['C', 'SR_Avg', 'SR_Std', 'SA_Avg', 'SA_Std', 
                       'PR_Avg', 'PR_Std', 'PA_Avg', 'PA_Std']
    X_train = df[feature_columns].values
    
    log_message(f"Loaded {len(X_train)} training queries")
    log_message("Initializing TSASM Trainer with k=9...")
    trainer = TSASM_Trainer(k=9, max_iter=100, tabu_size=10)
    
    log_message("Running K-Means + Tabu Search optimization...")
    trainer.fit(X_train)
    
    log_message(f"Saving profiles to {output_profiles_file}...")
    trainer.save_profiles(output_profiles_file)

def run_phase5():
    """Phase 5: Full Evaluation"""
    log_message("Initializing DetectionEngine for evaluation...")
    schema = DataGenerator().schema
    transformer = QueryTransformer(schema=schema)
    engine = DetectionEngine(
        profiles_file="user_profiles.csv",
        training_data_file="normal_nquiplets.csv"
    )
    
    # Evaluate Normal Queries
    log_message("Evaluating normal queries (checking for False Positives)...")
    df_normal = pd.read_csv("normal_nquiplets.csv")
    feature_columns = ['C', 'SR_Avg', 'SR_Std', 'SA_Avg', 'SA_Std', 
                       'PR_Avg', 'PR_Std', 'PA_Avg', 'PA_Std']
    
    normal_queries = df_normal[feature_columns].values
    normal_roles = df_normal['role_id'].values
    
    fp_count = 0
    true_negatives = 0
    
    for i in range(len(normal_queries)):
        n_quiplet = normal_queries[i]
        role_id = normal_roles[i]
        result = engine.predict(n_quiplet, role_id)
        
        if result.startswith("Malicious"):
            fp_count += 1
        else:
            true_negatives += 1
    
    total_normal = len(normal_queries)
    fp_rate = (fp_count / total_normal) * 100 if total_normal > 0 else 0
    
    log_message(f"False Positives: {fp_count} / {total_normal} ({fp_rate:.2f}%)")
    
    # Evaluate Malicious Queries
    log_message("Evaluating malicious queries (checking for False Negatives)...")
    df_malicious = pd.read_csv("malicious_nquiplets.csv")
    
    malicious_queries = df_malicious[feature_columns].values
    malicious_user_roles = df_malicious['user_role_id'].values
    
    fn_count = 0
    true_positives = 0
    
    for i in range(len(malicious_queries)):
        n_quiplet = malicious_queries[i]
        user_role_id = malicious_user_roles[i]
        result = engine.predict(n_quiplet, user_role_id)
        
        if result == "Normal":
            fn_count += 1
        else:
            true_positives += 1
    
    total_malicious = len(malicious_queries)
    fn_rate = (fn_count / total_malicious) * 100 if total_malicious > 0 else 0
    
    log_message(f"False Negatives: {fn_count} / {total_malicious} ({fn_rate:.2f}%)")
    
    # Calculate metrics
    total_queries = total_normal + total_malicious
    total_correct = true_positives + true_negatives
    accuracy = (total_correct / total_queries) * 100 if total_queries > 0 else 0
    precision = (true_positives / (true_positives + fp_count)) * 100 if (true_positives + fp_count) > 0 else 0
    recall = (true_positives / total_malicious) * 100 if total_malicious > 0 else 0
    
    log_message(f"Accuracy: {accuracy:.2f}%")
    log_message(f"Precision: {precision:.2f}%")
    log_message(f"Recall: {recall:.2f}%")
    
    evaluation_results = {
        'total_normal': int(total_normal),
        'total_malicious': int(total_malicious),
        'true_positives': int(true_positives),
        'true_negatives': int(true_negatives),
        'false_positives': int(fp_count),
        'false_negatives': int(fn_count),
        'accuracy': round(accuracy, 2),
        'precision': round(precision, 2),
        'recall': round(recall, 2),
        'fp_rate': round(fp_rate, 2),
        'fn_rate': round(fn_rate, 2),
    }
    
    state['results']['evaluation'] = evaluation_results

@app.route('/')
def index():
    with open('dashboard.html', 'r') as f:
        return f.read()

@app.route('/api/status')
def get_status():
    return jsonify(state)

@app.route('/api/start', methods=['POST'])
def start_execution():
    """Start executing all phases"""
    if state['phase_status'] == 'running':
        return jsonify({'error': 'Phases already running'}), 400
    
    # Reset state
    state['logs'] = []
    state['results'] = {}
    state['error'] = None
    for phase in state['phases']:
        phase['status'] = 'pending'
    
    # Run phases in a separate thread
    thread = threading.Thread(target=run_all_phases)
    thread.daemon = True
    thread.start()
    
    return jsonify({'status': 'started'})

@app.route('/api/detect', methods=['POST'])
def detect_query():
    """Detect if a submitted query is normal or malicious"""
    try:
        data = request.json
        query = data.get('query', '').strip()
        user_role_id = int(data.get('role_id', 1))
        
        if not query:
            return jsonify({'error': 'Query cannot be empty'}), 400
        
        if user_role_id < 1 or user_role_id > 9:
            return jsonify({'error': 'Role ID must be between 1 and 9'}), 400
        
        if not os.path.exists('user_profiles.csv'):
            return jsonify({'error': 'Model not trained. Please run Phase 3 first.'}), 400
        
        schema = DataGenerator().schema
        transformer = QueryTransformer(schema=schema)
        engine = DetectionEngine(
            profiles_file="user_profiles.csv",
            training_data_file="normal_nquiplets.csv"
        )
        
        n_quiplet_vector = transformer.transform_to_n_quiplet(query)
        result = engine.predict(n_quiplet_vector, user_role_id)
        is_malicious = result.startswith("Malicious")
        
        return jsonify({
            'query': query,
            'role_id': user_role_id,
            'result': result,
            'is_malicious': is_malicious,
            'n_quiplet': n_quiplet_vector
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reset', methods=['POST'])
def reset():
    """Reset all state"""
    state['phase_status'] = 'idle'
    state['current_phase'] = 0
    state['logs'] = []
    state['results'] = {}
    state['error'] = None
    for phase in state['phases']:
        phase['status'] = 'pending'
    
    return jsonify({'status': 'reset'})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
