from circuits.multi_vote import create_vote_circuit_binary
from qiskit import transpile
from qiskit_aer import AerSimulator

votes = [2, 1, 1, 0]        # same votes you used via UI
num_candidates = 4
voter_index = 2             # the tamper_index you used in UI (zero-based)

qc, q = create_vote_circuit_binary(votes[voter_index], num_candidates, tamper=True)
print("=== Circuit (text) ===")
print(qc.draw(output='text'))

sim = AerSimulator()
tqc = transpile(qc, sim)
counts = sim.run(tqc, shots=512).result().get_counts()
print("\n=== Raw full_counts (tampered voter) ===")
print(counts)
