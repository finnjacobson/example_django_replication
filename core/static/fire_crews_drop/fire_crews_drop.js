(function ($) {

    function loadEmployeesData() {
        fetch("/admin/employees-tables/data/")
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

            tableBody.innerHTML = "";

            if (employeesData[filterId]) {
                employeesData[filterId].forEach(employee => {
                    let row = document.createElement("tr");
                    row.classList.add("employee-row");
                    row.setAttribute("data-employee-id", employee.id);
                    row.setAttribute("draggable", "true");
                    row.style.backgroundColor = employee.status_color || "#ffffff";

                    [ "name", "email", "job_title"].forEach(key => {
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
        });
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

    function removeEmployeeFromCrew(employeeId) {
        fetch("/admin/remove-employee/", {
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

                fetch("/admin/assign-employee/", {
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
            input.addEventListener("input", function () {
                let tableWrapper = this.closest(".table-wrapper");
                //let filterId = this.closest(".table-wrapper").getAttribute("data-filter-id");
                let query = this.value.toLowerCase();

                //document.querySelectorAll(`.table-wrapper[data-filter-id="${filterId}"] tbody tr`).forEach(row => {
                tableWrapper.querySelectorAll("tbody tr").forEach(row => {
                    let text = row.innerText.toLowerCase();
                    row.style.display = text.includes(query) ? "" : "none";
                });
            });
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

    });
})(grp.jQuery);
