document.addEventListener("DOMContentLoaded", function () {
    let breadcrumbs = document.querySelector("#grp-breadcrumbs ul");

    if (breadcrumbs) {
        let items = breadcrumbs.querySelectorAll("li");

        let lastItem = breadcrumbs.querySelector("li:last-child");
        if (lastItem) {
            lastItem.innerHTML = lastItem.innerHTML.replace(/&rsaquo;|›/g, "").trim();
        }

        items.forEach(item => {
            if (item.textContent.trim() === "Company") {
                item.remove();
            }
            if (item.textContent.trim() === "Training") {
                item.remove();
            }
            if (item.textContent.trim() === "Firecrew") {
                item.remove();
            }
            if (item.textContent.trim() === "Synchronization") {
                item.remove();
            }
            if (item.textContent.trim() === "Core") {
                item.remove();
            }
            if (item.textContent.trim() === "Dispatch") {
                item.remove();
            }
        });
    }
});
