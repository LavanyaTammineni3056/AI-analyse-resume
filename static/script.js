const form = document.getElementById("resumeForm");

form.addEventListener("submit", async function(event) {

    event.preventDefault();

    const file = document.getElementById("resume");

    const status = document.getElementById("status");

    const button = document.getElementById("analyzeBtn");

    if (!file.files.length) {

        status.textContent = "Please upload a resume.";

        return;
    }

    const formData = new FormData(form);

    button.disabled = true;

    button.textContent = "Analyzing...";

    status.textContent = "";

    try {

        const response = await fetch("/analyze", {

            method: "POST",

            body: formData

        });

        const data = await response.json();

        if (!response.ok) {

            throw new Error(data.error);

        }

        // Display skills

        const skillsDiv = document.getElementById("skills");

        skillsDiv.innerHTML = "";

        data.skills.forEach(function(skill) {

            const span = document.createElement("span");

            span.className = "skill";

            span.textContent = skill;

            skillsDiv.appendChild(span);

        });


        // Display job recommendations

        const jobsDiv = document.getElementById("jobs");

        jobsDiv.innerHTML = "";

        data.recommendations.forEach(function(job) {

            const div = document.createElement("div");

            div.className = "job";

            const title = document.createElement("h4");

            title.textContent = job.title;

            const match = document.createElement("p");

            match.textContent = "Skill Match: " + job.match + "%";

            const matched = document.createElement("p");

            matched.textContent =
                "Matched Skills: " +
                (job.matched_skills.join(", ") || "None");

            const missing = document.createElement("p");

            missing.textContent =
                "Skills to learn: " +
                (job.missing_skills.join(", ") || "None");

            div.append(title, match, matched, missing);

            jobsDiv.appendChild(div);

        });


        document.getElementById("results").style.display = "block";

        document.getElementById("results").scrollIntoView({
            behavior: "smooth"
        });

        status.textContent = "Resume analyzed successfully!";

    }

    catch(error) {

        status.textContent = error.message || "Something went wrong.";

    }

    finally {

        button.disabled = false;

        button.textContent = "Analyze Resume";

    }

});