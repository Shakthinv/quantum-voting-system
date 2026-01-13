// web/static/script.js
document.addEventListener('DOMContentLoaded', () => {

  const submitBtn = document.getElementById('submitBtn');
  const resultDiv = document.getElementById('result');

  submitBtn.addEventListener('click', async () => {

    const selected = document.querySelector('input[name="candidate"]:checked');
    if (!selected) {
      alert("Please select a candidate");
      return;
    }

    const vote = Number(selected.value);
    const num_candidates = Number(
      document.getElementById('numCandidates').value
    );

    try {
      const resp = await fetch('/submit_vote', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          vote: vote,
          num_candidates: num_candidates
        })
      });

      const data = await resp.json();

      if (!resp.ok) {
        resultDiv.innerHTML =
          `<div class="status error">${data.error}</div>`;
        return;
      }

      resultDiv.innerHTML = `
        <div class="status ok">
          ✅ Vote submitted successfully.<br>
          You may now logout or wait for voting to end.
        </div>
      `;

      // disable voting after submission
      submitBtn.disabled = true;

    } catch (err) {
      console.error(err);
      resultDiv.innerHTML =
        `<div class="status error">Network error</div>`;
    }
  });

});