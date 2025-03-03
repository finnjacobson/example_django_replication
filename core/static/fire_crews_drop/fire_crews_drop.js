(function ($) {


$(document).ready(function () {
    $(".zone-header").on("click", function () {
        $(this).closest(".dropzone").toggleClass("collapsed");
        repositionZones();
    });

    function repositionZones() {
        let offset = 0;
        $(".dropzone.collapsed").each(function () {
            $(this).css({top: offset + "px"});
            offset += $(this).outerHeight() + 5;
        });
    }

    preloadEmployees();
    makeDraggable();
    makeDroppable();
    attachRemoveHandlers();
    repositionZones();

    $("#search-all").on("input", function () {
        let query = $(this).val().trim();
        if (query.length < 2) {
            restoreInitialEmployees();
            return;
        }
        $.getJSON("/admin/search-employees/", {query: query}, function (data) {
            $("#employee-list").empty();
            data.employees.forEach(employee => {
                $("#employee-list").append(buildEmployeeRow(employee));
            });
            makeDraggable();
        });
    });

    function preloadEmployees() {
        const preloadedData = JSON.parse($(".zones-wrapper").attr("data-preloaded-employees") || "{}");
        Object.entries(preloadedData).forEach(([zoneId, employees]) => {
            const dropList = $("#" + zoneId).find(".drop-list");
            employees.forEach(emp => {
                const newItem = buildEmployeeListItem(emp.id, [emp.id, emp.email, emp.name, emp.position], zoneId);
                dropList.append(newItem);
            });
        });
        attachRemoveHandlers();
    }

    function makeDraggable() {
        $(".draggable").draggable({
            helper: function () {
                return $(this).clone().css({
                    background: "#fff",
                    border: "1px solid #ccc",
                    boxShadow: "2px 2px 8px rgba(0,0,0,0.2)",
                    padding: "4px 8px"
                }).addClass("dragging-clone");
            },
            cursor: "grabbing",
            cursorAt: {top: 10, left: 10},
            revert: "invalid"
        });
    }

    function makeDroppable() {
        $(".dropzone").droppable({
            accept: ".draggable, .assigned",
            drop: function (event, ui) {
                const employeeId = ui.draggable.attr("id");
                const zoneId = $(this).attr("id");
                const employeeData = collectRowData(ui.draggable);
                const newItem = buildEmployeeListItem(employeeId, employeeData, zoneId);

                $(this).find(".drop-list").append(newItem);
                ui.draggable.remove();

                $.post("/admin/save-employee-assignment/", {
                    employee_id: employeeId,
                    zone_id: zoneId,
                    csrfmiddlewaretoken: "{{ csrf_token }}"
                });

                attachRemoveHandlers();
                makeDraggable();
            }
        });
    }

    function collectRowData(row) {
        return row.find("td").map(function () {
            return $(this).text().trim();
        }).get();
    }

    function buildEmployeeListItem(employeeId, employeeData, zoneId) {
        const li = $("<li>").addClass("assigned").attr("id", employeeId);
        employeeData.forEach(text => li.append($("<span>").text(text)));
        $("<button>").addClass("remove-btn").text("X").on("click", function () {
            $.post("/admin/remove-employee-assignment/", {
                employee_id: employeeId,
                zone_id: zoneId,
                csrfmiddlewaretoken: "{{ csrf_token }}"
            });
            li.remove();
            restoreToEmployeeList(employeeData, employeeId);
        }).appendTo(li);
        return li;
    }

    function buildEmployeeRow(employee) {
        const row = $("<tr>").addClass("draggable").attr("id", employee.id);
        row.append($("<td>").text(employee.id));
        row.append($("<td>").text(employee.email));
        row.append($("<td>").text(employee.name));
        row.append($("<td>").text(employee.position));
        return row;
    }

    function restoreToEmployeeList(employeeData, employeeId) {
        const row = $("<tr>").addClass("draggable").attr("id", employeeId);
        employeeData.forEach(text => row.append($("<td>").text(text)));
        $("#employee-list").append(row);
        makeDraggable();
    }

    function attachRemoveHandlers() {
        $(".drop-list .remove-btn").off("click").on("click", function () {
            const li = $(this).closest("li");
            const employeeId = li.attr("id");
            const zoneId = li.closest(".dropzone").attr("id");
            const employeeData = li.find("span").map(function () {
                return $(this).text();
            }).get();

            $.post("/admin/remove-employee-assignment/", {
                employee_id: employeeId,
                zone_id: zoneId,
                csrfmiddlewaretoken: "{{ csrf_token }}"
            });

            li.remove();
            restoreToEmployeeList(employeeData, employeeId);
        });
    }
});




})(grp.jQuery);
