
// ONCOCARE FRONTEND JAVASCRIPT

document.addEventListener("DOMContentLoaded", function () {

    // Highlight the active navigation link
    const currentPath = window.location.pathname;

    document.querySelectorAll(".navbar nav a").forEach(function (link) {
        if (link.getAttribute("href") === currentPath) {
            link.classList.add("active");
        }
    });

    // Confirmation before logout
    const logoutButton = document.querySelector(".logout-btn");

    if (logoutButton) {
        logoutButton.addEventListener("click", function (event) {
            const confirmLogout = confirm("Are you sure you want to log out?");

            if (!confirmLogout) {
                event.preventDefault();
            }
        });
    }

});

