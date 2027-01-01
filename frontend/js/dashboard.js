function appendCell(row, value) {
  const cell = document.createElement("td");
  cell.textContent = value;
  row.append(cell);
}

function renderPredictions(container, predictions) {
  if (!predictions.length) {
    container.textContent = "No predictions yet. Start with a clear leaf image.";
    return;
  }

  const table = document.createElement("table");
  const head = document.createElement("thead");
  const headingRow = document.createElement("tr");
  for (const label of ["Date", "Image", "Result", "Confidence"]) {
    const heading = document.createElement("th");
    heading.scope = "col";
    heading.textContent = label;
    headingRow.append(heading);
  }
  head.append(headingRow);
  table.append(head);

  const body = document.createElement("tbody");
  for (const prediction of predictions) {
    const row = document.createElement("tr");
    appendCell(row, new Date(prediction.created_at).toLocaleString());
    appendCell(row, prediction.image_name);
    appendCell(row, prediction.result);
    appendCell(row, `${(prediction.confidence * 100).toFixed(1)}%`);
    body.append(row);
  }
  table.append(body);
  container.replaceChildren(table);
}

async function loadDashboard() {
  const container = document.querySelector("#recent-predictions");
  if (!container) return;
  const message = document.querySelector("#page-message");
  try {
    const data = await window.apiRequest("/api/dashboard");
    document.querySelector("#farmer-name").textContent = data.farmer.name;
    document.querySelector("#prediction-count").textContent =
      `${data.total_predictions} saved ${data.total_predictions === 1 ? "check" : "checks"}`;
    renderPredictions(container, data.recent_predictions);
  } catch (error) {
    message.textContent = error.message;
  }
}

async function loadHistory() {
  const container = document.querySelector("#history-list");
  if (!container) return;
  try {
    const data = await window.apiRequest("/api/history");
    renderPredictions(container, data.predictions);
  } catch (error) {
    const message = document.querySelector("#page-message");
    message.textContent = error.message;
  }
}

loadDashboard();
loadHistory();
