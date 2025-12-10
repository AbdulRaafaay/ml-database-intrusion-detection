import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from collections import deque
import joblib

class TSASM_Trainer:
    
    def __init__(self, k, max_iter=100, tabu_size=10, neighbor_size=10, noise_level=0.1):
        """Initialize TSASM with clustering and Tabu Search parameters"""
        self.k = k
        self.max_iter = max_iter
        self.tabu_size = tabu_size
        self.neighbor_size = neighbor_size
        self.noise_level = noise_level
        self.tabu_list = deque(maxlen=self.tabu_size)
        self.best_centers_ = None
        self.best_score_ = np.inf

    def _calculate_inertia(self, X, centers):
        """Calculate sum of squared distances (inertia) to minimize"""
        inertia = 0
        for point in X:
            distances = np.linalg.norm(point - centers, axis=1)
            inertia += np.min(distances)**2
        return inertia

    def _get_neighbors(self, centers):
        """Generate neighbor solutions by adding noise to cluster centers"""
        neighbors = []
        for _ in range(self.neighbor_size):
            new_centers = centers.copy()
            idx_to_jiggle = np.random.randint(self.k)
            noise = (np.random.rand(centers.shape[1]) - 0.5) * 2 * self.noise_level
            new_centers[idx_to_jiggle] = new_centers[idx_to_jiggle] + noise
            neighbors.append(new_centers)
        return neighbors

    def _solution_to_hashable(self, centers):
        """Convert center array to hashable tuple for Tabu list"""
        return tuple(map(tuple, centers))

    def fit(self, X):
        """Train TSASM with K-Means initialization and Tabu Search optimization"""
        print(f"Running initial K-Means (k={self.k})...")
        kmeans = KMeans(n_clusters=self.k, n_init=10, max_iter=300)
        kmeans.fit(X)
        current_centers = kmeans.cluster_centers_
        self.best_centers_ = current_centers
        self.best_score_ = self._calculate_inertia(X, self.best_centers_)
        self.tabu_list.append(self._solution_to_hashable(current_centers))
        print(f"Initial K-Means Inertia: {self.best_score_}")
        print("Starting Tabu Search to optimize centers...")

        for i in range(self.max_iter):
            neighbors = self._get_neighbors(current_centers)
            best_neighbor = None
            best_neighbor_score = np.inf
            for neighbor in neighbors:
                neighbor_hash = self._solution_to_hashable(neighbor)
                if neighbor_hash in self.tabu_list:
                    continue
                neighbor_score = self._calculate_inertia(X, neighbor)
                if neighbor_score < best_neighbor_score:
                    best_neighbor = neighbor
                    best_neighbor_score = neighbor_score
            if best_neighbor is None:
                continue
            current_centers = best_neighbor
            current_score = best_neighbor_score
            self.tabu_list.append(self._solution_to_hashable(current_centers))
            if current_score < self.best_score_:
                self.best_score_ = current_score
                self.best_centers_ = current_centers
                print(f"  Iter {i+1}/{self.max_iter}: New Best Score Found! {self.best_score_}")
        print(f"Tabu Search complete. Final optimized score: {self.best_score_}")
        
    def save_profiles(self, filename="user_profiles.csv"):
        """Save optimized cluster centers as user profiles"""
        np.savetxt(filename, self.best_centers_, delimiter=",")
        print(f"\nSuccessfully saved 9 user profiles to {filename}")