import numpy as np

class DifferentialPrivacy:
    def __init__(self, epsilon=1.0, delta=1e-5):
        self.epsilon = epsilon
        self.delta = delta
        
    def add_noise(self, weights, sensitivity=1.0):
        """Add Gaussian noise for differential privacy"""
        sigma = np.sqrt(2 * np.log(1.25 / self.delta)) * sensitivity / self.epsilon
        noisy_weights = []
        
        for w in weights:
            noise = np.random.normal(0, sigma, w.shape)
            noisy_weights.append(w + noise)
        
        return noisy_weights
    
    def clip_gradients(self, weights, clip_norm=1.0):
        """Clip weights to bound sensitivity"""
        clipped = []
        for w in weights:
            norm = np.linalg.norm(w)
            if norm > clip_norm:
                clipped.append(w * clip_norm / norm)
            else:
                clipped.append(w)
        return clipped

class SecureAggregation:
    @staticmethod
    def mask_weights(weights, mask_seed):
        """Simple masking for secure aggregation"""
        np.random.seed(mask_seed)
        masked = []
        for w in weights:
            mask = np.random.randn(*w.shape) * 0.01
            masked.append(w + mask)
        return masked
    
    @staticmethod
    def unmask_weights(weights, mask_seed):
        """Remove mask after aggregation"""
        np.random.seed(mask_seed)
        unmasked = []
        for w in weights:
            mask = np.random.randn(*w.shape) * 0.01
            unmasked.append(w - mask)
        return unmasked
