# circuits/vote_circuit.py
import os
from qiskit import QuantumCircuit, transpile

# Aer backend (Qiskit 2.x)
try:
    from qiskit_aer import AerSimulator
except ImportError:
    raise ImportError("Install Aer: pip install qiskit-aer")

# Matplotlib (optional)
try:
    import matplotlib.pyplot as plt
    USE_MPL = True
except:
    USE_MPL = False

# Create results directory
RESULTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'results')
os.makedirs(RESULTS_DIR, exist_ok=True)


def create_vote_circuit(vote: int) -> QuantumCircuit:
    """
    Single-voter quantum circuit:
    qubit0 = vote qubit
    qubit1 = key qubit
    """
    qc = QuantumCircuit(2, 2)

    if vote == 1:
        qc.x(0)               # encode vote

    qc.h(0)                    # superposition
    qc.cx(0, 1)                # entangle vote+key

    qc.measure([0, 1], [0, 1])
    return qc


def run_and_save(vote: int, shots: int = 1024):

    qc = create_vote_circuit(vote)

    simulator = AerSimulator()

    t_qc = transpile(qc, simulator)
    job = simulator.run(t_qc, shots=shots)
    result = job.result()
    counts = result.get_counts()

    print(f"\n=== Vote = {vote} ===")
    print("Measurement counts:", counts)

    # Save circuit image
    try:
        if USE_MPL:
            fig = qc.draw(output="mpl")
            img_path = os.path.join(RESULTS_DIR, f"vote_{vote}_circuit.png")
            fig.savefig(img_path, dpi=200, bbox_inches='tight')
            print("Circuit image saved to:", img_path)
        else:
            txt_path = os.path.join(RESULTS_DIR, f"vote_{vote}_circuit.txt")
            with open(txt_path, "w") as f:
                f.write(qc.draw(output="text"))
            print("ASCII circuit saved to:", txt_path)
    except Exception as e:
        print("Error saving circuit:", e)

    return counts


if __name__ == "__main__":
    print("\nRunning single-vote circuits (vote=0 and vote=1)...\n")
    run_and_save(0)
    run_and_save(1)
    print("\nDone! Check the 'results' folder.\n")


