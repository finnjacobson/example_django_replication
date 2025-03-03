(function ($) {


    $(document).ready(function () {
        $(".zone-header").on("click", function () {
            let zone = $(this).closest(".dropzone");

            if (zone.hasClass("collapsed")) {
                zone.removeClass("collapsed");
            } else {
                zone.addClass("collapsed");
            }

            repositionZones();
        });

        function repositionZones() {
            let collapsedZones = $(".dropzone.collapsed");
            let offset = 0;

            collapsedZones.each(function () {
                $(this).css({top: offset + "px"});
                offset += $(this).outerHeight() + 5;
            });
        }

        function preloadEmployees() {
            const preloadedData = JSON.parse($(".zones-wrapper").attr("data-preloaded-employees") || "{}");

            Object.keys(preloadedData).forEach(zoneId => {
                const zone = $("#" + zoneId);
                const dropList = zone.find(".drop-list");

                preloadedData[zoneId].forEach(employeeId => {
                    const row = $("#" + employeeId);
                    if (row.length) {
                        const employeeData = collectRowData(row);
                        const newItem = buildEmployeeListItem(employeeId, employeeData);
                        dropList.append(newItem);
                        row.remove();
                    }
                });
            });

            attachRemoveHandlers();
        }

        $("#search-all").on("input", function () {
            let searchValue = $(this).val().toLowerCase();
            $("#employee-list tr").each(function () {
                $(this).toggle($(this).text().toLowerCase().includes(searchValue));
            });
        });

        function makeDraggable() {
            $(".draggable").draggable({
                helper: function () {
                    let row = $(this);
                    let clone = row.clone().css({
                        width: row.outerWidth(),
                        background: "#fff",
                        border: "1px solid #ccc",
                        boxShadow: "2px 2px 8px rgba(0,0,0,0.2)",
                        padding: "4px 8px",
                        zIndex: 1000
                    });
                    clone.addClass("dragging-clone");
                    return clone;
                },
                cursor: "grabbing",
                cursorAt: {top: 10, left: 10},
                revert: "invalid",
                opacity: 0.85
            });
        }

        function makeDroppable() {
            $(".dropzone").droppable({
                accept: ".draggable, .assigned",
                drop: function (event, ui) {
                    let employeeId = ui.draggable.attr("id");
                    let zone = $(this);

                    if (ui.draggable.hasClass("assigned")) {
                        ui.draggable.remove();
                    }

                    const employeeData = collectRowData(ui.draggable);
                    const newItem = buildEmployeeListItem(employeeId, employeeData);

                    zone.find(".drop-list").append(newItem);

                    $.post("/admin/save-employee-assignment/", {
                        // employee_id: employeeId.replace("emp-", ""),
                        // zone_id: zone.attr("id").replace("zone-", ""),
                        employee_id: employeeId,
                        zone_id: zone.attr("id"),
                        csrfmiddlewaretoken: "{{ csrf_token }}"
                    });

                    ui.draggable.remove();
                    makeDraggable();
                    attachRemoveHandlers();
                }
            });
        }

        function collectRowData(row) {
            const data = [];
            row.find("td").each(function () {
                data.push($(this).text().trim());
            });
            return data;
        }

        function buildEmployeeListItem(employeeId, employeeData) {
            const newItem = $("<li>").addClass("assigned").attr("id", employeeId);

            employeeData.forEach(text => {
                newItem.append($("<span>").text(text));
            });

            const removeButton = $("<button>").addClass("remove-btn").text("X");
            removeButton.on("click", function () {
                newItem.remove();
                restoreToEmployeeList(employeeData, employeeId);
            });

            newItem.append(removeButton);
            return newItem;
        }

        function restoreToEmployeeList(employeeData, employeeId) {
            const newRow = $("<tr>").addClass("draggable").attr("id", employeeId);
            employeeData.forEach(function (cellText) {
                newRow.append($("<td>").text(cellText));
            });

            $("#employee-list").append(newRow);
            makeDraggable();
        }

        function attachRemoveHandlers() {
            $(".drop-list .remove-btn").off("click").on("click", function () {
                let listItem = $(this).closest("li");
                let employeeId = listItem.attr("id");
                let zoneId = listItem.closest(".dropzone").attr("id").replace("zone-", "");

                const employeeData = [];
                listItem.find("span").each(function () {
                    employeeData.push($(this).text());
                });

                // Аякс на удаление из зоны
                $.post("/admin/remove-employee-assignment/", {
                    employee_id: employeeId.replace("emp-", ""),
                    zone_id: zoneId,
                    csrfmiddlewaretoken: "{{ csrf_token }}"
                });

                listItem.remove();
                restoreToEmployeeList(employeeData, employeeId);
            });
        }

        preloadEmployees();
        makeDraggable();
        makeDroppable();
        repositionZones();
    });


})(grp.jQuery);
