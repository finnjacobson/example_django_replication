(function ($) {

    $(document).ready(function () {

        loadEmployeesData();

        document.querySelectorAll(".employee-filter").forEach(select => {
            select.addEventListener("change", function () {
                loadEmployeesData();
            });
        });

        function loadEmployeesData() {
            fetch("/admin/employees-tables/data/")
                .then(response => response.json())
                .then(data => {
                    document.querySelectorAll(".table-wrapper").forEach(wrapper => {
                        let filterId = wrapper.getAttribute("data-filter-id");
                        let tableBody = wrapper.querySelector("tbody");
                        tableBody.innerHTML = "";

                        if (data.employees[filterId]) {
                            data.employees[filterId].forEach(employee => {
                                let row = document.createElement("tr");
                                row.classList.add("employee-row");
                                row.setAttribute("data-employee-id", employee.id);
                                row.setAttribute("draggable", "true");
                                row.style.backgroundColor = employee.status_color || "#ffffff";

                                employee.values.forEach(value => {
                                    let cell = document.createElement("td");
                                    cell.textContent = value;
                                    row.appendChild(cell);
                                });

                                row.addEventListener("dragstart", function (event) {
                                    event.dataTransfer.setData("text", event.target.dataset.employeeId);
                                });

                                tableBody.appendChild(row);
                            });
                        } else {
                            console.warn("No employees found for filter", filterId);
                        }
                    });
                })
                .catch(error => console.error("Error loading employee data:", error));
        }

        function allowDrop(event) {
            event.preventDefault();
        }

        function dropEmployee(event) {
            event.preventDefault();
            let employeeId = event.dataTransfer.getData("text");
            let employeeRow = document.querySelector(`[data-employee-id='${employeeId}']`);

            if (employeeRow) {
                document.querySelector(".crew-list").appendChild(employeeRow.cloneNode(true));
                document.querySelectorAll(`[data-employee-id='${employeeId}']`).forEach(row => row.remove());
            }
        }


    });


})(grp.jQuery);
