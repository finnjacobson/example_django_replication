document.addEventListener("DOMContentLoaded", function () {
    const STORAGE_KEY = "inlineGroupClosedStates";
    const savedStates = JSON.parse(localStorage.getItem(STORAGE_KEY) || "{}");

    document.querySelectorAll(".inline-group[id]").forEach(function (el) {
        const id = el.id;

        if (savedStates[id]) {
            el.classList.add("closed");
        } else {
            el.classList.remove("closed");
        }

        el.addEventListener("click", function () {
            el.classList.toggle("closed");
            savedStates[id] = el.classList.contains("closed");
            localStorage.setItem(STORAGE_KEY, JSON.stringify(savedStates));
        });
    });
});
