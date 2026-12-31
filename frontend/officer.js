const officerLoginForm = document.getElementById("officerLoginForm");
const officerMessage = document.getElementById("officerMessage");

officerLoginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const email = document.getElementById("officerEmail").value.trim();
    const password = document.getElementById("officerPassword").value.trim();

    try {
        const response = await fetch(
            "https://civicsolve-ai-8505.onrender.com/api/users/login",
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    email: email,
                    password: password
                })
            }
        );

        const data = await response.json();

        if (response.ok && data.user.role === "officer") {

            if (!data.user.department || !data.user.token) {
                officerMessage.textContent =
                    "Officer department or login token is missing.";
                officerMessage.style.color = "red";
                return;
            }

            localStorage.setItem(
                "civicSolveOfficer",
                JSON.stringify(data.user)
            );

            officerMessage.textContent =
                "Officer login successful! " + data.user.department;
            officerMessage.style.color = "green";

            setTimeout(function () {
                window.location.href = "officer-dashboard.html";
            }, 1000);

        } else if (response.ok) {

            officerMessage.textContent =
                "Access denied. Officer account required.";
            officerMessage.style.color = "red";

        } else {

            officerMessage.textContent =
                data.error || "Login failed.";
            officerMessage.style.color = "red";
        }

    } catch (error) {

        officerMessage.textContent =
            "Cannot connect to backend.";
        officerMessage.style.color = "red";
    }
});