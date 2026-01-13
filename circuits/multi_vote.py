# circuits/multi_vote.py
"""
multi_vote.py

Includes:
 - Single-bit (0/1) quantum voting
 - Multi-candidate quantum voting using binary encoding
 - Automatic external attack simulation
 - Tamper detection for both modes
"""

from typing import List, Tuple, Optional, Dict
from qiskit import QuantumCircuit, transpile
import math
import random

# ---------------------------------------------------
# CONFIG: Automatic attack probability
# ---------------------------------------------------
ATTACK_PROBABILITY = 0.25   # 25% chance any vote faces external interference


# ---------------------------------------------------
# Robust AerSimulator import
# ---------------------------------------------------
try:
    from qiskit_aer import AerSimulator
except:
    try:
        from qiskit.providers.aer import AerSimulator
    except:
        raise ImportError("Install qiskit-aer: pip install qiskit-aer")


# ===================================================
# 1) SINGLE-BIT VOTING
# ===================================================
def create_encode_entangle(vote: int) -> QuantumCircuit:
    qc = QuantumCircuit(2, 2)

    if vote == 1:
        qc.x(0)

    qc.h(0)
    qc.cx(0, 1)
    return qc


def invert_entangle(qc: QuantumCircuit) -> QuantumCircuit:
    qc.cx(0, 1)
    qc.h(0)
    return qc


def full_vote_with_measure(vote: int, tamper: bool = False) -> QuantumCircuit:
    qc = create_encode_entangle(vote)

    # External interference simulation
    if tamper:
        qc.x(0)

    invert_entangle(qc)
    qc.measure([0, 1], [0, 1])
    return qc


def simulate_voting(
    votes: List[int],
    tamper_index: Optional[int] = None,
    shots: int = 1024
) -> List[Tuple[int, dict]]:

    simulator = AerSimulator()
    results = []

    for vote in votes:
        # Automatic external attack (no manual index)
        tamper = random.random() < ATTACK_PROBABILITY

        qc = full_vote_with_measure(vote, tamper=tamper)
        tqc = transpile(qc, simulator)
        counts = simulator.run(tqc, shots=shots).result().get_counts()
        results.append((vote, counts))

    return results


def detect_tamper_for_results(results, expected_map=None, threshold=0.5):
    if expected_map is None:
        expected_map = {0: "00", 1: "01"}

    tamper_flag = False
    details = []

    for idx, (orig, counts) in enumerate(results):
        most_bits, most_count = max(counts.items(), key=lambda x: x[1])
        total = sum(counts.values())
        fraction = most_count / total if total else 0

        expected = expected_map.get(orig)
        tampered = (
            most_bits != expected or
            fraction < threshold
        )

        if tampered:
            tamper_flag = True

        details.append({
            "voter_index": idx + 1,
            "original_vote": orig,
            "most_frequent": most_bits,
            "fraction": round(fraction, 3),
            "counts": counts,
            "tampered": tampered
        })

    return tamper_flag, details


# ===================================================
# 2) MULTI-CANDIDATE VOTING (BINARY ENCODING)
# ===================================================
def int_to_bits(n: int, width: int) -> List[int]:
    return [(n >> i) & 1 for i in reversed(range(width))]


def bits_to_int(bitstr: str) -> int:
    return int(bitstr, 2)


def create_vote_circuit_binary(
    candidate_index: int,
    num_candidates: int,
    tamper: bool = False
) -> Tuple[QuantumCircuit, int]:

    q = max(1, math.ceil(math.log2(num_candidates)))
    total_qubits = 2 * q
    qc = QuantumCircuit(total_qubits, total_qubits)

    # Encode candidate (MSB-first)
    bits = int_to_bits(candidate_index, q)
    for i, b in enumerate(bits):
        if b == 1:
            qc.x(i)

    # Entangle vote + key qubits
    for i in range(q):
        qc.h(i)
        qc.cx(i, q + i)

    # External interference (automatic)
    if tamper:
        for i in range(q):
            qc.x(i)

    # Undo entanglement
    for i in range(q):
        qc.cx(i, q + i)
        qc.h(i)

    qc.measure(range(total_qubits), range(total_qubits))
    return qc, q


def simulate_voting_multi(
    votes: List[int],
    num_candidates: int,
    tamper_index=None,
    shots: int = 1024
):

    simulator = AerSimulator()
    results = []

    for cand in votes:
        # Automatic external attack
        tamper = random.random() < ATTACK_PROBABILITY

        qc, q = create_vote_circuit_binary(cand, num_candidates, tamper=tamper)
        tqc = transpile(qc, simulator)
        full_counts = simulator.run(tqc, shots=shots).result().get_counts()

        votes_counts: Dict[str, int] = {}
        keys_counts: Dict[str, int] = {}

        for bitstring, cnt in full_counts.items():
            vote_bits = bitstring[-q:][::-1]
            key_bits = bitstring[-2*q:-q][::-1] if 2*q <= len(bitstring) else ""

            votes_counts[vote_bits] = votes_counts.get(vote_bits, 0) + cnt
            keys_counts[key_bits] = keys_counts.get(key_bits, 0) + cnt

        results.append((cand, votes_counts, keys_counts, full_counts))

    return results


def detect_tamper_multi(results, threshold=0.5):
    tamper_flag = False
    details = []

    for idx, (orig_cand, votes_counts, keys_counts, _) in enumerate(results):

        most_bits, most_count = max(votes_counts.items(), key=lambda x: x[1])
        total = sum(votes_counts.values())
        fraction = most_count / total if total else 0

        measured_cand = bits_to_int(most_bits)

        most_key_bits = max(keys_counts.items(), key=lambda x: x[1])[0] if keys_counts else ""
        expected_key = "0" * len(most_key_bits) if most_key_bits else None

        tampered = (
            measured_cand != orig_cand or
            fraction < threshold or
            (expected_key is not None and most_key_bits != expected_key)
        )

        if tampered:
            tamper_flag = True

        details.append({
            "voter_index": idx + 1,
            "original_candidate": orig_cand,
            "most_vote_bits": most_bits,
            "measured_candidate": measured_cand,
            "fraction": round(fraction, 3),
            "votes_counts": votes_counts,
            "keys_counts": keys_counts,
            "tampered": tampered
        })

    return tamper_flag, details