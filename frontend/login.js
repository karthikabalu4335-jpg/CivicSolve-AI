const API_URL = "https://civicsolve-ai-8505.onrender.com/api/users";

const registerForm = document.getElementById("registerForm");
const loginForm = document.getElementById("loginForm");

const registerMessage = document.getElementById("registerMessage");
const loginMessage = document.getElementById("loginMessage");

// Citizen Registration
registerForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const name = document.getElementById("registerName").value.trim();
    const email = document.getElementById("registerEmail").value.trim();
    const password = document.getElementById("registerPassword").value;

    registerMessage.textContent = "Registering...";

    try {
        const response = await fetch(`${API_URL}/register`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ name, email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Registration failed.");
        }

        registerMessage.textContent =
            "Citizen registered successfully!";

        registerForm.reset();

    } catch (error) {
        registerMessage.textContent = error.message;
    }
});

// Citizen Login
loginForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const email = document.getElementById("loginEmail").value.trim();
    const password = document.getElementById("loginPassword").value;

    loginMessage.textContent = "Logging in...";

    try {
        const response = await fetch(`${API_URL}/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ email, password })
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Login failed.");
        }

        localStorage.setItem(
            "civicSolveStudent",
            JSON.stringify(data.user)
        );

        loginMessage.textContent =
            "Login successful! Opening Citizen Dashboard...";

        setTimeout(function() {
            window.location.href = "dashboard.html";
        }, 1000);

    } catch (error) {
        loginMessage.textContent = error.message;
    }
});