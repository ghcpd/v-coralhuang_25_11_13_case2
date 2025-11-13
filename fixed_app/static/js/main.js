/**
 * Fixed main.js with proper locale synchronization and SPA re-formatting.
 *
 * Improvements:
 * 1. formatTimestamps() properly handles newly injected elements
 * 2. Locale changes trigger full page reload for sync
 * 3. Datepicker is configured based on backend-provided locale
 * 4. SPA partial loads re-format timestamps after injection
 */

function formatTimestamps() {
    // Format all timestamp elements with current moment locale
    document.querySelectorAll(".js-timestamp").forEach(function (el) {
        var ts = el.getAttribute("data-timestamp");
        if (!ts) return;
        var m = moment(ts);
        el.textContent = m.format("LLL");
    });
}

function initDatepicker() {
    // FIX: Read datepicker format and language from data attributes
    var body = document.body;
    var datepickerLocale = body.getAttribute("data-datepicker-locale") || "en";
    var datepickerFormat = body.getAttribute("data-datepicker-format") || "mm/dd/yyyy";
    
    $(".datepicker").datepicker({
        format: datepickerFormat,
        language: datepickerLocale === "zh-CN" ? "zh-CN" : "en",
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
                // FIX: Re-format timestamps after injection
                formatTimestamps();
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
                // FIX: Re-format timestamps after injection
                formatTimestamps();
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

                // FIX: Reload page to sync backend and frontend locales
                // This ensures:
                // 1. Fresh HTML in new locale
                // 2. moment.locale() re-initialized with correct locale
                // 3. Datepicker re-configured for new locale
                if (data.should_reload) {
                    window.location.reload();
                }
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
    var momentLocale = body.getAttribute("data-moment-locale") || 
                       (initialLocale.startsWith("zh") ? "zh-cn" : "en");

    moment.locale(momentLocale);

    // Initial formatting
    formatTimestamps();

    // Initialize datepicker with proper locale
    initDatepicker();

    // Initialize SPA and locale switch behavior
    initSpa();
    initLocaleSwitcher();
});
