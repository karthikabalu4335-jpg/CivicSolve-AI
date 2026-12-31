const API_BASE = "https://civicsolve-ai-8505.onrender.com";
const officer = JSON.parse(
    localStorage.getItem("civicSolveOfficer") || "null"
);

if (!officer || officer.role !== "officer" || !officer.token) {
    window.location.href = "officer.html";
} else {

    document.getElementById("officerName").textContent =
        "Name: " + officer.name;

    document.getElementById("officerEmail").textContent =
        "Email: " + officer.email;

    const departmentText =
        document.getElementById("officerDepartment");

    if (departmentText) {
        departmentText.textContent =
            "Department: " + officer.department;
    }

    document.getElementById("logoutButton").addEventListener(
        "click",
        async function () {
            try {
                await fetch(`${API_BASE}/api/users/logout`, {
                    method: "POST",
                    headers: {
                        "Authorization": "Bearer " + officer.token
                    }
                });
            } catch (error) {
                console.error("Logout request failed:", error);
            }

            localStorage.removeItem("civicSolveOfficer");
            window.location.href = "officer.html";
        }
    );

    function createProblemImage(imageURL) {
        if (!imageURL) return null;

        const imageContainer = document.createElement("div");
        imageContainer.className = "problem-image-container";

        const image = document.createElement("img");
        image.className = "problem-uploaded-image";

        image.src = imageURL.startsWith("http")
            ? imageURL
            : `${API_BASE}${imageURL.startsWith("/") ? "" : "/"}${imageURL}`;

        image.alt = "Uploaded problem photo";
        image.loading = "lazy";

        image.onerror = function () {
            imageContainer.remove();
        };

        imageContainer.appendChild(image);

        return imageContainer;
    }

    async function loadProblems() {

        const container =
            document.getElementById("officerProblems");

        container.textContent = "Loading department problems...";

        try {
            const response = await fetch(
                `${API_BASE}/api/problems/officer`,
                {
                    method: "GET",
                    headers: {
                        "Authorization": "Bearer " + officer.token
                    }
                }
            );

            const data = await response.json();

            if (response.status === 401) {
                localStorage.removeItem("civicSolveOfficer");
                window.location.href = "officer.html";
                return;
            }

            if (!response.ok) {
                throw new Error(
                    data.error || "Unable to load problems"
                );
            }

            const problems = data.problems || [];

            container.innerHTML = "";

            if (problems.length === 0) {
                container.textContent =
                    "No problems found in your department.";
                return;
            }

            problems.forEach(function (problem) {

                const card = document.createElement("div");
                card.className = "problem-card";

                const title = document.createElement("h3");
                title.textContent = problem.title;

                const imageElement =
                    createProblemImage(problem.image_url);

                const description = document.createElement("p");
                description.textContent = problem.description;

                const category = document.createElement("p");
                category.textContent =
                    "Category: " + (problem.category || "Not specified");

                const department = document.createElement("p");
                department.textContent =
                    "Department: " +
                    (problem.department || "Not assigned");

                const location = document.createElement("p");
                location.textContent =
                    "Location: " +
                    (problem.location ||
                     problem.village ||
                     "Not specified");

                const statusText = document.createElement("p");
                statusText.textContent =
                    "Current Status: " + problem.status;

                const statusSelect = document.createElement("select");

                [
                    "Submitted",
                    "Pending",
                    "In Progress",
                    "Resolved"
                ].forEach(function (status) {

                    const option = document.createElement("option");
                    option.value = status;
                    option.textContent = status;

                    if (status === problem.status) {
                        option.selected = true;
                    }

                    statusSelect.appendChild(option);
                });

                const updateButton = document.createElement("button");
                updateButton.textContent = "Update Status";

                updateButton.addEventListener(
                    "click",
                    async function () {

                        updateButton.disabled = true;
                        updateButton.textContent = "Updating...";

                        try {
                            const updateResponse = await fetch(
                                `${API_BASE}/api/problems/${problem.id}/status`,
                                {
                                    method: "PUT",
                                    headers: {
                                        "Content-Type": "application/json",
                                        "Authorization":
                                            "Bearer " + officer.token
                                    },
                                    body: JSON.stringify({
                                        status: statusSelect.value
                                    })
                                }
                            );

                            const result =
                                await updateResponse.json();

                            if (updateResponse.status === 401) {
                                localStorage.removeItem(
                                    "civicSolveOfficer"
                                );
                                window.location.href = "officer.html";
                                return;
                            }

                            if (updateResponse.ok) {
                                alert(
                                    "Problem status updated successfully!"
                                );
                                await loadProblems();
                            } else {
                                alert(
                                    result.error ||
                                    "Status update failed."
                                );
                            }

                        } catch (error) {
                            alert("Cannot connect to backend.");
                        } finally {
                            updateButton.disabled = false;
                            updateButton.textContent = "Update Status";
                        }
                    }
                );

                card.appendChild(title);

                if (imageElement) {
                    card.appendChild(imageElement);
                }

                card.append(
                    description,
                    category,
                    department,
                    location,
                    statusText,
                    statusSelect,
                    updateButton
                );

                container.appendChild(card);
            });

        } catch (error) {
            container.textContent =
                error.message ||
                "Unable to load department problems.";
        }
    }

    loadProblems();
}