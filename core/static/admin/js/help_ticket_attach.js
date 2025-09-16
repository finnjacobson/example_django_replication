// help_ticket_attach_clean_fixed.js
// Чистая версия: сохраняет текущее поведение, фиксит исчезновение селекта при "none".
// Поддерживает Grappelli. Без busy-loop, с MutationObserver.

(function () {
  "use strict";

  const FIELDS = [
    "employee",
    "crew",
    "dispatch",
    "equipment_group",
    "saw",
    "radio",
    "phone",
    "truck",
  ];

  const FORM_SELECTOR = "form#helpticket_form, form";

  // --- utilities -----------------------------------------------------------
  const idFor = name => "id_" + name;

  function findRow(name) {
    const tries = [
      `.form-row.grp-row.${name}`,
      `.form-row.grp-row.grp-cells-1.${name}`,
      `.form-row.grp-row.grp-cells-2.${name}`,
      `.form-row.${name}`,
      `.grp-row.${name}`,
      `.field-box.${name}`,
      `.form-row .${name}`,
      `.field-box .${name}`
    ];
    for (const s of tries) {
      const el = document.querySelector(s);
      if (el) return el.closest(".form-row, .grp-row, .field-box") || el;
    }
    const lbl = document.querySelector('label[for="' + idFor(name) + '"]');
    if (lbl) return lbl.closest(".form-row, .grp-row, .field-box") || null;
    const input = document.getElementById(idFor(name));
    if (input) return input.closest(".form-row, .grp-row, .field-box") || null;
    return null;
  }

  function getReadonlyText(row) {
    if (!row) return "";
    const el = row.querySelector(".grp-readonly, .readonly, .value, p, span");
    return el ? (el.textContent || "").trim() : "";
  }

  function hideRow(row) { if (row) row.classList.add("help-ticket-hidden"); }
  function showRow(row) { if (row) row.classList.remove("help-ticket-hidden"); }

  function clearValue(name) {
    const input = document.getElementById(idFor(name));
    if (input) {
      try { input.value = ""; } catch (e) {}
      input.dispatchEvent(new Event("input", { bubbles: true }));
      input.dispatchEvent(new Event("change", { bubbles: true }));
      input.setAttribute("data-empty-by-script", "1");
      return;
    }
    const row = findRow(name);
    if (!row) return;
    const ro = row.querySelector(".grp-readonly, .readonly, .value, p, span");
    if (ro) ro.textContent = "";
  }

  // --- label saving/restoring ----------------------------------------------
  const originalLabelHtml = {};
  function saveOriginalLabels() {
    for (const f of FIELDS) {
      const lbl = document.querySelector('label[for="' + idFor(f) + '"]');
      originalLabelHtml[f] = lbl ? lbl.innerHTML : null;
    }
  }
  function restoreLabel(f) {
    const lbl = document.querySelector('label[for="' + idFor(f) + '"]');
    if (!lbl) return;
    if (originalLabelHtml[f] !== null) lbl.innerHTML = originalLabelHtml[f];
  }

  // --- global placement helpers (фикс: селект всегда можно вернуть в topWrapper) ---
  function placeSelectIntoLabel_global(select, name, topWrapper, topLabelEl) {
    for (const ff of FIELDS) restoreLabel(ff);

    const lbl = document.querySelector('label[for="' + idFor(name) + '"]');
    if (lbl) {
      lbl.innerHTML = "";
      lbl.appendChild(select);
      const vis = document.createElement("span");
      vis.className = "sr-only";
      vis.style.cssText = "position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden;";
      vis.textContent = name;
      lbl.appendChild(vis);
      if (topLabelEl) topLabelEl.style.display = "none";
    } else {
      if (topWrapper && !topWrapper.contains(select)) topWrapper.appendChild(select);
      if (topLabelEl) topLabelEl.style.display = "";
    }
    if (topWrapper) { topWrapper.style.display = ""; topWrapper.classList.remove("help-ticket-hidden"); }
  }

  function placeSelectTop_global(select, topWrapper, topLabelEl) {
    for (const ff of FIELDS) restoreLabel(ff);
    if (topWrapper && !topWrapper.contains(select)) topWrapper.appendChild(select);
    if (topLabelEl) topLabelEl.style.display = "";
    if (topWrapper) { topWrapper.style.display = ""; topWrapper.classList.remove("help-ticket-hidden"); }
  }

  // показать только одно поле (и очистить остальные) — использует глобальные функции
  function showOnly(name, select) {
    for (const f of FIELDS) {
      const r = findRow(f);
      if (f === name) showRow(r);
      else { clearValue(f); hideRow(r); }
    }
    if (select && select._topWrapper) {
      // берем topLabel из wrapper (если есть)
      const topLabelEl = select._topWrapper ? select._topWrapper.querySelector(".help-ticket-attach-label") : null;
      placeSelectIntoLabel_global(select, name, select._topWrapper, topLabelEl);
    }
  }

  // --- create select (всё локально, но селект хранит _topWrapper) -------------
  function createSelect(insertBeforeRow) {
    const topWrapper = document.createElement("div");
    topWrapper.className = "help-ticket-attach-wrapper form-row";
    topWrapper.style.marginBottom = "6px";

    const topLabel = document.createElement("label");
    topLabel.className = "help-ticket-attach-label";
    topLabel.textContent = "Attachment type";
    topWrapper.appendChild(topLabel);

    const select = document.createElement("select");
    select.id = "id_attached_type";
    select.name = "attached_type";
    select.className = "vSelectField";

    const empty = document.createElement("option");
    empty.value = "";
    empty.textContent = "— none —";
    select.appendChild(empty);

    for (const f of FIELDS) {
      const opt = document.createElement("option");
      opt.value = f;
      opt.textContent = f;
      select.appendChild(opt);
    }

    topWrapper.appendChild(select);

    if (insertBeforeRow && insertBeforeRow.parentNode) insertBeforeRow.parentNode.insertBefore(topWrapper, insertBeforeRow);
    else {
      const form = document.querySelector(FORM_SELECTOR);
      if (form && form.firstChild) form.insertBefore(topWrapper, form.firstChild);
    }

    // привяжем оригинальный контейнер к селекту. Это фиксит исчезновение.
    select._topWrapper = topWrapper;

    saveOriginalLabels();

    // init state
    let initial = null;
    for (const f of FIELDS) {
      const input = document.getElementById(idFor(f));
      if (input && String(input.value || "").trim() !== "") { initial = f; break; }
      const row = findRow(f);
      const txt = getReadonlyText(row);
      if (txt && txt !== "-") { initial = f; break; }
    }

    if (initial) { select.value = initial; showOnly(initial, select); }
    else {
      select.value = "";
      for (const f of FIELDS) hideRow(findRow(f));
    }

    select.addEventListener("change", function () {
      const v = this.value;
      if (!v) {
        for (const f of FIELDS) hideRow(findRow(f));
        // возвращаем селект в topWrapper
        placeSelectTop_global(select, select._topWrapper, topLabel);
      } else {
        showOnly(v, select);
      }
    });

    // inputs and readonly rows interaction
    for (const f of FIELDS) {
      const input = document.getElementById(idFor(f));
      const row = findRow(f);
      if (input) {
        input.addEventListener("input", function () {
          if (String(this.value || "").trim() !== "") {
            select.value = f;
            showOnly(f, select);
          } else if (select.value === f) {
            select.value = "";
            for (const ff of FIELDS) hideRow(findRow(ff));
            placeSelectTop_global(select, select._topWrapper, topLabel);
          }
        }, { passive: true });
        input.addEventListener("change", function () {
          if (String(this.value || "").trim() !== "") {
            select.value = f;
            showOnly(f, select);
          }
        });
      } else if (row) {
        row.style.cursor = "pointer";
        row.addEventListener("click", function () {
          select.value = f;
          showOnly(f, select);
        });
      }
    }

    return select;
  }

  // --- initialization logic -----------------------------------------------
  function attemptInit() {
    // если уже есть readonly-значение — показываем только его и не рисуем селект
    for (const f of FIELDS) {
      const row = findRow(f);
      const txt = getReadonlyText(row);
      if (txt && txt !== "-") {
        for (const ff of FIELDS) {
          const rff = findRow(ff);
          if (ff === f) showRow(rff); else { clearValue(ff); hideRow(rff); }
        }
        return true;
      }
    }

    // иначе вставляем селект перед первой найденной строкой
    let ref = null;
    for (const f of FIELDS) {
      const r = findRow(f);
      if (r) { ref = r; break; }
    }
    if (!ref) return false;

    createSelect(ref);
    return true;
  }

  function waitAndInit() {
    if (attemptInit()) return;

    const root = document.querySelector(FORM_SELECTOR) || document.body;
    const observer = new MutationObserver((mutations, obs) => {
      if (attemptInit()) obs.disconnect();
    });
    observer.observe(root, { childList: true, subtree: true });
    // safety timeout
    setTimeout(() => observer.disconnect(), 5000);
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", waitAndInit);
  else waitAndInit();

})();
