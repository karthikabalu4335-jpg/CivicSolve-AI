const API_URL = "https://civicsolve-ai-8505.onrender.com/api/problems";

// Citizen details
const studentDetails = document.getElementById("studentDetails");
const logoutButton = document.getElementById("logoutButton");

const student = JSON.parse(
    localStorage.getItem("civicSolveStudent") || "null"
);

// Check citizen login
if (!student) {
    window.location.replace("login.html");
} else {
    studentDetails.innerHTML = `
        <p><strong>Name:</strong> ${student.name}</p>
        <p><strong>Email:</strong> ${student.email}</p>
        <p><strong>Role:</strong> Citizen</p>
    `;
}

// Logout
if (logoutButton) {
    logoutButton.addEventListener("click", function () {
        localStorage.removeItem("civicSolveStudent");
        window.location.href = "login.html";
    });
}

// Report a Problem
function openReportForm() {
    window.location.href = "report.html";
}

// View Community Problems
function openCommunityProblems() {
    window.location.href = "community.html";
}

// Load citizen problem updates
const studentProblems = document.getElementById("studentProblems");

async function loadProblems() {
    if (!studentProblems) return;

    try {
        const response = await fetch(`${API_URL}/all`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error("Unable to load problems");
        }

        const problems = data.problems || [];

        studentProblems.innerHTML = "";

        if (problems.length === 0) {
            studentProblems.textContent =
                "No community problems available yet.";
            return;
        }

        problems.forEach(problem => {
            const card = document.createElement("div");
            card.className = "problem-card";

            const heading = document.createElement("h3");
            heading.textContent = problem.title;

            const status = document.createElement("p");
            status.textContent =
                "Current Status: " + (problem.status || "Submitted");

            card.append(heading, status);
            studentProblems.appendChild(card);
        });

    } catch (error) {
        studentProblems.textContent =
            "Unable to load problem updates.";

        console.error("Loading error:", error);
    }
}

loadProblems();