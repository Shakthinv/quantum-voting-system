# debug_detect.py — safe read-only inspector
from circuits.multi_vote import simulate_voting_multi, detect_tamper_multi
import math

# use the same votes you use on the UI (example)
votes = [2, 1, 1, 0]     # change if you want other test
num_candidates = 4
shots = 512

print("=== NORMAL run (no tamper) ===")
normal = simulate_voting_multi(votes, num_candidates=num_candidates, tamper_index=None, shots=shots)
flag_normal, details_normal = detect_tamper_multi(normal, threshold=0.5)
print("Tamper flag (normal):", flag_normal)
for d in details_normal:
    print("---")
    print("voter_index:", d['voter_index'])
    print(" original:", d['original_candidate'])
    print(" most_vote_bits:", repr(d['most_vote_bits']))
    print(" measured_candidate:", d['measured_candidate'])
    print(" fraction:", d['fraction'])
    print(" votes_counts:", d['votes_counts'])
    print(" keys_counts:", d.get('keys_counts'))
    print(" tampered_flag:", d['tampered'])

print("\n=== TAMPER run (tamper_index=2) ===")
tampered = simulate_voting_multi(votes, num_candidates=num_candidates, tamper_index=2, shots=shots)
flag_t, details_t = detect_tamper_multi(tampered, threshold=0.5)
print("Tamper flag (tampered):", flag_t)
for d in details_t:
    print("---")
    print("voter_index:", d['voter_index'])
    print(" original:", d['original_candidate'])
    print(" most_vote_bits:", repr(d['most_vote_bits']))
    print(" measured_candidate:", d['measured_candidate'])
    print(" fraction:", d['fraction'])
    print(" votes_counts:", d['votes_counts'])
    print(" keys_counts:", d.get('keys_counts'))
    print(" tampered_flag:", d['tampered'])
