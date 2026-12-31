const API_URL = "https://civicsolve-ai-8505.onrender.com/api/problems";

const loadingMessage = document.getElementById("loadingMessage");
const communityProblemList = document.getElementById("communityProblemList");
const emptyMessage = document.getElementById("emptyMessage");
const errorMessage = document.getElementById("errorMessage");

const student = JSON.parse(
    localStorage.getItem("civicSolveStudent") || "null"
);

const authHeaders = student && student.token
    ? { "Authorization": "Bearer " + student.token }
    : {};

function safeText(value) {
    const element = document.createElement("div");
    element.textContent = value ?? "";
    return element.innerHTML;
}

function getImageHTML(imageURL) {
    if (!imageURL) return "";

    // Use backend host for uploaded images
    const imagePath = imageURL.startsWith("http")
        ? imageURL
        : `https://civicsolve-ai-8505.onrender.com${imageURL.startsWith("/") ? "" : "/"}${imageURL}`;

    return `
        <div class="problem-image-container">
            <img
                src="${safeText(imagePath)}"
                alt="Uploaded community problem"
                class="problem-uploaded-image"
                loading="lazy"
                onerror="this.parentElement.style.display='none';"
            >
        </div>
    `;
}

async function loadCommunityProblems() {
    loadingMessage.style.display = "block";
    emptyMessage.style.display = "none";
    errorMessage.style.display = "none";
    communityProblemList.innerHTML = "";

    try {
        const response = await fetch(`${API_URL}/all`);

        if (!response.ok) {
            throw new Error("Unable to fetch problems");
        }

        const data = await response.json();
        const problems = data.problems || [];

        loadingMessage.style.display = "none";

        if (problems.length === 0) {
            emptyMessage.style.display = "block";
            return;
        }

        for (const problem of problems) {
            const card = document.createElement("div");
            card.className = "problem-card";

            let solutionsHTML = "";

            if (Array.isArray(problem.solutions)) {
                solutionsHTML = problem.solutions.length
                    ? problem.solutions.map(solution =>
                        `<li>${safeText(solution)}</li>`
                    ).join("")
                    : "<li>Solutions are not available yet.</li>";
            } else {
                solutionsHTML = problem.solutions
                    ? `<li>${safeText(problem.solutions)}</li>`
                    : "<li>Solutions are not available yet.</li>";
            }

            card.innerHTML = `
                <h3>${safeText(problem.title)}</h3>

                ${getImageHTML(problem.image_url)}

                <p><strong>Description:</strong>
                    ${safeText(problem.description)}
                </p>

                <p><strong>Category:</strong>
                    ${safeText(problem.category || "Not specified")}
                </p>

                <p><strong>District:</strong>
                    ${safeText(problem.district || "Not specified")}
                </p>

                <p><strong>Village / City:</strong>
                    ${safeText(problem.village || "Not specified")}
                </p>

                <p><strong>Location:</strong>
                    ${safeText(problem.location || "Not specified")}
                </p>

                <p><strong>Status:</strong>
                    <span class="problem-status">
                        ${safeText(problem.status || "Submitted")}
                    </span>
                </p>

                <h4>AI Suggested Solutions</h4>
                <ul>${solutionsHTML}</ul>

                <div class="collaboration-section">
                    <h4>Community Collaboration</h4>

                    <button class="support-button" type="button">
                        ❤️ Support <span class="support-count">0</span>
                    </button>

                    <div class="community-comments">
                        <h4>Community Discussion</h4>

                        <div class="comments-list">
                            Loading comments...
                        </div>

                        <textarea
                            class="comment-input"
                            placeholder="Share your thoughts..."
                            maxlength="1000"
                        ></textarea>

                        <button class="comment-button" type="button">
                            Post Comment
                        </button>
                    </div>

                    <div class="community-solutions">
                        <h4>Share Your Solution</h4>

                        <div class="shared-solutions-list">
                            Loading solutions...
                        </div>

                        <textarea
                            class="solution-input"
                            placeholder="Suggest a practical solution..."
                            maxlength="1500"
                        ></textarea>

                        <button class="solution-button" type="button">
                            Share Solution
                        </button>
                    </div>
                </div>
            `;

            communityProblemList.appendChild(card);

            const supportButton =
                card.querySelector(".support-button");

            const supportCount =
                card.querySelector(".support-count");

            const commentsList =
                card.querySelector(".comments-list");

            const commentInput =
                card.querySelector(".comment-input");

            const commentButton =
                card.querySelector(".comment-button");

            const sharedSolutionsList =
                card.querySelector(".shared-solutions-list");

            const solutionInput =
                card.querySelector(".solution-input");

            const solutionButton =
                card.querySelector(".solution-button");

            async function loadCollaboration() {
                try {
                    const response = await fetch(
                        `${API_URL}/${problem.id}/collaboration`,
                        { headers: authHeaders }
                    );

                    if (!response.ok) {
                        throw new Error("Unable to load collaboration");
                    }

                    const data = await response.json();

                    supportCount.textContent = data.support_count || 0;

                    supportButton.classList.toggle(
                        "supported",
                        Boolean(data.supported)
                    );

                    supportButton.firstChild.textContent =
                        data.supported ? "💚 Supported " : "❤️ Support ";

                    commentsList.innerHTML = "";

                    if (!data.comments || data.comments.length === 0) {
                        commentsList.textContent =
                            "No comments yet. Start the discussion!";
                    } else {
                        data.comments.forEach(item => {
                            const comment = document.createElement("div");
                            comment.className = "community-comment";

                            const author = document.createElement("strong");
                            author.textContent = item.user_name || "Citizen";

                            const message = document.createElement("p");
                            message.textContent = item.comment;

                            comment.append(author, message);
                            commentsList.appendChild(comment);
                        });
                    }

                    sharedSolutionsList.innerHTML = "";

                    if (
                        !data.community_solutions ||
                        data.community_solutions.length === 0
                    ) {
                        sharedSolutionsList.textContent =
                            "No community solutions shared yet.";
                    } else {
                        data.community_solutions.forEach(item => {
                            const solution = document.createElement("div");
                            solution.className = "community-solution-item";

                            const author = document.createElement("strong");
                            author.textContent = item.user_name || "Citizen";

                            const message = document.createElement("p");
                            message.textContent = item.solution;

                            solution.append(author, message);
                            sharedSolutionsList.appendChild(solution);
                        });
                    }

                } catch (error) {
                    commentsList.textContent =
                        "Unable to load comments.";

                    sharedSolutionsList.textContent =
                        "Unable to load shared solutions.";

                    console.error(error);
                }
            }

            supportButton.addEventListener("click", async () => {
                if (!student || !student.token) {
                    alert("Please login as a citizen to support this problem.");
                    return;
                }

                supportButton.disabled = true;

                try {
                    const response = await fetch(
                        `${API_URL}/${problem.id}/support`,
                        {
                            method: "POST",
                            headers: authHeaders
                        }
                    );

                    const data = await response.json();

                    if (!response.ok) {
                        alert(data.error || "Unable to update support.");
                        return;
                    }

                    supportCount.textContent = data.support_count;
                    supportButton.classList.toggle(
                        "supported",
                        data.supported
                    );

                    supportButton.firstChild.textContent =
                        data.supported ? "💚 Supported " : "❤️ Support ";

                } catch (error) {
                    alert("Cannot connect to backend.");
                } finally {
                    supportButton.disabled = false;
                }
            });

            commentButton.addEventListener("click", async () => {
                if (!student || !student.token) {
                    alert("Please login as a citizen to comment.");
                    return;
                }

                const comment = commentInput.value.trim();

                if (!comment) {
                    alert("Please enter your comment.");
                    return;
                }

                commentButton.disabled = true;
                commentButton.textContent = "Posting...";

                try {
                    const response = await fetch(
                        `${API_URL}/${problem.id}/comments`,
                        {
                            method: "POST",
                            headers: {
                                ...authHeaders,
                                "Content-Type": "application/json"
                            },
                            body: JSON.stringify({ comment })
                        }
                    );

                    const data = await response.json();

                    if (!response.ok) {
                        alert(data.error || "Unable to post comment.");
                        return;
                    }

                    commentInput.value = "";
                    await loadCollaboration();

                } catch (error) {
                    alert("Cannot connect to backend.");
                } finally {
                    commentButton.disabled = false;
                    commentButton.textContent = "Post Comment";
                }
            });

            solutionButton.addEventListener("click", async () => {
                if (!student || !student.token) {
                    alert("Please login as a citizen to share a solution.");
                    return;
                }

                const solution = solutionInput.value.trim();

                if (!solution) {
                    alert("Please enter your solution idea.");
                    return;
                }

                solutionButton.disabled = true;
                solutionButton.textContent = "Sharing...";

                try {
                    const response = await fetch(
                        `${API_URL}/${problem.id}/community-solutions`,
                        {
                            method: "POST",
                            headers: {
                                ...authHeaders,
                                "Content-Type": "application/json"
                            },
                            body: JSON.stringify({ solution })
                        }
                    );

                    const data = await response.json();

                    if (!response.ok) {
                        alert(data.error || "Unable to share solution.");
                        return;
                    }

                    solutionInput.value = "";
                    await loadCollaboration();

                } catch (error) {
                    alert("Cannot connect to backend.");
                } finally {
                    solutionButton.disabled = false;
                    solutionButton.textContent = "Share Solution";
                }
            });

            await loadCollaboration();
        }

    } catch (error) {
        console.error("Community problems error:", error);

        loadingMessage.style.display = "none";
        errorMessage.style.display = "block";
    }
}

loadCommunityProblems();