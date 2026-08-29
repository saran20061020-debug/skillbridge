/* ==========================================================
   SkillBridge - Landing page behaviour
   ========================================================== */

document.addEventListener("DOMContentLoaded", () => {

    // If already logged in, send the login button straight to the dashboard.
    const loginBtn = document.querySelector(".login-btn");
    if (loginBtn && typeof Auth !== "undefined" && Auth.isLoggedIn && Auth.isLoggedIn()) {
        loginBtn.textContent = "Dashboard";
        loginBtn.setAttribute("href", "dashboard.html");
    }

    // Smooth scroll for in-page anchor links.
    document.querySelectorAll('a[href^="#"]').forEach(link => {
        link.addEventListener("click", (event) => {
            const targetId = link.getAttribute("href");
            const target = targetId.length > 1 ? document.querySelector(targetId) : null;
            if (target) {
                event.preventDefault();
                target.scrollIntoView({ behavior: "smooth", block: "start" });
            }
        });
    });

    // Navbar shadow on scroll.
    const header = document.querySelector("header");
    if (header) {
        window.addEventListener("scroll", () => {
            header.classList.toggle("scrolled", window.scrollY > 10);
        });
    }

});
