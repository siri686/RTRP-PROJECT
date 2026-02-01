// Toggle password visibility
function togglePassword(id, toggleId) {
  const passwordField = document.getElementById(id);
  const toggleIcon = document.getElementById(toggleId);
  if (passwordField.type === "password") {
    passwordField.type = "text";
    toggleIcon.textContent = "🔒";
  } else {
    passwordField.type = "password";
    toggleIcon.textContent = "👁️";
  }
}

// Validate password match on register/reset form
function validatePasswords(e) {
  const password = document.getElementById("password").value;
  const confirm = document.getElementById("confirm");
  if (confirm && password !== confirm.value) {
    alert("Passwords do not match.");
    confirm.focus();
    e.preventDefault();
    return false;
  }
  return true;
}

// Validate email format
function validateEmail(e) {
  const email = document.getElementById("email");
  const pattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  if (!pattern.test(email.value)) {
    alert("Please enter a valid email address.");
    email.focus();
    e.preventDefault();
    return false;
  }
  return true;
}

// Attach events when page loads
window.addEventListener("DOMContentLoaded", () => {
  const form = document.querySelector("form");
  if (form) {
    form.addEventListener("submit", (e) => {
      if (!validateEmail(e) || !validatePasswords(e)) {
        e.preventDefault();
      }
    });
  }

  // Attach toggle to buttons if exist
  document.querySelectorAll("[data-toggle='password']").forEach((btn) => {
    btn.addEventListener("click", () => {
      const fieldId = btn.getAttribute("data-target");
      togglePassword(fieldId, btn.id);
    });
  });
});
