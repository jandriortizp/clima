const form = document.querySelector("#prediction-form");
const button = document.querySelector("#submit-button");
const errorMessage = document.querySelector("#form-error");
const resultPanel = document.querySelector("#result-panel");
const resultEmpty = document.querySelector("#result-empty");
const resultContent = document.querySelector("#result-content");

const monthNames = [
  "enero", "febrero", "marzo", "abril", "mayo", "junio",
  "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
];

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.hidden = false;
}

function hideError() {
  errorMessage.hidden = true;
  errorMessage.textContent = "";
}

function percentage(value) {
  return `${(value * 100).toFixed(1)}%`;
}

function displayResult(response) {
  const prediction = response.prediction;
  resultPanel.classList.remove("idle", "none", "light", "heavy");
  resultPanel.classList.add(prediction.level);
  resultEmpty.hidden = true;
  resultContent.hidden = false;

  document.querySelector("#result-date").textContent = `Fecha evaluada: ${response.fecha}`;
  document.querySelector("#result-label").textContent = prediction.label;
  document.querySelector("#result-message").textContent = prediction.message;
  document.querySelector("#result-month").textContent = monthNames[response.features.mes - 1];
  document.querySelector("#result-season").textContent = response.features.epoca;

  const probabilities = prediction.probabilities;
  const items = [
    ["none", probabilities.soleado],
    ["light", probabilities.parcialmente_nublado],
    ["heavy", probabilities.lluvioso],
  ];
  items.forEach(([id, value]) => {
    document.querySelector(`#prob-${id}`).textContent = percentage(value);
    document.querySelector(`#bar-${id}`).style.width = percentage(value);
  });
}

form?.addEventListener("submit", async (event) => {
  event.preventDefault();
  hideError();
  if (!form.checkValidity()) {
    form.reportValidity();
    return;
  }

  const payload = Object.fromEntries(new FormData(form).entries());
  button.disabled = true;
  const originalText = button.querySelector("span").textContent;
  button.querySelector("span").textContent = "Calculando...";
  try {
    const result = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const response = await result.json();
    if (!result.ok) {
      throw new Error(response.error || "No fue posible realizar la prediccion.");
    }
    displayResult(response);
  } catch (error) {
    showError(error.message);
  } finally {
    button.disabled = false;
    button.querySelector("span").textContent = originalText;
  }
});
