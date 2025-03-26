(function ($) {

    function loadEmployeesData() {
        fetch("/admin/crews-management/data/")
            .then(response => response.json())
            .then(data => {
                updateTables(data.employees, data.filter_counts);
                updateCrewZones(data.crews);
            })
            .catch(error => console.error("Error loading employee data:", error));
    }

    function updateTables(employeesData, filterCounts) {
        document.querySelectorAll(".table-wrapper").forEach(wrapper => {
            let filterId = wrapper.getAttribute("data-filter-id");
            let tableBody = wrapper.querySelector("tbody");
            let counter = wrapper.querySelector(".filter-counter");
            let table = wrapper.querySelector("table");
            let headerRow = wrapper.querySelector("thead .dynamic-header-row");

            tableBody.innerHTML = "";
            headerRow.innerHTML = "";

            if (employeesData[filterId] && employeesData[filterId].length > 0) {
                // Получаем ключи, кроме id и status_color
                let firstEmployee = employeesData[filterId][0];
                let displayFields = Object.keys(firstEmployee).filter(k => !["id", "status_color"].includes(k));

                // Отрисовываем заголовки
                displayFields.forEach(field => {
                    let th = document.createElement("th");
                    th.classList.add("sortable");
                    th.textContent = field;
                    headerRow.appendChild(th);
                });

                // Отрисовываем строки
                employeesData[filterId].forEach(employee => {
                    let row = document.createElement("tr");
                    row.classList.add("employee-row");
                    row.setAttribute("data-employee-id", employee.id);
                    row.setAttribute("draggable", "true");
                    row.style.backgroundColor = employee.status_color || "white";

                    displayFields.forEach(key => {
                        let cell = document.createElement("td");
                        cell.textContent = employee[key] || "";
                        row.appendChild(cell);
                    });

                    row.addEventListener("dragstart", function (event) {
                        let clone = row.cloneNode(true);
                        clone.classList.add("dragging-clone");
                        clone.style.position = "fixed";
                        clone.style.pointerEvents = "none";
                        clone.style.zIndex = "1000";
                        document.body.appendChild(clone);
                        event.dataTransfer.setData("text/plain", employee.id);
                    });

                    tableBody.appendChild(row);
                });

                if (counter) {
                    counter.textContent = filterCounts[filterId] || 0;
                }
            }

            enableSorting();

            if (table) {
                let currentSort = table.getAttribute("data-sort");
                let currentOrder = table.getAttribute("data-order");

                if (currentSort !== null) {
                    sortTable(table, currentSort, currentOrder);
                }
            }
        });

        applySearchFilters();
    }


    function updateCrewZones(crewData) {
        document.querySelectorAll(".crew-zone").forEach(zone => {
            let crewId = zone.getAttribute("data-crew-id");
            let list = zone.querySelector(".crew-list");
            let counter = zone.querySelector(".crew-counter");

            list.innerHTML = "";

            if (crewData && crewData[crewId]) {
                crewData[crewId].employees.forEach(emp => {
                    let li = document.createElement("li");
                    li.textContent = emp.name;
                    li.style.backgroundColor = emp.status_color || "white";

                    let removeBtn = document.createElement("button");
                    removeBtn.textContent = "X";
                    removeBtn.classList.add("remove-btn");
                    removeBtn.addEventListener("click", function () {
                        removeEmployeeFromCrew(emp.id);
                    });

                    li.appendChild(removeBtn);
                    list.appendChild(li);
                });
                counter.textContent = crewData[crewId].employees.length;
            } else {
                counter.textContent = "0";
            }
        });
    }

    function applySearchFilters() {
        document.querySelectorAll(".table-search").forEach(input => {
            let query = input.value.toLowerCase();
            let tableWrapper = input.closest(".table-wrapper");

            tableWrapper.querySelectorAll("tbody tr").forEach(row => {
                let text = row.innerText.toLowerCase();
                row.style.display = text.includes(query) ? "" : "none";
            });
        });
    }

    function removeEmployeeFromCrew(employeeId) {
        fetch("/admin/crews-management/remove-employee/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "X-CSRFToken": getCSRFToken(),
            },
            body: JSON.stringify({employee_id: employeeId}),
        })
            .then(response => response.json())
            .then(data => {
                updateTables(data.employees, data.filter_counts);
                updateCrewZones(data.crews);
            })
            .catch(error => console.error("Error removing employee:", error));
    }

    function enableSorting() {
        document.querySelectorAll(".table-wrapper table thead th").forEach(th => {
            th.removeEventListener("click", sortHandler); // Удаляем старый обработчик, если есть
            th.addEventListener("click", sortHandler);
        });
    }

    function sortHandler(event) {
        let th = event.target;
        let table = th.closest("table");
        let columnIndex = Array.from(th.parentNode.children).indexOf(th);
        let currentSort = table.getAttribute("data-sort");
        let currentOrder = table.getAttribute("data-order");

        if (currentSort === columnIndex.toString()) {
            currentOrder = currentOrder === "asc" ? "desc" : "asc";
        } else {
            currentOrder = "asc";
        }

        table.setAttribute("data-sort", columnIndex);
        table.setAttribute("data-order", currentOrder);

        sortTable(table, columnIndex, currentOrder);
    }

    function sortTable(table, columnIndex, order) {
        let tbody = table.querySelector("tbody");
        let rows = Array.from(tbody.querySelectorAll("tr"));

        rows.sort((rowA, rowB) => {
            let cellA = rowA.cells[columnIndex].textContent.trim();
            let cellB = rowB.cells[columnIndex].textContent.trim();

            if (!isNaN(cellA) && !isNaN(cellB)) {
                return order === "asc" ? Number(cellA) - Number(cellB) : Number(cellB) - Number(cellA);
            }
            return order === "asc" ? cellA.localeCompare(cellB) : cellB.localeCompare(cellA);
        });

        tbody.innerHTML = "";
        rows.forEach(row => tbody.appendChild(row));
    }


    function getCSRFToken() {
        return document.querySelector("[name=csrfmiddlewaretoken]").value;
    }

    $(document).ready(function () {

        loadEmployeesData();

        document.querySelectorAll(".employee-filter").forEach(select => {
            select.addEventListener("change", loadEmployeesData);
        });


        let lastTop = 0;
        document.addEventListener("dragover", function (event) {
            let scrollSpeed = 40;

            if (event.clientY < 100) {
                window.scrollBy(0, -scrollSpeed);
            } else if (event.clientY > window.innerHeight - 100) {
                window.scrollBy(0, scrollSpeed);
            }

            let crewContainer = document.querySelector(".crew-container");
            let newTop = window.scrollY < crewContainer.offsetHeight ? 0 : window.scrollY;

            if (newTop !== lastTop) {
                lastTop = newTop;
                crewContainer.style.top = `${newTop}px`;
            }
        });


        document.querySelectorAll(".crew-zone").forEach(zone => {
            zone.addEventListener("dragover", function (event) {
                event.preventDefault();
            });

            zone.addEventListener("drop", function (event) {
                event.preventDefault();
                let employeeId = event.dataTransfer.getData("text/plain");
                let crewId = this.getAttribute("data-crew-id");

                fetch("/admin/crews-management/assign-employee/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": getCSRFToken(),
                    },
                    body: JSON.stringify({employee_id: employeeId, crew_id: crewId}),
                })
                    .then(response => response.json())
                    .then(data => {
                        updateTables(data.employees, data.filter_counts);
                        updateCrewZones(data.crews);
                    })
                    .catch(error => console.error("Error updating crew assignment:", error));
            });
        });

        document.querySelectorAll(".table-search").forEach(input => {
            input.addEventListener("input", applySearchFilters);
        });


        document.addEventListener("dragstart", function () {
            let crewContainer = document.querySelector(".crew-container");
            let scrollY = window.scrollY;

            if (scrollY < crewContainer.offsetHeight) return;

            // Сбрасываем transition
            crewContainer.style.transition = "none";
            crewContainer.style.top = `${crewContainer.offsetTop}px`;

            // Делаем небольшую задержку перед включением transition
            requestAnimationFrame(() => {
                requestAnimationFrame(() => {
                    crewContainer.style.transition = "top 0.3s ease-out";
                    crewContainer.style.top = `${scrollY}px`;
                });
            });
        });

        document.addEventListener("dragend", function () {
            let crewContainer = document.querySelector(".crew-container");
            crewContainer.style.top = "0px"; // Скрываем обратно
        });

        document.querySelectorAll(".employee-filter").forEach(select => {
            select.addEventListener("change", function () {
                let filters = [];
                document.querySelectorAll(".employee-filter").forEach(sel => {
                    filters.push(sel.value);
                });
                console.log(filters.join(",")); // Выводит строку "1,3,2,4"

                console.log(JSON.stringify(filters))

                fetch("/admin/saved-filters-order/", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                        "X-CSRFToken": getCSRFToken(),
                    },
                    body: JSON.stringify(filters)
                }).then(response => {
                    if (response.ok) {
                        window.location.reload();
                    }
                });
            });
        });

    });
})(grp.jQuery);
