let clickedButton = null;

grp.jQuery(document).ready(function () {
    grp.jQuery("#employees_form input[type=submit]").on("click", function () {
        clickedButton = this;
    });

    grp.jQuery("#employees_form").on("submit", async function (e) {
        const form = this;
        const paramForm = document.getElementById("employee-parameters-form");

        if (!paramForm) return;  // стандартная отправка

        e.preventDefault();

        const inputs = paramForm.querySelectorAll("input, select, textarea");
        const payload = {};

        payload["employee_id"] = document.getElementById("employee-id")?.value;
        inputs.forEach(input => {
            if (input.name) {
                payload[input.name] = input.value;
            }
        });

        try {
            const response = await fetch("/admin/employees/update-parameters/", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    "X-CSRFToken": form.querySelector("[name=csrfmiddlewaretoken]").value
                },
                body: JSON.stringify(payload)
            });

            if (!response.ok) throw new Error("Failed to save paramForm");

            // если была нажата конкретная кнопка — создаём клон и отправляем с ней
            if (clickedButton && clickedButton.name) {
                const tempBtn = document.createElement("input");
                tempBtn.type = "hidden";
                tempBtn.name = clickedButton.name;
                tempBtn.value = clickedButton.value;
                form.appendChild(tempBtn);
            }

            form.submit();
        } catch (error) {
            console.error("Failed to save employee-parameters-form:", error);
            alert("Failed to save Properties.");
        }
    });
});