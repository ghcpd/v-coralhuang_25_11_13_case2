function formatTimestamps() {
    // This is called only once on DOMContentLoaded.
    // New elements injected via AJAX are NOT re-formatted.
    document.querySelectorAll(".js-timestamp").forEach(function (el) {
        var ts = el.getAttribute("data-timestamp");
        if (!ts) return;
        var m = moment(ts);
        el.textContent = m.format("LLL");
    });
}

function initDatepicker() {
    // Intentionally always use English format and language.
    // Locale changes on the server side will not affect this.
    $(".datepicker").datepicker({
        format: "mm/dd/yyyy",
        language: "en",
        autoclose: true,
        todayHighlight: true
    });
}

function initSpa() {
    var spaContainer = document.getElementById("spa-container");
    if (!spaContainer) return;

    // Load explore partial into SPA container
    document.addEventListener("click", function (evt) {
        var link = evt.target.closest(".js-explore-link");
        if (!link) return;

        evt.preventDefault();
        fetch("/explore?partial=1&page=1")
            .then(function (res) {
                return res.text();
            })
            .then(function (html) {
                spaContainer.innerHTML = html;
                // BUG:
                // We do NOT call formatTimestamps() here.
                // Newly injected timestamps will remain raw ISO
                // or inconsistent with the current moment locale.
            })
            .catch(function (err) {
                console.error("Failed to load explore partial", err);
            });
    });

    // Pagination inside explore area
    document.addEventListener("click", function (evt) {
        var pageLink = evt.target.closest(".js-explore-page");
        if (!pageLink) return;

        evt.preventDefault();
        var page = pageLink.getAttribute("data-page") || "1";
        fetch("/explore?partial=1&page=" + encodeURIComponent(page))
            .then(function (res) {
                return res.text();
            })
            .then(function (html) {
                var list = document.getElementById("explore-list");
                if (list) {
                    list.outerHTML = html;
                } else if (spaContainer) {
                    spaContainer.innerHTML = html;
                }
                // BUG:
                // Again, we do NOT call formatTimestamps().
            })
            .catch(function (err) {
                console.error("Failed to load explore page", err);
            });
    });
}

function initLocaleSwitcher() {
    document.addEventListener("click", function (evt) {
        var btn = evt.target.closest(".js-set-locale");
        if (!btn) return;

        var lang = btn.getAttribute("data-lang") || "en";

        fetch("/set_locale/" + encodeURIComponent(lang), {
            method: "POST",
            headers: {
                "X-Requested-With": "XMLHttpRequest"
            }
        })
            .then(function (res) {
                return res.json();
            })
            .then(function (data) {
                if (!data.ok) {
                    console.error("Failed to set locale", data);
                    return;
                }

                console.log("Locale changed on server to", data.lang);

                // BUGS:
                // 1) We do NOT update moment.locale(...) here.
                // 2) We do NOT re-run formatTimestamps().
                // 3) We do NOT trigger a full page reload.
                //
                // Result:
                // - Server locale is changed (Babel).
                // - New server-rendered fragments may use zh formatting.
                // - Frontend moment.js keeps using the initial locale.
            })
            .catch(function (err) {
                console.error("Error setting locale", err);
            });
    });
}

document.addEventListener("DOMContentLoaded", function () {
    // Initialize moment locale from body data-locale
    var body = document.body;
    var initialLocale = body.getAttribute("data-locale") || "en";

    var momentLocale = initialLocale.startsWith("zh") ? "zh-cn" : "en";
    moment.locale(momentLocale);

    // Initial formatting
    formatTimestamps();

    // Initialize datepicker (always English)
    initDatepicker();

    // Initialize SPA and locale switch behavior
    initSpa();
    initLocaleSwitcher();
});
