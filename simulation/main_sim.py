import numpy as np
import matplotlib.pyplot as plt
import sys
import os
import math 

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from src.engine import KubeQueueEngine

def simulate():
    T_MAX = 0.5
    MU_PER_POD = 10
    TIME_STEPS = 100
    
    engine = KubeQueueEngine(t_max=T_MAX)
    time = np.linspace(0, 100, TIME_STEPS)
    arrival_rate = 20 + 15 * np.sin(2 * np.pi * time / 50) 
    
    kube_pods = []
    hpa_pods = []
    kube_latency = []
    hpa_latency = []
    
    current_hpa_n = 5 
    
    for lambd in arrival_rate:
        n_kube = engine.predict_n(lambd, MU_PER_POD)
        kube_pods.append(n_kube)
        w_k = 1 / (n_kube * MU_PER_POD - lambd) if (n_kube * MU_PER_POD > lambd) else T_MAX*2
        kube_latency.append(w_k)
        target_hpa_n = math.ceil(lambd / (MU_PER_POD * 0.7)) 
        if current_hpa_n < target_hpa_n:
            current_hpa_n += 0.5 
        elif current_hpa_n > target_hpa_n:
            current_hpa_n -= 0.2 
            
        hpa_pods.append(int(current_hpa_n))
        w_h = 1 / (int(current_hpa_n) * MU_PER_POD - lambd) if (int(current_hpa_n) * MU_PER_POD > lambd) else T_MAX*2
        hpa_latency.append(w_h)

    plt.figure(figsize=(12, 8))
    plt.subplot(2, 1, 1)
    plt.plot(time, arrival_rate, 'k--', alpha=0.3, label=r'Arrival Rate ($\lambda$)')
    plt.step(time, kube_pods, 'b-', label='KubeQueue (Math-based)', where='post')
    plt.step(time, hpa_pods, 'r-', label='Standard HPA (Threshold-based)', where='post')
    plt.title('Replica Count: KubeQueue vs Standard HPA')
    plt.legend()
    
    plt.subplot(2, 1, 2)
    plt.plot(time, kube_latency, 'b-', label='KubeQueue Latency')
    plt.plot(time, hpa_latency, 'r-', label='HPA Latency')
    plt.axhline(y=T_MAX, color='black', linestyle=':', label=r'Max Latency Threshold ($T_{max}$)')
    plt.ylim(0, 1)
    plt.title('Latency (W): Proactive vs Reactive')
    plt.legend()
    
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    simulate()