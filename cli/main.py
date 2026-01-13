# cli/main.py
import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from circuits.multi_vote import (
    simulate_voting_multi, detect_tamper_multi,
    simulate_voting, detect_tamper_for_results
)

def read_int(prompt, minv=None, maxv=None):
    while True:
        try:
            v = int(input(prompt).strip())
            if minv is not None and v < minv:
                print(f"Enter >= {minv}")
                continue
            if maxv is not None and v > maxv:
                print(f"Enter <= {maxv}")
                continue
            return v
        except Exception:
            print("Invalid input. Enter an integer.")

def main():
    print("=== Quantum Voting CLI (multi-candidate support) ===")
    mode_choice = input("Single-bit mode (y) or Multi-candidate mode (n)? [y/n]: ").strip().lower()
    if mode_choice == 'y':
        # Single-bit flow (0/1)
        n = read_int("Enter number of voters: ", minv=1, maxv=20)
        votes = []
        for i in range(n):
            v = read_int(f"Voter {i+1} vote (0 or 1): ", minv=0, maxv=1)
            votes.append(v)
        print("\n--- Running NORMAL simulation ---")
        normal_results = simulate_voting(votes, tamper_index=None, shots=1024)
        tamper_flag, details = detect_tamper_for_results(normal_results, threshold=0.5)
        for d in details:
            status = "TAMPERED" if d['tampered'] else "OK"
            print(f"Voter {d['voter_index']}: original={d['original_vote']}, measured={d['most_frequent']} ({d['fraction']*100:.1f}%), {status}")
        print("Overall tamper detected?:", tamper_flag)
        print("Tally (YES votes):", sum(votes))

        if input("Run tampered demo? (y/n): ").strip().lower() == 'y':
            tam_idx = read_int("Tamper which voter index (0-based): ", minv=0, maxv=n-1)
            tampered_results = simulate_voting(votes, tamper_index=tam_idx, shots=1024)
            flag2, details2 = detect_tamper_for_results(tampered_results, threshold=0.5)
            for d in details2:
                status = "TAMPERED" if d['tampered'] else "OK"
                print(f"Voter {d['voter_index']}: original={d['original_vote']}, measured={d['most_frequent']} ({d['fraction']*100:.1f}%), {status}")
            print("Overall tamper detected?:", flag2)

    else:
        # Multi-candidate flow
        num_candidates = read_int("Enter number of candidates (2-8): ", minv=2, maxv=8)
        n = read_int("Enter number of voters: ", minv=1, maxv=20)
        votes = []
        print(f"Enter each voter's chosen candidate index (0 .. {num_candidates-1})")
        for i in range(n):
            v = read_int(f"Voter {i+1} candidate index: ", minv=0, maxv=num_candidates-1)
            votes.append(v)

        print("\n--- Running NORMAL simulation (multi-candidate) ---")
        results_multi = simulate_voting_multi(votes, num_candidates=num_candidates, tamper_index=None, shots=512)
        tamper_flag, details = detect_tamper_multi(results_multi, threshold=0.5)
        # print results
        tally = {}
        for d in details:
            mc = d['measured_candidate']
            tally[mc] = tally.get(mc, 0) + 1
            status = "TAMPERED" if d['tampered'] else "OK"
            print(f"Voter {d['voter_index']}: original={d['original_candidate']}, measured={mc} (bits={d['most_vote_bits']}, {d['fraction']*100:.1f}%), {status}")
        print("Measured tally (candidate -> votes):", tally)
        print("Overall tamper detected?:", tamper_flag)

        if input("Run tampered demo? (y/n): ").strip().lower() == 'y':
            tam_idx = read_int("Tamper which voter index (0-based): ", minv=0, maxv=n-1)
            results_t = simulate_voting_multi(votes, num_candidates=num_candidates, tamper_index=tam_idx, shots=512)
            flag2, details2 = detect_tamper_multi(results_t, threshold=0.5)
            tally2 = {}
            for d in details2:
                mc = d['measured_candidate']
                tally2[mc] = tally2.get(mc, 0) + 1
                status = "TAMPERED" if d['tampered'] else "OK"
                print(f"Voter {d['voter_index']}: original={d['original_candidate']}, measured={mc} (bits={d['most_vote_bits']}, {d['fraction']*100:.1f}%), {status}")
            print("Measured tally (candidate -> votes):", tally2)
            print("Overall tamper detected?:", flag2)


if __name__ == "__main__":
    main()
