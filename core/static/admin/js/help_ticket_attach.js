(function () {
  "use strict";

  document.addEventListener("DOMContentLoaded", function () {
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

    function idFor(name) { return "id_" + name; }
    function elById(id) { return document.getElementById(id); }
    function findFieldRow(el) {
      if (!el) return null;
      let row = el.closest(".form-row");
      if (!row) row = el.closest(".field-box");
      return row;
    }

    const firstField = elById(idFor(FIELDS[0]));
    if (!firstField) return;

    // top wrapper + label + select
    const topWrapper = document.createElement("div");
    topWrapper.className = "help-ticket-attach-wrapper form-row";
    const topLabel = document.createElement("label");
    topLabel.className = "help-ticket-attach-label";
    topLabel.textContent = "Attachment type";
    topWrapper.appendChild(topLabel);

    const select = document.createElement("select");
    select.id = "id_attached_type";
    select.name = "attached_type";
    select.className = "vSelectField";

    const emptyOpt = document.createElement("option");
    emptyOpt.value = "";
    emptyOpt.textContent = "— none —";
    select.appendChild(emptyOpt);

    FIELDS.forEach(function (name) {
      const opt = document.createElement("option");
      opt.value = name;
      opt.textContent = name.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
      select.appendChild(opt);
    });

    topWrapper.appendChild(select);

    const firstRow = findFieldRow(firstField);
    if (firstRow && firstRow.parentNode) {
      firstRow.parentNode.insertBefore(topWrapper, firstRow);
    } else {
      const adminForm = document.querySelector("form#helpticket_form, form");
      if (adminForm && adminForm.firstChild) adminForm.insertBefore(topWrapper, adminForm.firstChild);
    }

    // save original labels html
    const labelHTML = {};
    function getLabelElem(name) {
      return document.querySelector('label[for="' + idFor(name) + '"]');
    }
    FIELDS.forEach(function (f) {
      const lbl = getLabelElem(f);
      labelHTML[f] = lbl ? lbl.innerHTML : null;
    });

    function clearField(name) {
      const el = elById(idFor(name));
      if (!el) return;
      el.value = "";
      el.dispatchEvent(new Event("input", { bubbles: true }));
      el.dispatchEvent(new Event("change", { bubbles: true }));
      el.setAttribute("data-empty-by-script", "1");
    }

    function hideField(name) {
      const el = elById(idFor(name));
      const row = findFieldRow(el);
      if (row) row.classList.add("help-ticket-hidden");
      if (el) {
        const wrap = el.closest(".related-widget-wrapper");
        if (wrap) wrap.classList.add("help-ticket-hidden");
      }
    }

    function showField(name) {
      const el = elById(idFor(name));
      const row = findFieldRow(el);
      if (row) row.classList.remove("help-ticket-hidden");
      if (el) {
        const wrap = el.closest(".related-widget-wrapper");
        if (wrap) wrap.classList.remove("help-ticket-hidden");
      }
    }

    function restoreLabel(name) {
      const lbl = getLabelElem(name);
      if (!lbl) return;
      if (labelHTML[name] !== null) lbl.innerHTML = labelHTML[name];
    }

    // hide topLabel when select moved into field label;
    // show it when select returned to topWrapper
    function hideTopLabel() {
      topLabel.style.display = "none";
    }
    function showTopLabel() {
      topLabel.style.display = "";
    }

    function placeSelectIntoLabel(name) {
      // restore all labels first
      FIELDS.forEach(function (f) { restoreLabel(f); });
      // put select into target label (replace text)
      const lbl = getLabelElem(name);
      if (lbl) {
        lbl.innerHTML = ""; // remove original content
        lbl.appendChild(select);
        // keep an accessible span with name (visually hidden)
        const vis = document.createElement("span");
        vis.className = "sr-only";
        vis.style.cssText = "position:absolute;left:-9999px;top:auto;width:1px;height:1px;overflow:hidden;";
        vis.textContent = name.replace(/_/g, " ").replace(/\b\w/g, c => c.toUpperCase());
        lbl.appendChild(vis);
        hideTopLabel();
      } else {
        // fallback: ensure select is in topWrapper
        if (!topWrapper.contains(select)) topWrapper.appendChild(select);
        showTopLabel();
      }
    }

    function placeSelectTop() {
      // restore labels
      FIELDS.forEach(function (f) { restoreLabel(f); });
      if (!topWrapper.contains(select)) topWrapper.appendChild(select);
      showTopLabel();
    }

    function clearAllExcept(name) {
      FIELDS.forEach(function (f) {
        if (f === name) {
          showField(f);
        } else {
          clearField(f);
          hideField(f);
        }
      });
      placeSelectIntoLabel(name);
    }

    function hideAll() {
      FIELDS.forEach(function (f) { hideField(f); clearField(f); });
      placeSelectTop();
    }

    // init: if any field has value -> pick it, else none -> hide all
    let initialFound = null;
    FIELDS.forEach(function (f) {
      const el = elById(idFor(f));
      if (!el) return;
      if (el.value && el.value.toString().trim() !== "") {
        if (!initialFound) initialFound = f;
      }
    });

    if (initialFound) {
      select.value = initialFound;
      clearAllExcept(initialFound);
    } else {
      select.value = ""; // none
      hideAll();
    }

    select.addEventListener("change", function () {
      const v = this.value;
      if (!v) {
        hideAll();
        return;
      }
      clearAllExcept(v);
    });

    FIELDS.forEach(function (f) {
      const el = elById(idFor(f));
      if (!el) return;
      el.addEventListener("input", function () {
        const v = (this.value || "").toString().trim();
        if (v !== "") {
          if (select.value !== f) {
            select.value = f;
            clearAllExcept(f);
          } else {
            placeSelectIntoLabel(f);
            clearAllExcept(f);
          }
        } else {
          if (select.value === f) {
            select.value = "";
            hideAll();
          }
        }
      }, { passive: true });

      el.addEventListener("change", function () {
        const v = (this.value || "").toString().trim();
        if (v !== "") {
          if (select.value !== f) {
            select.value = f;
            clearAllExcept(f);
          } else {
            placeSelectIntoLabel(f);
            clearAllExcept(f);
          }
        } else {
          if (select.value === f) {
            select.value = "";
            hideAll();
          }
        }
      });
    });

  });
})();
