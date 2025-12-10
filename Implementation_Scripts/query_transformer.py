import numpy as np
import re

class QueryTransformer:
    
    def __init__(self, schema=None):
        """Initialize transformer with schema (uses default if not provided)"""
        if schema:
            self.schema = schema
        else:
            self.schema = {
                'R1': {'id': 1, 'cols': {'A': 1, 'B': 2, 'C': 3, 'D': 4}},
                'R2': {'id': 2, 'cols': {'E': 5, 'F': 6, 'G': 7, 'H': 8}}
            }
        self.command_map = {'SELECT': 1, 'INSERT': 2, 'UPDATE': 3, 'DELETE': 4}

    def _parse_sql(self, sql_query):
        """Parse SQL query to extract command and components"""
        parsed = {
            'command': None, 'SA_cols': [], 'SR_tables': [], 'PA_cols': [], 'PR_tables': []
        }
        cmd_match = re.search(r'^(\w+)', sql_query)
        if not cmd_match:
            return parsed
        parsed['command'] = cmd_match.group(1).upper()
        
        if parsed['command'] == 'SELECT':
            sa_match = re.search(r'SELECT (.*?) FROM', sql_query, re.IGNORECASE)
            if sa_match:
                parsed['SA_cols'] = [col.strip() for col in sa_match.group(1).split(', ')]
            sr_match = re.search(r'FROM (.*?) (?:WHERE|$)', sql_query, re.IGNORECASE)
            if sr_match:
                parsed['SR_tables'] = [tbl.strip() for tbl in sr_match.group(1).split(', ')]
            pa_match = re.search(r'WHERE (.*)', sql_query, re.IGNORECASE)
            if pa_match:
                cols_in_where = re.findall(r'(\w+\.\w+)', pa_match.group(1))
                parsed['PA_cols'] = cols_in_where
                parsed['PR_tables'] = list(set([col.split('.')[0] for col in cols_in_where]))

        elif parsed['command'] == 'UPDATE':
            sr_match = re.search(r'UPDATE (.*?) SET', sql_query, re.IGNORECASE)
            if sr_match:
                parsed['SR_tables'] = [sr_match.group(1).strip()]
            sa_match = re.search(r'SET (.*?) WHERE', sql_query, re.IGNORECASE)
            if sa_match:
                cols_in_set = re.findall(r'(\w+)\s*=', sa_match.group(1))
                if parsed['SR_tables']:
                    tbl = parsed['SR_tables'][0]
                    parsed['SA_cols'] = [f"{tbl}.{col.strip()}" for col in cols_in_set]
            pa_match = re.search(r'WHERE (.*)', sql_query, re.IGNORECASE)
            if pa_match:
                cols_in_where = re.findall(r'(\w+\.\w+)', pa_match.group(1))
                parsed['PA_cols'] = cols_in_where
                parsed['PR_tables'] = list(set([col.split('.')[0] for col in cols_in_where]))

        elif parsed['command'] == 'INSERT':
            sr_match = re.search(r'INSERT INTO (.*?) \(', sql_query, re.IGNORECASE)
            if sr_match:
                tbl = sr_match.group(1).strip()
                parsed['SR_tables'] = [tbl]
                sa_match = re.search(r'\((.*?)\) VALUES', sql_query, re.IGNORECASE)
                if sa_match:
                    cols_in_insert = [col.strip() for col in sa_match.group(1).split(', ')]
                    parsed['SA_cols'] = [f"{tbl}.{col}" for col in cols_in_insert]

        elif parsed['command'] == 'DELETE':
            sr_match = re.search(r'DELETE FROM (.*?) (?:WHERE|$)', sql_query, re.IGNORECASE)
            if sr_match:
                parsed['SR_tables'] = [sr_match.group(1).strip()]
            pa_match = re.search(r'WHERE (.*)', sql_query, re.IGNORECASE)
            if pa_match:
                cols_in_where = re.findall(r'(\w+\.\w+)', pa_match.group(1))
                parsed['PA_cols'] = cols_in_where
                parsed['PR_tables'] = list(set([col.split('.')[0] for col in cols_in_where]))

        return parsed

    def _get_vector_stats(self, items):
        """Calculate mean and standard deviation for list of IDs"""
        if not items or len(items) == 0:
            return (0.0, 0.0)
        vector = np.array(items)
        mean_val = np.mean(vector)
        std_val = np.std(vector, ddof=1) if len(vector) > 1 else 0.0
        return (mean_val, std_val)

    def transform_to_n_quiplet(self, sql_query):
        """Convert SQL query to 9-value n-quiplet vector"""
        parsed_sql = self._parse_sql(sql_query)
        C = self.command_map.get(parsed_sql['command'], 0)
        SR_ids = [self.schema[tbl]['id'] for tbl in parsed_sql['SR_tables'] if tbl in self.schema]
        SA_ids = []
        for col_name in parsed_sql['SA_cols']:
            if '.' in col_name:
                tbl, col = col_name.split('.')
                if tbl in self.schema and col in self.schema[tbl]['cols']:
                    SA_ids.append(self.schema[tbl]['cols'][col])
        PR_ids = [self.schema[tbl]['id'] for tbl in parsed_sql['PR_tables'] if tbl in self.schema]
        PA_ids = []
        for col_name in parsed_sql['PA_cols']:
            if '.' in col_name:
                tbl, col = col_name.split('.')
                if tbl in self.schema and col in self.schema[tbl]['cols']:
                    PA_ids.append(self.schema[tbl]['cols'][col])
        SR_Avg, SR_Std = self._get_vector_stats(SR_ids)
        SA_Avg, SA_Std = self._get_vector_stats(SA_ids)
        PR_Avg, PR_Std = self._get_vector_stats(PR_ids)
        PA_Avg, PA_Std = self._get_vector_stats(PA_ids)
        n_quiplet_vector = [
            float(C),
            round(SR_Avg, 3), round(SR_Std, 3),
            round(SA_Avg, 3), round(SA_Std, 3),
            round(PR_Avg, 3), round(PR_Std, 3),
            round(PA_Avg, 3), round(PA_Std, 3)
        ]
        return n_quiplet_vector

if __name__ == "__main__":
    print("--- Running Phase 1 Unit Test ---")
    transformer = QueryTransformer()
    test_query = "SELECT R1.A, R1.C, R2.F, R2.H FROM R1, R2 WHERE R1.B = R2.F"
    expected_vector = [
        1.0,    # Command (SELECT)
        1.5, 0.707,  # SR (Avg, Std)
        4.5, 3.109,  # SA (Avg, Std)
        1.5, 0.707,  # PR (Avg, Std)
        4.0, 2.828   # PA (Avg, Std)
    ]
    
    calculated_vector = transformer.transform_to_n_quiplet(test_query)
    
    print(f"Test Query: {test_query}")
    print(f"Expected Vector:   {expected_vector}")
    print(f"Calculated Vector: {calculated_vector}")
    
    if np.allclose(calculated_vector, expected_vector):
        print("SUCCESS: Unit test passed!\n")
    else:
        print("FAILED: Output does not match the paper's Table 3.\n")