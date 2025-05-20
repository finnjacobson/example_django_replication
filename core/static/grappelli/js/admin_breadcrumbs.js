document.addEventListener("DOMContentLoaded", function () {
    let breadcrumbs = document.querySelector("#grp-breadcrumbs ul");

    if (breadcrumbs) {
        let lastItem = breadcrumbs.querySelector("li:last-child");
        if (lastItem) {
            lastItem.innerHTML = lastItem.innerHTML.replace(/&rsaquo;|›/g, "").trim();
        }

        let items = breadcrumbs.querySelectorAll("li > a");
        const removeTexts = ["Company", "Training", "Firecrew", "Synchronization", "Core", "Dispatch"];
        items.forEach(item => {
            if (removeTexts.includes(item.textContent.trim())) {
                item.remove();
            }
        });
    }
});
