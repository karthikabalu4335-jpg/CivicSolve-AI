const API_URL = "https://civicsolve-ai-8505.onrender.com/api/problems";

const student = JSON.parse(
    localStorage.getItem("civicSolveStudent") || "null"
);

if (!student) {
    window.location.href = "login.html";
}

const form = document.getElementById("problemForm");
const submitButton = document.getElementById("submitButton");

const titleInput = document.getElementById("title");
const descriptionInput = document.getElementById("description");
const districtInput = document.getElementById("district");
const villageInput = document.getElementById("village");
const locationInput = document.getElementById("location");
const imageInput = document.getElementById("image");

const message = document.getElementById("message");
const problemList = document.getElementById("problemList");
const similarProblems = document.getElementById("similarProblems");

let isSubmitting = false;


// Load community problems
async function loadProblems() {
    try {
        const response = await fetch(`${API_URL}/all`);
        const data = await response.json();

        if (!response.ok) {
            throw new Error("Unable to load problems");
        }

        const problems = data.problems || [];

        problemList.innerHTML = "";

        if (problems.length === 0) {
            problemList.textContent = "No problems submitted yet.";
            return;
        }

        problems.forEach(problem => {

            const card = document.createElement("div");
            card.className = "problem-card";

            const heading = document.createElement("h3");
            heading.textContent = problem.title;

            const description = document.createElement("p");
            description.textContent = problem.description;

            const details = document.createElement("p");
            details.textContent =
                `Category: ${problem.category || "Other"} | District: ${problem.district || "Not provided"} | Village: ${problem.village || "Not provided"} | Location: ${problem.location || "Not provided"}`;

            const status = document.createElement("p");
            status.textContent =
                "Status: " + (problem.status || "Submitted");

            card.append(heading, description, details, status);

            if (problem.image_url) {
                const img = document.createElement("img");
                img.src = `https://civicsolve-ai-8505.onrender.com${problem.image_url}`;
                img.alt = "Problem Image";
                img.style.width = "100%";
                img.style.maxWidth = "300px";
                img.style.borderRadius = "10px";
                card.appendChild(img);
            }

            const solutionHeading = document.createElement("h4");
            solutionHeading.textContent = "Suggested Solutions:";

            const solutionList = document.createElement("ul");

            (problem.solutions || []).forEach(solution => {
                const item = document.createElement("li");
                item.textContent = solution;
                solutionList.appendChild(item);
            });

            card.append(solutionHeading, solutionList);
            problemList.appendChild(card);
        });

    } catch (error) {
        problemList.textContent =
            "Unable to connect to backend.";
        console.error(error);
    }
}


// Submit problem
form.addEventListener("submit", async function(event) {

    event.preventDefault();

    if (isSubmitting) return;

    if (!form.checkValidity()) {
        form.reportValidity();
        return;
    }

    isSubmitting = true;
    submitButton.disabled = true;
    submitButton.textContent = "Submitting...";

    message.textContent = "Submitting problem...";
    similarProblems.innerHTML = "";

    const formData = new FormData();

    formData.append("title", titleInput.value.trim());
    formData.append("description", descriptionInput.value.trim());
    formData.append("district", districtInput.value.trim());
    formData.append("village", villageInput.value.trim());
    formData.append("location", locationInput.value.trim());

    if (imageInput.files.length > 0) {
        formData.append("image", imageInput.files[0]);
    }

    try {
        const response = await fetch(`${API_URL}/submit`, {
            method: "POST",
            body: formData
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Submission failed");
        }

        message.textContent =
            "Problem submitted successfully!";

        if (data.similar_problems &&
            data.similar_problems.length > 0) {

            const heading = document.createElement("h3");
            heading.textContent = "Similar Problems Found:";
            similarProblems.appendChild(heading);

            data.similar_problems.forEach(problem => {
                const item = document.createElement("p");
                item.textContent =
                    `${problem.title} - ${problem.similarity}% similarity`;
                similarProblems.appendChild(item);
            });

        } else {
            similarProblems.textContent =
                "No similar problems found.";
        }

        form.reset();
        await loadProblems();

    } catch (error) {
        message.textContent =
            error.message || "Submission failed.";
        console.error("Submission error:", error);

    } finally {
        isSubmitting = false;
        submitButton.disabled = false;
        submitButton.textContent = "Submit Problem";
    }
});

loadProblems();