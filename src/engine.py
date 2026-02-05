import math

class KubeQueueEngine:
    def __init__(self, t_max=0.5):
        self.t_max = t_max

    def predict_n(self, lambd, mu_per_pod):
        if lambd <= 0: return 1
        n = math.ceil((lambd * self.t_max + 1) / (mu_per_pod * self.t_max))
        return max(1, n)