/*
 * Progressive enhancement only.
 *
 * The interface works without this file: the sieve table is submitted as
 * rendered, and every calculation goes to the server. What is added here is
 * convenience — adding and removing sieve rows, and marking which specific
 * gravity route the chosen method uses. No value is computed in the browser.
 *
 * A sieve row carries its position in four places: the visible row number, the
 * id of each input, the accessible name of each input, and the id a failing
 * input points at with aria-describedby. They are written from one place,
 * renumberRows, so inserting or deleting a row cannot leave any of them stale.
 */
(function () {
  "use strict";

  function errorRowsAfter(row) {
    var rows = [];
    var next = row.nextElementSibling;
    while (next && next.classList.contains("row-error")) {
      rows.push(next);
      next = next.nextElementSibling;
    }
    return rows;
  }

  function renumberRows(body) {
    var rows = body.querySelectorAll("tr.sieve-row");
    rows.forEach(function (row, index) {
      var number = index + 1;
      var cell = row.querySelector("td.row-number");
      if (cell) {
        cell.textContent = String(number);
      }
      // The error lines that follow this row belong to it: their cells hold the
      // messages the inputs describe themselves with. Their ids are rebuilt here
      // so a moved row never points at another row's message.
      var described = {};
      errorRowsAfter(row).forEach(function (errorRow) {
        var field = errorRow.getAttribute("data-field");
        var target = errorRow.querySelector("td");
        if (!field) {
          return;
        }
        if (target) {
          target.id = "sieve-" + number + "-" + field + "-error";
        }
        described[field] = "sieve-" + number + "-" + field + "-error";
      });
      row.querySelectorAll("input[data-field]").forEach(function (input) {
        var field = input.getAttribute("data-field");
        input.id = "sieve-" + number + "-" + field;
        var label = input.getAttribute("data-label");
        if (label) {
          input.setAttribute("aria-label", label + ", row " + number);
        }
        if (described[field]) {
          input.setAttribute("aria-describedby", described[field]);
          input.setAttribute("aria-invalid", "true");
        } else {
          input.removeAttribute("aria-describedby");
          input.removeAttribute("aria-invalid");
        }
      });
      var remove = row.querySelector("button.remove-row");
      if (remove) {
        remove.setAttribute("aria-label", "Remove sieve row " + number);
      }
    });
  }

  function clearInputs(row) {
    row.querySelectorAll("input").forEach(function (input) {
      input.value = "";
      input.removeAttribute("aria-describedby");
      input.removeAttribute("aria-invalid");
    });
  }

  function wireSieveTable() {
    var body = document.getElementById("sieve-rows");
    var addButton = document.getElementById("add-sieve-row");
    if (!body || !addButton) {
      return;
    }

    addButton.addEventListener("click", function () {
      var rows = body.querySelectorAll("tr.sieve-row");
      if (rows.length === 0) {
        return;
      }
      var clone = rows[rows.length - 1].cloneNode(true);
      clearInputs(clone);
      body.appendChild(clone);
      renumberRows(body);
      var first = clone.querySelector("input");
      if (first) {
        first.focus();
      }
    });

    body.addEventListener("click", function (event) {
      var button = event.target.closest("button.remove-row");
      if (!button) {
        return;
      }
      var row = button.closest("tr.sieve-row");
      if (!row) {
        return;
      }
      // The error lines belonging to this row sit directly after it; leaving one
      // behind would attach its message to the next row.
      function dropErrorRows() {
        var next = row.nextElementSibling;
        while (next && next.classList.contains("row-error")) {
          var following = next.nextElementSibling;
          next.remove();
          next = following;
        }
      }
      var rows = body.querySelectorAll("tr.sieve-row");
      if (rows.length <= 1) {
        clearInputs(row);
        dropErrorRows();
      } else {
        dropErrorRows();
        row.remove();
      }
      renumberRows(body);
    });
  }

  function wireRouteHint() {
    var select = document.querySelector('select[name="method"]');
    var groups = document.querySelectorAll("[data-route]");
    if (!select || groups.length === 0) {
      return;
    }

    function update() {
      groups.forEach(function (group) {
        var matches = group.getAttribute("data-route") === select.value;
        group.classList.toggle("is-active", matches);
        group.classList.toggle("is-inactive", !matches);
      });
    }

    select.addEventListener("change", update);
    update();
  }

  document.addEventListener("DOMContentLoaded", function () {
    wireSieveTable();
    wireRouteHint();
  });
})();
