const API_BASE = "";

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE}${path}`, {
    credentials: "same-origin",
    ...options,
  });
  const body = await response.json().catch(() => ({}));
  if (!response.ok) {
    throw new Error(body.error || `Request failed (${response.status}).`);
  }
  return body;
}

window.apiRequest = apiRequest;

async function checkAuthentication() {
  const page = document.body.dataset.page;
  if (!["dashboard", "prediction", "history"].includes(page)) return;
  try {
    await apiRequest("/api/auth/me");
  } catch (_error) {
    window.location.replace("/login.html");
  }
}

checkAuthentication();

const loginForm = document.querySelector("#login-form");
const registerForm = document.querySelector("#register-form");
const authForm = loginForm || registerForm;

if (authForm) {
  authForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const message = document.querySelector("#form-message");
    const formData = new FormData(authForm);
    const payload = Object.fromEntries(formData.entries());
    const endpoint = loginForm ? "/api/auth/login" : "/api/auth/register";
    const button = authForm.querySelector('button[type="submit"]');
    button.disabled = true;
    message.textContent = "";
    try {
      await apiRequest(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      window.location.assign("/dashboard.html");
    } catch (error) {
      message.textContent = error.message;
    } finally {
      button.disabled = false;
    }
  });
}

const logoutButton = document.querySelector("#logout-button");
if (logoutButton) {
  logoutButton.addEventListener("click", async () => {
    try {
      await apiRequest("/api/auth/logout", { method: "POST" });
      window.location.assign("/login.html");
    } catch (error) {
      const message = document.querySelector("#page-message");
      if (message) message.textContent = error.message;
    }
  });
}
