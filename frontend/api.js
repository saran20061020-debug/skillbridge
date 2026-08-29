/* ==========================================================
   SkillBridge - Frontend API / Auth client
   Talks to the Flask backend under /api (same origin).
   ========================================================== */

const API_BASE = "/api";

/* ================= AUTH ================= */

const Auth = {

    setSession(token, user) {
        localStorage.setItem("sb_token", token);
        localStorage.setItem("sb_user", JSON.stringify(user || {}));
    },

    getToken() {
        return localStorage.getItem("sb_token");
    },

    getUser() {
        const raw = localStorage.getItem("sb_user");
        try {
            return raw ? JSON.parse(raw) : null;
        } catch (e) {
            return null;
        }
    },

    clearSession() {
        localStorage.removeItem("sb_token");
        localStorage.removeItem("sb_user");
    },

    isLoggedIn() {
        return !!Auth.getToken();
    },

    requireLogin() {
        if (!Auth.isLoggedIn()) {
            window.location.href = "login.html";
        }
    }

};


/* ================= API ================= */

const Api = {

    async request(path, options = {}) {

        const headers = Object.assign(
            { "Content-Type": "application/json" },
            options.headers || {}
        );

        const token = Auth.getToken();
        if (token) {
            headers["Authorization"] = "Bearer " + token;
        }

        let response;

        try {
            response = await fetch(API_BASE + path, {
                method: options.method || "GET",
                headers,
                body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
            });
        } catch (networkErr) {
            throw new Error("Could not reach the server. Please check your connection.");
        }

        let data = null;
        try {
            data = await response.json();
        } catch (e) {
            data = null;
        }

        if (!response.ok) {

            if (response.status === 401) {
                Auth.clearSession();
            }

            const message = (data && data.error) || "Something went wrong. Please try again.";
            throw new Error(message);
        }

        return data;
    },

    /* ---- Auth ---- */

    login(payload) {
        return Api.request("/auth/login", { method: "POST", body: payload });
    },

    register(payload) {
        return Api.request("/auth/register", { method: "POST", body: payload });
    },

    /* ---- Dashboard ---- */

    getDashboard() {
        return Api.request("/dashboard");
    },

    /* ---- Profile ---- */

    getProfile() {
        return Api.request("/profile");
    },

    updateProfile(payload) {
        return Api.request("/profile", { method: "PUT", body: payload });
    },

    /* ---- Skills ---- */

    getSkillCatalog() {
        return Api.request("/skills/catalog");
    },

    getMySkills() {
        return Api.request("/skills");
    },

    saveSkills(payload) {
        return Api.request("/skills", { method: "PUT", body: payload });
    },

    /* ---- Domain ---- */

    analyzeDomain(payload) {
        return Api.request("/domain/analyze", { method: "POST", body: payload });
    },

    /* ---- Opportunities ---- */

    getOpportunities(params) {
        const query = params ? "?" + new URLSearchParams(params).toString() : "";
        return Api.request("/opportunities" + query);
    },

    getOpportunity(id) {
        return Api.request(`/opportunities/${id}`);
    },

    applyOpportunity(id) {
        return Api.request(`/opportunities/${id}/apply`, { method: "POST" });
    },

};
