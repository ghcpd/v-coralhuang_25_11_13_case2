function formatTimestamps(container) {
    container = container || document;
    container.querySelectorAll(".js-timestamp").forEach(function (el) {
        var ts = el.getAttribute("data-timestamp");
        if (!ts) return;
        var m = moment(ts);
        el.textContent = m.format("LLL");
    });
}

function initDatepicker(container) {
    container = container || document;
    // Initialize datepickers for inputs with data-date-format
    $(container).find(".datepicker").each(function () {
        var $el = $(this);
        var fmt = $el.data("date-format") || "mm/dd/yyyy";
        var lang = $el.data("datepicker-lang") || "en";
        $el.datepicker("destroy");
        $el.datepicker({
            format: fmt,
            language: lang,
            autoclose: true,
            todayHighlight: true
        });
    });
}

function initSpa() {
    var spaContainer = document.getElementById("spa-container");
    if (!spaContainer) return;

    document.addEventListener("click", function (evt) {
        var link = evt.target.closest(".js-explore-link");
        if (!link) return;

        evt.preventDefault();
        fetch("/explore?partial=1&page=1")
            .then(function (res) { return res.text(); })
            .then(function (html) {
                spaContainer.innerHTML = html;
                // Reformat newly inserted timestamps and init datepickers
                formatTimestamps(spaContainer);
                initDatepicker(spaContainer);
            })
            .catch(function (err) { console.error("Failed to load explore partial", err); });
    });

    document.addEventListener("click", function (evt) {
        var pageLink = evt.target.closest(".js-explore-page");
        if (!pageLink) return;

        evt.preventDefault();
        var page = pageLink.getAttribute("data-page") || "1";
        fetch("/explore?partial=1&page=" + encodeURIComponent(page))
            .then(function (res) { return res.text(); })
            .then(function (html) {
                var list = document.getElementById("explore-list");
                if (list) {
                    list.outerHTML = html;
                } else if (spaContainer) {
                    spaContainer.innerHTML = html;
                }
                // Re-run formatting and datepickers
                formatTimestamps(document.getElementById("explore-list") || spaContainer);
                initDatepicker(document.getElementById("explore-list") || spaContainer);
            })
            .catch(function (err) { console.error("Failed to load explore page", err); });
    });
}

function initLocaleSwitcher() {
    document.addEventListener("click", function (evt) {
        var btn = evt.target.closest(".js-set-locale");
        if (!btn) return;

        var lang = btn.getAttribute("data-lang") || "en";

        fetch("/set_locale/" + encodeURIComponent(lang), {
            method: "POST",
            headers: { "X-Requested-With": "XMLHttpRequest" }
        })
            .then(function (res) { return res.json(); })
            .then(function (data) {
                if (!data.ok) { console.error("Failed to set locale", data); return; }

                var body = document.body;
                var clientLocale = data.client_locale || (data.lang && data.lang.startsWith("zh") ? "zh-cn" : "en");

                // Update moment locale and reformat timestamps
                moment.locale(clientLocale);
                body.setAttribute("data-locale", data.lang);
                formatTimestamps();

                // Update datepicker initialization (for all existing pickers)
                // Update data attributes for datepicker inputs to the right format/lang
                document.querySelectorAll('.datepicker').forEach(function (el) {
                    if (data.lang && data.lang.startsWith('zh')) {
                        el.setAttribute('data-date-format', 'yyyy-mm-dd');
                        el.setAttribute('data-datepicker-lang', 'zh-CN');
                    } else {
                        el.setAttribute('data-date-format', 'mm/dd/yyyy');
                        el.setAttribute('data-datepicker-lang', 'en');
                    }
                });
                initDatepicker(document);
            })
            .catch(function (err) { console.error("Error setting locale", err); });
    });
}

function initFromBodyLocale() {
    var body = document.body;
    var initialLocale = body.getAttribute("data-locale") || "en";
    var momentLocale = initialLocale.startsWith("zh") ? "zh-cn" : "en";
    moment.locale(momentLocale);
}


document.addEventListener("DOMContentLoaded", function () {
    initFromBodyLocale();

    // Initial formatting
    formatTimestamps();

    // Initialize datepicker according to data attributes
    initDatepicker(document);

    // Initialize SPA and locale switch behavior
    initSpa();
    initLocaleSwitcher();
});
