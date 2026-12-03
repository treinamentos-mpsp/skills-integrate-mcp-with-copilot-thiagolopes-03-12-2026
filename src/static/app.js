document.addEventListener("DOMContentLoaded", () => {
  const activitiesList = document.getElementById("activities-list");
  const activitySelect = document.getElementById("activity");
  const signupForm = document.getElementById("signup-form");
  const messageDiv = document.getElementById("message");
  const authForm = document.getElementById("auth-form");
  const authEmail = document.getElementById("auth-email");
  const authPassword = document.getElementById("auth-password");
  const authSession = document.getElementById("auth-session");
  const authUser = document.getElementById("auth-user");
  const authMessage = document.getElementById("auth-message");
  const permissionNote = document.getElementById("permission-note");
  const signupContainer = document.getElementById("signup-container");
  let currentUser = null;

  function showMessage(element, text, type = "info") {
    element.textContent = text;
    element.className = `message ${type}`;
    setTimeout(() => element.classList.add("hidden"), 5000);
  }

  function canManageActivity(activityName) {
    return (
      currentUser?.role === "teacher" ||
      (currentUser?.role === "club_consultant" &&
        currentUser.activities.includes(activityName))
    );
  }

  function renderAuth() {
    const signedIn = currentUser !== null;
    authForm.classList.toggle("hidden", signedIn);
    authSession.classList.toggle("hidden", !signedIn);

    if (!signedIn) {
      signupContainer.hidden = true;
      permissionNote.textContent = "Sign in to manage activity registrations.";
      return;
    }

    const roleLabels = {
      student: "Student",
      teacher: "Teacher",
      club_consultant: "Club consultant",
    };
    authUser.textContent = `${currentUser.email} (${roleLabels[currentUser.role]})`;

    const hasManagementAccess =
      currentUser.role === "teacher" ||
      (currentUser.role === "club_consultant" &&
        currentUser.activities.length > 0);
    signupContainer.hidden = !hasManagementAccess;

    if (currentUser.role === "student") {
      permissionNote.textContent =
        "Students can view activities. A teacher manages registrations.";
    } else if (currentUser.role === "club_consultant") {
      permissionNote.textContent = hasManagementAccess
        ? "You can manage registrations for your assigned activities."
        : "No activities are assigned to this consultant account.";
    } else {
      permissionNote.textContent =
        "Teachers can manage registrations for all activities.";
    }
  }

  async function fetchActivities() {
    try {
      const response = await fetch("/activities");
      if (!response.ok) {
        throw new Error("Failed to load activities");
      }
      const activities = await response.json();
      activitiesList.replaceChildren();

      const placeholder = document.createElement("option");
      placeholder.value = "";
      placeholder.textContent = "-- Select an activity --";
      activitySelect.replaceChildren(placeholder);

      Object.entries(activities).forEach(([name, details]) => {
        const activityCard = document.createElement("div");
        activityCard.className = "activity-card";
        const spotsLeft =
          details.max_participants - details.participants.length;

        const title = document.createElement("h4");
        title.textContent = name;
        activityCard.appendChild(title);

        const description = document.createElement("p");
        description.textContent = details.description;
        activityCard.appendChild(description);

        const schedule = document.createElement("p");
        const scheduleLabel = document.createElement("strong");
        scheduleLabel.textContent = "Schedule: ";
        schedule.append(scheduleLabel, document.createTextNode(details.schedule));
        activityCard.appendChild(schedule);

        const availability = document.createElement("p");
        const availabilityLabel = document.createElement("strong");
        availabilityLabel.textContent = "Availability: ";
        availability.append(
          availabilityLabel,
          document.createTextNode(`${spotsLeft} spots left`)
        );
        activityCard.appendChild(availability);

        const participantsContainer = document.createElement("div");
        participantsContainer.className = "participants-container";
        if (details.participants.length > 0) {
          const participantsSection = document.createElement("div");
          participantsSection.className = "participants-section";
          const participantsTitle = document.createElement("h5");
          participantsTitle.textContent = "Participants:";
          const participantsList = document.createElement("ul");

          details.participants.forEach((email) => {
            const participant = document.createElement("li");
            const participantEmail = document.createElement("span");
            participantEmail.className = "participant-email";
            participantEmail.textContent = email;
            participant.appendChild(participantEmail);

            if (canManageActivity(name)) {
              const removeButton = document.createElement("button");
              removeButton.type = "button";
              removeButton.className = "delete-btn";
              removeButton.dataset.activity = name;
              removeButton.dataset.email = email;
              removeButton.setAttribute("aria-label", `Remove ${email} from ${name}`);
              removeButton.textContent = "Remove";
              removeButton.addEventListener("click", handleUnregister);
              participant.appendChild(removeButton);
            }

            participantsList.appendChild(participant);
          });

          participantsSection.append(participantsTitle, participantsList);
          participantsContainer.appendChild(participantsSection);
        } else {
          const noParticipants = document.createElement("p");
          const note = document.createElement("em");
          note.textContent = "No participants yet";
          noParticipants.appendChild(note);
          participantsContainer.appendChild(noParticipants);
        }
        activityCard.appendChild(participantsContainer);

        activitiesList.appendChild(activityCard);

        if (canManageActivity(name)) {
          const option = document.createElement("option");
          option.value = name;
          option.textContent = name;
          activitySelect.appendChild(option);
        }
      });
    } catch (error) {
      const errorMessage = document.createElement("p");
      errorMessage.textContent = "Failed to load activities. Please try again later.";
      activitiesList.replaceChildren(errorMessage);
      console.error("Error fetching activities:", error);
    }
  }

  async function handleUnregister(event) {
    const button = event.target;
    const activity = button.dataset.activity;
    const email = button.dataset.email;
    button.disabled = true;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(
          activity
        )}/unregister?email=${encodeURIComponent(email)}`,
        {
          method: "DELETE",
        }
      );

      const result = await response.json().catch(() => ({}));

      if (response.ok) {
        showMessage(messageDiv, result.message, "success");
        fetchActivities();
      } else {
        showMessage(messageDiv, result.detail || "An error occurred", "error");
      }
    } catch (error) {
      showMessage(messageDiv, "Failed to unregister. Please try again.", "error");
      console.error("Error unregistering:", error);
    } finally {
      button.disabled = false;
    }
  }

  signupForm.addEventListener("submit", async (event) => {
    event.preventDefault();

    const email = document.getElementById("email").value;
    const activity = document.getElementById("activity").value;

    try {
      const response = await fetch(
        `/activities/${encodeURIComponent(
          activity
        )}/signup?email=${encodeURIComponent(email)}`,
        {
          method: "POST",
        }
      );

      const result = await response.json().catch(() => ({}));

      if (response.ok) {
        showMessage(messageDiv, result.message, "success");
        signupForm.reset();
        fetchActivities();
      } else {
        showMessage(messageDiv, result.detail || "An error occurred", "error");
      }
    } catch (error) {
      showMessage(messageDiv, "Failed to sign up. Please try again.", "error");
      console.error("Error signing up:", error);
    }
  });

  authForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    await authenticate("/auth/login");
  });

  document.getElementById("register-button").addEventListener("click", async () => {
    await authenticate("/auth/register");
  });

  document.getElementById("logout-button").addEventListener("click", async () => {
    try {
      const response = await fetch("/auth/logout", { method: "POST" });
      if (!response.ok) {
        throw new Error("Logout failed");
      }
      currentUser = null;
      renderAuth();
      await fetchActivities();
      showMessage(authMessage, "Logged out.", "success");
    } catch (error) {
      showMessage(authMessage, "Failed to log out. Please try again.", "error");
      console.error("Error logging out:", error);
    }
  });

  async function authenticate(endpoint) {
    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          email: authEmail.value,
          password: authPassword.value,
        }),
      });
      const result = await response.json().catch(() => ({}));

      if (!response.ok) {
        showMessage(authMessage, result.detail || "Authentication failed.", "error");
        return;
      }

      currentUser = result;
      authPassword.value = "";
      renderAuth();
      await fetchActivities();
      showMessage(authMessage, "Signed in successfully.", "success");
    } catch (error) {
      showMessage(authMessage, "Unable to connect. Please try again.", "error");
      console.error("Error authenticating:", error);
    }
  }

  async function restoreSession() {
    try {
      const response = await fetch("/auth/me");
      currentUser = response.ok ? await response.json() : null;
    } catch {
      currentUser = null;
    }
    renderAuth();
    await fetchActivities();
  }

  restoreSession();
});
