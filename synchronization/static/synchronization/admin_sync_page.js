document.addEventListener('DOMContentLoaded', () => {
    const form = document.querySelector('#sync_form');
    const table = form.querySelector('table');

    table.addEventListener('change', (event) => {
        if (event.target.type === 'checkbox') {
            const tr = event.target.closest('tr');
            const checkboxes = tr.querySelectorAll('input[type="checkbox"]');

            checkboxes.forEach((checkbox) => {
                if (checkbox !== event.target) {
                    checkbox.checked = false;
                }
            });
        }
    });
});
