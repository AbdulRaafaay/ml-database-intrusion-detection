import numpy as np
import pandas as pd
import os

class DetectionEngine:
    
    def __init__(self, profiles_file, training_data_file):
        """Initialize detection engine with profiles and role mappings"""
        print(f"Loading user profiles from {profiles_file}...")
        self.profiles = np.loadtxt(profiles_file, delimiter=",")
        print(f"Building Role-to-Profile Map from {training_data_file}...")
        self.role_to_profile_map = self._build_role_map(training_data_file)
        print("Role-to-Profile Map built successfully:")
        print(self.role_to_profile_map)
        print("Detection Engine is ready.")

    def _find_closest_profile(self, n_quiplet):
        """Find closest profile center to given n-quiplet"""
        distances = np.linalg.norm(self.profiles - n_quiplet, axis=1)
        closest_profile_index = np.argmin(distances)
        return closest_profile_index

    def _build_role_map(self, training_data_file):
        """Map each role to its closest profile center"""
        df = pd.read_csv(training_data_file)
        feature_columns = ['C', 'SR_Avg', 'SR_Std', 'SA_Avg', 'SA_Std', 
                           'PR_Avg', 'PR_Std', 'PA_Avg', 'PA_Std']
        role_map = {}
        for role_id in range(1, 10):
            role_data = df[df['role_id'] == role_id][feature_columns].values
            if len(role_data) > 0:
                role_centroid = np.mean(role_data, axis=0)
                representative_profile_index = self._find_closest_profile(role_centroid)
                role_map[role_id] = representative_profile_index
        return role_map

    def predict(self, n_quiplet_vector, user_role_id):
        """Predict if query is Normal or Malicious for given user"""
        closest_profile_index = self._find_closest_profile(n_quiplet_vector)
        if user_role_id not in self.role_to_profile_map:
            return "Malicious (Unknown Role)"
        correct_profile_index = self.role_to_profile_map[user_role_id]
        if closest_profile_index == correct_profile_index:
            return "Normal"
        else:
            return "Malicious (Role-Swapping Detected)"