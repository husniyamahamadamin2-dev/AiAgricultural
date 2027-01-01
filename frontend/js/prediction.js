const predictionForm = document.querySelector("#prediction-form");

if (predictionForm) {
  predictionForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = document.querySelector("#prediction-message");
    const resultElement = document.querySelector("#prediction-result");
    const submitButton = predictionForm.querySelector('button[type="submit"]');
    const formData = new FormData(predictionForm);
    submitButton.disabled = true;
    resultElement.hidden = true;
    message.textContent = "Analyzing image…";

    try {
      const data = await window.apiRequest("/api/predictions", {
        method: "POST",
        body: formData,
      });
      const prediction = data.prediction;
      resultElement.replaceChildren();
      const heading = document.createElement("h2");
      heading.textContent = prediction.result;
      const confidence = document.createElement("p");
      confidence.textContent = `Confidence: ${(prediction.confidence * 100).toFixed(1)}%`;
      resultElement.append(heading, confidence);
      resultElement.hidden = false;
      message.textContent = "Prediction saved to your history.";
    } catch (error) {
      message.textContent = error.message;
    } finally {
      submitButton.disabled = false;
    }
  });
}
