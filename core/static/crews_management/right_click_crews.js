grp.jQuery(document).ready(function () {

    const menu = document.getElementById("custom-context-menu");
    let currentTarget = null;

    document.addEventListener("contextmenu", function (e) {
        const target = e.target.closest(".target");
        if (target) {
            e.preventDefault();
            currentTarget = target;

            // Убрать подсветку со всех предыдущих
            document.querySelectorAll(".target.highlighted").forEach(el => el.classList.remove("highlighted"));

            // Подсветить текущий
            target.classList.add("highlighted");

            // Просто показываем уже готовое меню
            menu.style.top = `${e.pageY}px`;
            menu.style.left = `${e.pageX}px`;
            menu.style.display = "block";
        } else {
            menu.style.display = "none";
        }
    });

    document.addEventListener("click", function () {
        // Убрать подсветку со всех предыдущих
        document.querySelectorAll(".target.highlighted").forEach(el => el.classList.remove("highlighted"));
        menu.style.display = "none";
    });

    menu.addEventListener("click", function (e) {
        if (e.target.tagName === "LI") {
            const elem = e.target
            const crewId = elem.dataset.crewId;
            const employeeId = currentTarget.dataset.employeeId;

            // Подсветить текущий
            currentTarget.classList.add("highlighted-process");

            if (!crewId) {
                // 🟥 Удалить из crew
                fetch("/admin/crews-management/remove-employee/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]').value
                    },
                    body: JSON.stringify({employee_id: employeeId})
                }).then(res => {
                    if (res.ok) loadEmployeesData();
                });
            } else {
                // 🟩 Добавить в выбранную crew
                fetch("/admin/crews-management/assign-employee/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": document.querySelector('[name=csrfmiddlewaretoken]').value
                    },
                    body: JSON.stringify({
                        employee_id: employeeId,
                        crew_id: crewId
                    })
                }).then(res => {
                    if (res.ok) loadEmployeesData();
                });
            }
        }
    });

    // скрывать меню при уходе курсора
    let hideTimeout = null;

    menu.addEventListener("mouseleave", function () {
        hideTimeout = setTimeout(() => {
            menu.style.display = "none";
            // Убрать подсветку со всех предыдущих
            document.querySelectorAll(".target.highlighted").forEach(el => el.classList.remove("highlighted"));
        }, 1000); // N мс задержки
    });

    menu.addEventListener("mouseenter", function () {
        clearTimeout(hideTimeout);
    });
});
