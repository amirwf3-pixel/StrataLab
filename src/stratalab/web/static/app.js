/*
 * Progressive enhancement only.
 *
 * The interface works without this file: the sieve table is submitted as
 * rendered, and every calculation goes to the server. What is added here is
 * convenience — adding and removing sieve rows, and marking which specific
 * gravity route the chosen method uses. No value is computed in the browser.
 */
(function () {
  "use strict";

  function renumberRows(body) {
    var rows = body.querySelectorAll("tr.sieve-row");
    rows.forEach(function (row, index) {
      var cell = row.querySelector("td.row-number");
      if (cell) {
        cell.textContent = String(index + 1);
      }
    });
  }

  function clearInputs(row) {
    row.querySelectorAll("input").forEach(function (input) {
      input.value = "";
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
      var errors = body.querySelectorAll("tr.row-error");
      errors.forEach(function (row) {
        row.remove();
      });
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
      var rows = body.querySelectorAll("tr.sieve-row");
      if (rows.length <= 1) {
        clearInputs(row);
      } else {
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
