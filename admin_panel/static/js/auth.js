document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("login-form");
  const alertEl = document.getElementById("login-alert");
  const totpGroup = document.getElementById("totp-group");
  const backupGroup = document.getElementById("backup-group");

  if (!form) return;

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    alertEl.classList.add("hidden");
    const fd = new FormData(form);
    try {
      await API.post("/api/auth/login", {
        username: fd.get("username"),
        password: fd.get("password"),
        totp_code: fd.get("totp") || null,
        backup_code: fd.get("backup") || null,
      });
      window.location.href = "/panel";
    } catch (err) {
      if (String(err.message).includes("2FA")) {
        totpGroup.classList.remove("hidden");
        backupGroup.classList.remove("hidden");
      }
      alertEl.textContent = err.message;
      alertEl.classList.remove("hidden");
    }
  });
});
