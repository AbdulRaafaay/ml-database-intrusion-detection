import numpy as np
import csv

class DataGenerator:
    
    def __init__(self):
        """Initialize schema and role configurations"""
        self.schema = self._build_schema()
        self.role_configs = self._get_role_configs()

    def _build_schema(self):
        """Build 20-table, 10-column database schema"""
        schema = {}
        col_id_counter = 1
        for i in range(1, 21):
            table_name = f'T{i}'
            table_id = i
            cols = {}
            for j in range(1, 11):
                col_name = f'C{j}'
                cols[col_name] = col_id_counter
                col_id_counter += 1
            schema[table_name] = {'id': table_id, 'cols': cols}
        return schema

    def _get_zipf_probabilities(self, n, s):
        """Generate Zipf distribution with parameter s"""
        if s == 0:
            return np.full(n, 1/n)
        weights = 1.0 / (np.arange(1, n + 1)**s)
        probabilities = weights / np.sum(weights)
        return probabilities

    def _get_role_configs(self):
        """Define 9 user roles with access patterns"""
        read_only = {'cmds': ['SELECT'], 'probs': [1.0]}
        read_write = {
            'cmds': ['SELECT', 'INSERT', 'UPDATE', 'DELETE'],
            'probs': [0.1, 0.1, 0.7, 0.1]
        }

        return {
            1: {'tbl_range': range(1, 6), 'col_s': 1.5, 'tbl_s': 1.5, **read_only},
            2: {'tbl_range': range(6, 11), 'col_s': 1.5, 'tbl_s': 1.5, **read_only},
            3: {'tbl_range': range(11, 16), 'col_s': 1.5, 'tbl_s': 1.5, **read_only},
            4: {'tbl_range': range(16, 21), 'col_s': 1.5, 'tbl_s': 1.5, **read_only},
            5: {'tbl_range': range(1, 11), 'col_s': 1.5, 'tbl_s': 1.5, **read_only},
            6: {'tbl_range': range(11, 21), 'col_s': 1.5, 'tbl_s': 1.5, **read_only},
            7: {'tbl_range': range(1, 21), 'col_s': 1.5, 'tbl_s': 1.5, **read_write},
            8: {'tbl_range': range(1, 21), 'col_s': 1.5, 'tbl_s': 1.5, **read_write},
            9: {'tbl_range': range(1, 21), 'col_s': 0, 'tbl_s': 0, **read_write},
        }

    def _generate_query(self, role_id):
        """Generate random SQL query for given role"""
        config = self.role_configs[role_id]
        command = np.random.choice(config['cmds'], p=config['probs'])
        table_ids = list(config['tbl_range'])
        table_names = [f'T{i}' for i in table_ids]
        tbl_probs = self._get_zipf_probabilities(len(table_ids), config['tbl_s'])
        table_name = np.random.choice(table_names, p=tbl_probs)
        col_names = list(self.schema[table_name]['cols'].keys())
        col_probs = self._get_zipf_probabilities(len(col_names), config['col_s'])
        num_cols = np.random.randint(1, 4)
        chosen_cols = np.random.choice(col_names, num_cols, p=col_probs, replace=False)
        if command == 'SELECT':
            cols_str = ", ".join([f"{table_name}.{c}" for c in chosen_cols])
            where_col = chosen_cols[0]
            return f"SELECT {cols_str} FROM {table_name} WHERE {table_name}.{where_col} = 1"
        
        elif command == 'UPDATE':
            set_col = chosen_cols[0]
            where_col = chosen_cols[1] if len(chosen_cols) > 1 else set_col
            return f"UPDATE {table_name} SET {set_col} = 1 WHERE {table_name}.{where_col} = 1"
            
        elif command == 'INSERT':
            cols_str = ", ".join(chosen_cols)
            vals_str = ", ".join(["1"] * len(chosen_cols))
            return f"INSERT INTO {table_name} ({cols_str}) VALUES ({vals_str})"
            
        elif command == 'DELETE':
            where_col = chosen_cols[0]
            return f"DELETE FROM {table_name} WHERE {table_name}.{where_col} = 1"

    def generate_normal_log(self, filename, num_queries):
        """Generate normal SQL query logs"""
        role_probs = self._get_zipf_probabilities(9, 1.0)
        
        with open(filename, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['role_id', 'sql_query'])
            
            for _ in range(num_queries):
                role_id = np.random.choice(list(range(1, 10)), p=role_probs)
                query = self._generate_query(role_id)
                writer.writerow([role_id, query])
        print(f"Successfully generated {num_queries} normal queries to {filename}")

    def generate_malicious_log(self, normal_log_file, malicious_log_file):
        """Generate malicious logs using role-swapping anomaly"""
        with open(normal_log_file, 'r') as f_in, open(malicious_log_file, 'w', newline='') as f_out:
            reader = csv.reader(f_in)
            writer = csv.writer(f_out)
            next(reader)
            writer.writerow(['user_role_id', 'sql_query', 'true_query_role'])
            
            for row in reader:
                true_role_id = int(row[0])
                sql_query = row[1]
                possible_roles = [r for r in range(1, 10) if r != true_role_id]
                malicious_role_id = np.random.choice(possible_roles)
                writer.writerow([malicious_role_id, sql_query, true_role_id])
        
        print(f"Successfully generated malicious queries to {malicious_log_file}")