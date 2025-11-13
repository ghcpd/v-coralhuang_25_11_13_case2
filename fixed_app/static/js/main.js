function formatTimestamps(scope) {
    // Formats timestamps in the provided scope (or whole document) using the current moment locale.
    scope = scope || document;
    scope.querySelectorAll(".js-timestamp").forEach(function (el) {
        var ts = el.getAttribute("data-timestamp");
        if (!ts) return;
        var m = moment(ts);
        el.textContent = m.format("LLL");
    });
}

function initDatepicker(scope) {
    scope = scope || document;
    var body = document.body;
    var initialLocale = body.getAttribute("data-locale") || "en";
    var dp_lang = initialLocale.startsWith("zh") ? "zh-CN" : "en";
    var dp_format = initialLocale.startsWith("zh") ? "yyyy-mm-dd" : "mm/dd/yyyy";

    $(scope).find('.datepicker').datepicker('destroy');
    $(scope).find('.datepicker').datepicker({
        format: dp_format,
        language: dp_lang,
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
                // Re-format timestamps inside newly injected HTML
                var localeHolder = spaContainer.querySelector('#explore-list') || spaContainer;
                var fragmentLocale = localeHolder && localeHolder.getAttribute('data-locale');
                if (fragmentLocale) {
                    var mLocale = fragmentLocale.startsWith('zh') ? 'zh-cn' : 'en';
                    moment.locale(mLocale);
                }
                formatTimestamps(spaContainer);
                initDatepicker(spaContainer);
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
                    // Replace the whole list with returned HTML
                    list.outerHTML = html;
                } else if (spaContainer) {
                    spaContainer.innerHTML = html;
                }
                var holder = document.getElementById('explore-list');
                var fragmentLocale = holder && holder.getAttribute('data-locale');
                if (fragmentLocale) {
                    var mLocale = fragmentLocale.startsWith('zh') ? 'zh-cn' : 'en';
                    moment.locale(mLocale);
                }
                // Ensure these new timestamps are formatted
                var newScope = document.getElementById('explore-list') || spaContainer;
                formatTimestamps(newScope);
                initDatepicker(newScope);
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

                // Update client-side locale and re-run formatting and datepicker init
                var mLocale = data.lang === 'zh' ? 'zh-cn' : 'en';
                moment.locale(mLocale);

                // Update body attribute for a consistent single source of truth
                document.body.setAttribute('data-locale', data.lang);

                // Reformat all timestamps on the page
                formatTimestamps(document);
                initDatepicker(document);
            })
            .catch(function (err) {
                console.error("Error setting locale", err);
            });
    });
}

// Convenience: initialize global state on DOM ready

document.addEventListener("DOMContentLoaded", function () {
    var body = document.body;
    var initialLocale = body.getAttribute("data-locale") || "en";

    var momentLocale = initialLocale.startsWith("zh") ? "zh-cn" : "en";
    moment.locale(momentLocale);

    // Initial formatting
    formatTimestamps(document);

    // Initialize datepicker based on current locale
    initDatepicker(document);

    // Initialize SPA and locale switch behavior
    initSpa();
    initLocaleSwitcher();
});
